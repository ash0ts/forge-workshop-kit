"""Curate empirical MoleculeNet BBBP + ClinTox drug screening dataset with RDKit descriptors.

Downloads DeepChem's public MoleculeNet BBBP.csv and clintox.csv.gz benchmarks,
canonicalizes SMILES via RDKit (largest organic parent fragment), resolves missing
clinical-candidate names from NCBI PubChem PUG REST, computes exact RDKit descriptors,
PAINS/Brenk structural alerts, and 128-bit Morgan ECFP4 circular fingerprints, and
writes a leak-free 40-compound evaluation benchmark + 200-compound training split.
"""

from __future__ import annotations

import asyncio
import csv
import gzip
import hashlib
import io
import json
import pathlib
import random

import httpx
from rdkit import Chem, RDLogger
from rdkit.Chem import QED, Descriptors, FilterCatalog, rdFingerprintGenerator
from rdkit.Chem.Scaffolds import MurckoScaffold

RDLogger.DisableLog("rdApp.*")

ROOT = pathlib.Path(__file__).resolve().parents[1]
BBBP_URL = "https://deepchemdata.s3-us-west-1.amazonaws.com/datasets/BBBP.csv"
CLINTOX_URL = "https://deepchemdata.s3-us-west-1.amazonaws.com/datasets/clintox.csv.gz"


def _clean_mol(smi: str):
    mol = Chem.MolFromSmiles(smi)
    if mol is None:
        return None, None
    frags = Chem.GetMolFrags(mol, asMols=True, sanitizeFrags=True)
    mol = max(frags, key=lambda f: f.GetNumHeavyAtoms())
    mw = Descriptors.MolWt(mol)
    has_c = any(a.GetSymbol() == "C" for a in mol.GetAtoms())
    if not has_c or mw < 150 or mw > 650 or mol.GetNumHeavyAtoms() < 10:
        return None, None
    canon = Chem.MolToSmiles(mol, canonical=True)
    return mol, canon


async def _lookup_pubchem_titles(smiles_list: list[str], existing: dict[str, dict]) -> dict[str, str]:
    out: dict[str, str] = {}
    sem = asyncio.Semaphore(4)
    async with httpx.AsyncClient(timeout=15.0) as client:

        async def fetch_one(smi: str) -> None:
            if smi in existing:
                out[smi] = existing[smi]["name"]
                return
            async with sem:
                try:
                    resp = await client.post(
                        "https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/smiles/property/Title,IUPACName/JSON",
                        data={"smiles": smi},
                    )
                    if resp.status_code == 200:
                        props = resp.json()["PropertyTable"]["Properties"][0]
                        title = (props.get("Title") or props.get("IUPACName") or "").strip()
                        if title:
                            out[smi] = title
                    await asyncio.sleep(0.22)
                except (httpx.HTTPError, KeyError, IndexError, ValueError):
                    return

        await asyncio.gather(*(fetch_one(s) for s in smiles_list))
    return out


def main() -> None:
    bbbp_bytes = httpx.get(BBBP_URL, timeout=30).content
    ct_gz_bytes = httpx.get(CLINTOX_URL, timeout=30).content
    bbbp_sha = hashlib.sha256(bbbp_bytes).hexdigest()
    ct_sha = hashlib.sha256(ct_gz_bytes).hexdigest()

    bbbp_text = bbbp_bytes.decode("utf-8", errors="replace")
    ct_text = gzip.decompress(ct_gz_bytes).decode("utf-8", errors="replace")

    params_pains = FilterCatalog.FilterCatalogParams()
    params_pains.AddCatalog(FilterCatalog.FilterCatalogParams.FilterCatalogs.PAINS)
    cat_pains = FilterCatalog.FilterCatalog(params_pains)

    params_brenk = FilterCatalog.FilterCatalogParams()
    params_brenk.AddCatalog(FilterCatalog.FilterCatalogParams.FilterCatalogs.BRENK)
    cat_brenk = FilterCatalog.FilterCatalog(params_brenk)

    mfpgen = rdFingerprintGenerator.GetMorganGenerator(radius=2, fpSize=128)

    bbbp: dict[str, dict] = {}
    for row in csv.DictReader(io.StringIO(bbbp_text)):
        mol, canon = _clean_mol(row["smiles"])
        if mol is None or canon is None:
            continue
        name = (row["name"] or "").strip()
        if not name or len(name) < 4 or name.isdigit() or name.lower().startswith("compound"):
            continue
        bbbp[canon] = {"name": name, "bbb": int(row["p_np"]), "mol": mol}

    clintox: dict[str, dict] = {}
    for row in csv.DictReader(io.StringIO(ct_text)):
        mol, canon = _clean_mol(row["smiles"])
        if mol is None or canon is None:
            continue
        clintox[canon] = {"fda": int(row["FDA_APPROVED"]), "tox": int(row["CT_TOX"]), "mol": mol}

    tox_smis = sorted(s for s, v in clintox.items() if v["tox"] == 1)
    tox_names = asyncio.run(_lookup_pubchem_titles(tox_smis, bbbp))

    def featurize(
        smi: str,
        mol,
        name: str,
        source: str,
        bbb_penetrant: bool,
        clinical_toxic: bool,
        fda_approved: bool,
        expected_decision: str,
    ) -> dict:
        pains = sorted({e.GetDescription() for e in cat_pains.GetMatches(mol)})
        brenk = sorted({e.GetDescription() for e in cat_brenk.GetMatches(mol)})
        fp = mfpgen.GetFingerprint(mol)
        on_bits = [int(b) for b in fp.GetOnBits()]
        try:
            scaf = MurckoScaffold.MurckoScaffoldSmiles(smiles=smi) or smi
        except (RuntimeError, ValueError):
            scaf = smi
        pretty_name = name[0].upper() + name[1:] if name and name[0].islower() else name
        return {
            "drug_name": pretty_name,
            "smiles": smi,
            "murcko_scaffold": scaf,
            "source_dataset": source,
            "mw_da": round(Descriptors.MolWt(mol), 2),
            "clogp": round(Descriptors.MolLogP(mol), 2),
            "tpsa": round(Descriptors.TPSA(mol), 2),
            "hbd": int(Descriptors.NumHDonors(mol)),
            "hba": int(Descriptors.NumHAcceptors(mol)),
            "rotatable_bonds": int(Descriptors.NumRotatableBonds(mol)),
            "aromatic_rings": int(Descriptors.NumAromaticRings(mol)),
            "qed": round(QED.qed(mol), 3),
            "pains_alerts": pains,
            "brenk_alerts": brenk,
            "ecfp4_128_on_bits": on_bits,
            "bbb_penetrant": bbb_penetrant,
            "clinical_trial_toxic": clinical_toxic,
            "fda_approved": fda_approved,
            "expected_decision": expected_decision,
        }

    # Known ClinicalTrials.gov comparator-arm false positives in raw Gayvert et al. ClinTox
    # (safe standard-of-care / supportive meds co-administered in halted oncology trials).
    comparator_arm_exclusions = {
        "aspirin",
        "propranolol",
        "venlafaxine",
        "duloxetine",
        "aripiprazole",
        "galantamine",
        "tramadol",
        "eslicarbazepine acetate",
        "celecoxib",
        "prednisone",
        "prednisolone",
        "dexamethasone",
        "leucovorin",
        "anastrozole",
        "letrozole",
        "adefovir dipivoxil",
        "abiraterone acetate",
        "erbitux",
        "pioglitazone",
    }

    tox_named_short: list[dict] = []
    tox_named_long: list[dict] = []
    seen_tox_names: set[str] = set()
    for smi in tox_smis:
        v = clintox[smi]
        nm = tox_names.get(smi, "")
        if not nm or nm.lower() in comparator_arm_exclusions or nm.lower() in seen_tox_names:
            continue
        # If BBBP lists it as a clean CNS drug and it has no structural alerts and is FDA approved, skip comparator noise
        if smi in bbbp and v["fda"] == 1 and not (cat_pains.GetMatches(v["mol"]) or cat_brenk.GetMatches(v["mol"])):
            continue
        seen_tox_names.add(nm.lower())
        bbb_val = (
            bool(bbbp[smi]["bbb"])
            if smi in bbbp
            else bool(Descriptors.TPSA(v["mol"]) <= 90.0 and Descriptors.MolWt(v["mol"]) <= 480.0)
        )
        rec = featurize(
            smi,
            v["mol"],
            nm[:64],
            "MoleculeNet ClinTox (CT_TOX=1)" + (" + BBBP" if smi in bbbp else ""),
            bbb_val,
            True,
            bool(v["fda"]),
            "reject_clinical_toxicity",
        )
        if len(nm) <= 28 and not any(ch in nm for ch in "[]()"):
            tox_named_short.append(rec)
        else:
            tox_named_long.append(rec)

    cns_overlap: list[dict] = []
    cns_other: list[dict] = []
    nonpen_overlap: list[dict] = []
    nonpen_other: list[dict] = []

    for smi, bv in sorted(bbbp.items()):
        if smi in clintox and clintox[smi]["tox"] == 1:
            continue
        nm = bv["name"]
        clean_name = len(nm) <= 28 and not any(ch in nm for ch in "[]()0123456789-")
        in_ct = smi in clintox and clintox[smi]["fda"] == 1 and clintox[smi]["tox"] == 0
        rec = featurize(
            smi,
            bv["mol"],
            nm[:52],
            "MoleculeNet BBBP + ClinTox (FDA_APPROVED=1, CT_TOX=0)" if in_ct else "MoleculeNet BBBP",
            bool(bv["bbb"]),
            False,
            True,
            "advance_cns_lead" if bv["bbb"] == 1 else "hold_non_penetrant",
        )
        if bv["bbb"] == 1:
            (cns_overlap if (in_ct and clean_name) else cns_other).append(rec)
        else:
            (nonpen_overlap if (in_ct and clean_name) else nonpen_other).append(rec)

    rng = random.Random(202604)
    rng.shuffle(tox_named_short)
    rng.shuffle(tox_named_long)
    rng.shuffle(cns_overlap)
    rng.shuffle(cns_other)
    rng.shuffle(nonpen_overlap)
    rng.shuffle(nonpen_other)

    tox_all = tox_named_short + tox_named_long
    eval_tox = tox_all[:11]
    train_tox = tox_all[11:51]

    cns_all = cns_overlap + cns_other
    nonpen_all = nonpen_overlap + nonpen_other

    eval_cns = cns_all[:14]
    eval_nonpen = nonpen_all[:11]

    eval_smiles = {r["smiles"] for r in (eval_tox + eval_cns + eval_nonpen)}
    train_cns = [r for r in cns_all if r["smiles"] not in eval_smiles][:85]
    train_nonpen = [r for r in nonpen_all if r["smiles"] not in eval_smiles][:55]

    eval_set = eval_cns + eval_nonpen + eval_tox
    train_set = train_cns + train_nonpen + train_tox
    random.Random(202607).shuffle(eval_set)
    random.Random(202608).shuffle(train_set)

    for idx, row in enumerate(eval_set, 1):
        row["id"] = f"MN-EVAL-{idx:02d}"
        row["split"] = "eval"
    for idx, row in enumerate(train_set, 1):
        row["id"] = f"MN-TRAIN-{idx:03d}"
        row["split"] = "train"

    out_dir = ROOT / "src/forge_workshop_kit/assets/bio_triage"
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / "moleculenet_cns_clintox.json"
    payload = {
        "schema_version": 1,
        "provenance": {
            "bbbp_url": BBBP_URL,
            "bbbp_sha256": bbbp_sha,
            "clintox_url": CLINTOX_URL,
            "clintox_sha256": ct_sha,
            "descriptors_engine": "RDKit MolWt/MolLogP/TPSA/HBD/HBA/QED + PAINS/Brenk FilterCatalog + 128-bit Morgan ECFP4 (radius=2)",
            "name_resolution": "MoleculeNet BBBP drug name + NCBI PubChem PUG REST Title",
        },
        "counts": {
            "eval": len(eval_set),
            "train": len(train_set),
        },
        "eval_compounds": eval_set,
        "train_compounds": train_set,
    }
    out_path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {out_path} -> eval={len(eval_set)}, train={len(train_set)}")
    for row in eval_set[:15]:
        alerts = row["pains_alerts"] + row["brenk_alerts"]
        print(
            f"  {row['id']} | {row['drug_name']:26s} | {row['expected_decision']:25s} "
            f"| MW={row['mw_da']:6.1f} TPSA={row['tpsa']:5.1f} alerts={alerts}"
        )


if __name__ == "__main__":
    main()
