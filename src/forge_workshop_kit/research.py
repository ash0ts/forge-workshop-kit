"""Small inspectable research operations. The notebook owns their ordering."""
import ast
import difflib
import json

from .provider import validated_json
from .session import digest
from .traces import export_trace, event

SYSTEM = '''You edit a small PyTorch forecasting experiment. Return JSON only.
You receive current source and training/validation evidence. Final test data and scores are unavailable.
Preserve interfaces build_model(input_shape, config), training_loss(prediction,target,mask), and fit(model,x,y,mask,config).
Model input is [batch,2,64,64], output [batch,1,64,64]. The fixed independent metric is disk-masked absolute error.
You may change model, features, loss and training implementation. Use only torch, numpy and Python math.
Respect config steps, batch_size and seed. Do not read files, network, environment, labels outside supplied training tensors, or change evaluation.
Prefer a small, testable change with a concrete rationale. Keep the model and execution CPU-sized.
Code is reviewed before execution. A KEEP decision is valid. Never invent an observed improvement.'''


def validate_source(source):
    if len(source.encode()) > 40000:
        raise ValueError('Candidate source exceeds 40 KB.')
    tree=ast.parse(source)
    functions={node.name for node in tree.body if isinstance(node,ast.FunctionDef)}
    if not {'build_model','training_loss','fit'} <= functions:
        raise ValueError('Candidate must preserve build_model, training_loss and fit.')
    for node in ast.walk(tree):
        if isinstance(node,(ast.Import,ast.ImportFrom)):
            modules=[node.module] if isinstance(node,ast.ImportFrom) else [a.name for a in node.names]
            if any(not m or m.split('.')[0] not in ('torch','numpy','math') for m in modules):
                raise ValueError('Research code imports must be torch, numpy or math.')
    return source


def diff(before,after):
    return ''.join(difflib.unified_diff(before.splitlines(True),after.splitlines(True),
                                       fromfile='previous/candidate.py',tofile='proposed/candidate.py'))


def propose(session, number, source, evidence):
    # Structured evidence allowlist, not a directory dump that might contain final results.
    if evidence.get('split') != 'validation':
        raise ValueError('Improvement requires validation evidence, not final-test records.')
    allowed={k:evidence[k] for k in ('split','config','metrics','losses','errors','trace','lessons') if k in evidence}
    events=[]
    if evidence.get('stage_id'):
        def read_validation():
            row=session.read()['stages'][evidence['stage_id']]
            if row['inputs'].get('split')!='validation':
                raise ValueError('The selected execution is not a validation run.')
            return {'config':row['config'],'metrics':row['result']['metrics'],'source_fingerprint':row['source_fingerprint']}
        _,observed=event('read_validation_evidence',{'execution':evidence['stage_id']},read_validation)
        events.append(observed)
    with session.stage(f'images/round-{number}/propose',sources={'candidate.py':source},inputs=allowed) as stage:
        if stage.needs_run:
            prompt={'mission':'Propose two competing code changes. Return candidates: [{title,rationale,decision,source}, ...] with exactly two entries. decision is CHANGE or KEEP; source is complete Python.',
                    'source':source,'evidence':allowed}
            def validate(value):
                if len(value.get('candidates',[]))!=2:
                    raise ValueError('The proposal must contain exactly two candidates.')
                for candidate in value['candidates']:
                    validate_decision(candidate,source)
            proposal,call=validated_json(session,stage.id,[{'role':'system','content':SYSTEM},
                {'role':'user','content':json.dumps(prompt)}],validate,max_tokens=16384)
            candidates=proposal['candidates']
            for candidate in candidates:
                candidate['fingerprint']=digest({'candidate.py':candidate['source']})
                candidate['diff']=diff(source,candidate['source'])
            files=[]
            for index,candidate in enumerate(candidates):
                path=stage.output_dir/f'candidate-{index}.py'
                def save_candidate():
                    path.write_text(candidate['source'], encoding="utf-8", newline="\n")
                    return {'file':path.name,'source_fingerprint':candidate['fingerprint']}
                _,observed=event('save_candidate_code',{'candidate':index,'decision':candidate['decision']},save_candidate)
                events.append(observed);files.append(path)
            stage.record({'candidates':candidates,'request_id':call['id'],'mission':prompt['mission'],'events':events},files=files)
    return stage.result,stage.id


def validate_decision(decision,source):
    if decision.get('decision') not in ('KEEP','CHANGE') or not decision.get('rationale'):
        raise ValueError('A completed CHANGE or KEEP decision and rationale are required.')
    if decision['decision']=='KEEP':
        if decision.get('source',source)!=source:
            raise ValueError('KEEP cannot change executed code.')
        decision['source']=source
    else:
        validate_source(decision.get('source',''))
        if decision['source']==source:
            raise ValueError('CHANGE has no code change. Use KEEP.')


def normalize_composition(decision):
    """Keep the recorded wording when a model returns a lessons array."""
    normalized = dict(decision)
    if all(isinstance(decision.get(key), str) and decision[key].strip()
           for key in ('lesson', 'limits')):
        return normalized
    lessons = decision.get('lessons')
    if not isinstance(lessons, list) or not lessons or not all(
        isinstance(item, dict) and all(isinstance(item.get(key), str) and item[key].strip()
                                      for key in ('lesson', 'limits')) for item in lessons):
        raise ValueError('Composition requires an evidence-backed lesson and its limits.')
    for key in ('lesson', 'limits'):
        normalized[key] = '\n'.join(item[key] for item in lessons)
    normalized['lesson_normalization'] = 'Copied from the saved lessons array; no new inference.'
    return normalized


def validate_composition(decision, source):
    validate_decision(decision, source)
    normalize_composition(decision)


def compose(session, number, source, previous, candidates):
    if previous.get('split') != 'validation' or any(c.get('split')!='validation' for c in candidates):
        raise ValueError('Only validation probes can enter composition.')
    fields = ('stage_id', 'source', 'split', 'config', 'metrics', 'losses', 'errors',
              'trace', 'lessons', 'title', 'rationale', 'fingerprint')
    def evidence(record):
        return {key: record[key] for key in fields if key in record}
    context=dict(previous=evidence(previous),candidates=[evidence(c) for c in candidates],source=source)
    with session.stage(f'images/round-{number}/compose',sources={'candidate.py':source},inputs=context) as stage:
        if stage.needs_run:
            mission='Retain, select, or combine the tested changes. Return title, decision (CHANGE or KEEP), rationale, source (complete code), lesson and limits. Do not describe an untested composition as an improvement.'
            decision,call=validated_json(session,stage.id,[{'role':'system','content':SYSTEM},
                {'role':'user','content':json.dumps({'mission':mission,**context})}],
                lambda value: validate_composition(value,source),max_tokens=16384)
            decision = normalize_composition(decision)
            decision['diff']=diff(source,decision['source'])
            decision['fingerprint']=digest({'candidate.py':decision['source']})
            path=stage.output_dir/'composition.py'
            def save_composition():
                path.write_text(decision['source'], encoding="utf-8", newline="\n")
                return {'file':path.name,'source_fingerprint':decision['fingerprint']}
            _,observed=event('save_composed_code',{'decision':decision['decision']},save_composition)
            stage.record({'decision':decision,'request_id':call['id'],'mission':mission,'events':[observed]},files=[path])
    return {**stage.result, 'decision': normalize_composition(stage.result['decision'])},stage.id


def trace_decision(session,stage_id):
    state=session.read()
    stage=state['stages'][stage_id]
    # Include every transport attempt for this operation, not just the successful response.
    requests=[r for key,r in state['requests'].items() if key.startswith(stage_id+'/') and r.get('ended_at')]
    return export_trace(session,stage_id,stage['result']['mission'],stage['result'].get('events',[]),requests,
                        agent_name='solar-research-scientist')


def probe_frontier_fleet(session, number, parent, candidates, runner, *, max_workers=2):
    """Execute reviewed candidate branches in parallel while recording parent run-fork lineage."""
    from concurrent.futures import ThreadPoolExecutor

    if len(candidates) != 2:
        raise ValueError('Frontier fleet expects two reviewed candidates (Branch A and Branch B).')
    prefix = f'images/round-{number}/'
    parent_stage_id = parent.get('stage_id')
    prior_lessons = list(parent.get('lessons') or [])

    for index, candidate in enumerate(candidates):
        review_rows = [
            row for row in session.completed()
            if row['name'] == prefix + f'review-{index}'
        ]
        if not review_rows or review_rows[-1]['result'].get('reviewed_fingerprint') != candidate['fingerprint']:
            raise ValueError(f'Review Candidate {"AB"[index]} diff before launching the parallel Frontier Fleet.')

    def _run_branch(index_and_candidate):
        idx, cand = index_and_candidate
        branch_label = f'branch-{"AB"[idx]}'
        probe_name = prefix + f'probe-{idx}'
        try:
            executed = runner(probe_name, cand['source'], dict(parent['config']))
        except Exception as error:
            failed = [row for row in session.read()['stages'].values() if row['name'] == probe_name]
            executed = {
                'stage_id': failed[-1]['id'] if failed else None,
                'source': cand['source'],
                'config': dict(parent['config']),
                'split': 'validation',
                'errors': [str(error)],
                'metrics': {},
            }
        enriched = {
            **executed,
            'title': cand['title'],
            'rationale': cand['rationale'],
            'fork_from_stage': parent_stage_id,
            'frontier_branch': branch_label,
            'shared_lessons': prior_lessons,
        }
        with session.stage(prefix + f'probe-result-{idx}', inputs={'candidate_fingerprint': cand['fingerprint']}) as st:
            if st.needs_run:
                st.record(enriched)
            return st.result

    bounded_workers = max(1, min(int(max_workers), 4))
    with ThreadPoolExecutor(max_workers=bounded_workers) as pool:
        results = list(pool.map(_run_branch, enumerate(candidates)))
    return results


def _compute_units(config: dict | None) -> float:
    cfg = config or {}
    steps = float(cfg.get('steps') or 40)
    batch = float(cfg.get('batch_size') or 8)
    width = float(cfg.get('width') or 8)
    return round(steps * batch * max(width / 8.0, 0.5), 2)


def choose_adoption_with_compass(
    parent: dict,
    executed: dict,
    *,
    max_compute_multiplier: float = 4.0,
    min_relative_gain_for_heavy: float = 0.01,
) -> tuple[dict, str]:
    """Adopt a candidate only when its validation gain justifies its compute multiplier."""
    parent_err = float(parent.get('metrics', {}).get('validation_error', float('inf')))
    cand_err = float(executed.get('metrics', {}).get('validation_error', float('inf')))
    if not (cand_err < parent_err):
        return parent, 'Retained parent: candidate did not lower validation error.'
    parent_units = max(_compute_units(parent.get('config')), 1.0)
    cand_units = _compute_units(executed.get('config'))
    multiplier = cand_units / parent_units
    rel_gain = (parent_err - cand_err) / parent_err if parent_err > 0 else 0.0
    if multiplier > max_compute_multiplier and rel_gain < min_relative_gain_for_heavy:
        return (
            parent,
            f'Compute Compass rejected underperforming investment ({multiplier:.1f}x compute for {rel_gain * 100:.2f}% MAE gain).',
        )
    return (
        executed,
        f'Adopted candidate ({rel_gain * 100:.2f}% validation MAE improvement at {multiplier:.2f}x compute).',
    )


def compute_compass_summary(session, parent: dict | None = None) -> dict:
    """Combine compute consumption/efficiency with validation modeling progress across branches."""
    state = session.read()
    requests_map = state.get('requests') or {}
    stages = [
        row for row in state.get('stages', {}).values()
        if row.get('status') == 'complete'
        and (
            row['name'].startswith('images/manual-')
            or '/probe-result-' in row['name']
            or row['name'].endswith('/composition-result')
        )
    ]
    stages.sort(key=lambda r: (r.get('started_at', 0), r['name']))

    baseline_err = (
        float(parent['metrics']['validation_error'])
        if parent and parent.get('metrics', {}).get('validation_error') is not None
        else None
    )
    baseline_units = _compute_units(parent.get('config')) if parent else None

    entries = []
    for row in stages:
        res = row.get('result') or {}
        metrics = res.get('metrics') or {}
        val_err = metrics.get('validation_error')
        cfg = res.get('config') or row.get('config') or {}
        units = _compute_units(cfg)
        wall_s = max(round(float(row.get('ended_at', row.get('started_at', 0))) - float(row.get('started_at', 0)), 3), 0.001)
        if baseline_err is None and val_err is not None:
            baseline_err = float(val_err)
            baseline_units = units

        rel_gain = (
            round((baseline_err - float(val_err)) / baseline_err, 5)
            if (baseline_err and val_err is not None)
            else None
        )
        comp_mult = round(units / max(baseline_units or units, 1.0), 2)
        gain_per_klu = round((rel_gain * 1000.0) / max(units, 1.0), 5) if rel_gain is not None else None

        # Count any proposal/composition tokens tied to the round prefix.
        round_prefix = '/'.join(row['name'].split('/')[:2]) + '/'
        round_tokens = 0
        for r_key, req_row in requests_map.items():
            st_match = state.get('stages', {}).get(r_key.split('/')[0], {})
            if st_match.get('name', '').startswith(round_prefix):
                usage = (req_row.get('response') or {}).get('usage') or {}
                if isinstance(usage, dict):
                    round_tokens += int(usage.get('prompt_tokens') or 0) + int(usage.get('completion_tokens') or 0)

        entries.append({
            'stage_id': row['id'],
            'name': row['name'],
            'title': res.get('title') or row['name'],
            'fork_from_stage': res.get('fork_from_stage'),
            'frontier_branch': res.get('frontier_branch') or ('manual' if 'manual-' in row['name'] else 'composed'),
            'validation_error': float(val_err) if val_err is not None else None,
            'relative_gain': rel_gain,
            'compute_units': units,
            'compute_multiplier': comp_mult,
            'wall_seconds': wall_s,
            'gain_per_1k_compute_units': gain_per_klu,
            'agent_tokens': round_tokens,
            'has_error': bool(res.get('errors')),
        })

    valid = [e for e in entries if e['validation_error'] is not None and not e['has_error']]
    for item in entries:
        if item['has_error'] or item['validation_error'] is None:
            item['pareto_optimal'] = False
            item['investment_status'] = 'failed'
            continue
        dominated = any(
            other['stage_id'] != item['stage_id']
            and other['validation_error'] <= item['validation_error']
            and other['compute_units'] <= item['compute_units']
            and (
                other['validation_error'] < item['validation_error']
                or other['compute_units'] < item['compute_units']
            )
            for other in valid
        )
        item['pareto_optimal'] = not dominated
        if not dominated and item['validation_error'] == min(v['validation_error'] for v in valid):
            item['investment_status'] = 'frontier_leader'
        elif not dominated:
            item['investment_status'] = 'pareto_efficient'
        elif (item['compute_multiplier'] or 1.0) > 1.5 and (item['relative_gain'] or 0.0) < 0.01:
            item['investment_status'] = 'underperforming_compute'
        else:
            item['investment_status'] = 'dominated_branch'

    leader = min(valid, key=lambda e: (e['validation_error'], e['compute_units']), default=None)
    underperforming = [e['name'] for e in entries if e['investment_status'] == 'underperforming_compute']
    return {
        'entries': entries,
        'frontier_leader': leader['name'] if leader else None,
        'pareto_count': sum(1 for e in entries if e['pareto_optimal']),
        'underperforming_branches': underperforming,
    }


def compute_compass_svg(summary: dict) -> str:
    """Render a self-contained SVG Compute Compass Pareto plot (Compute Units vs. Validation MAE)."""
    from html import escape

    valid = [e for e in summary.get('entries', []) if e.get('validation_error') is not None]
    if not valid:
        return '<p style="font-size:13px;color:#526b66">Run at least one image model or frontier probe to populate Compute Compass.</p>'

    xs = [float(e['compute_units']) for e in valid]
    ys = [float(e['validation_error']) for e in valid]
    min_x, max_x = min(xs), max(xs)
    min_y, max_y = min(ys), max(ys)
    span_x = max(max_x - min_x, max(min_x * 0.2, 10.0))
    span_y = max(max_y - min_y, max(min_y * 0.1, 0.005))

    width, height = 680, 240
    pad_l, pad_r, pad_t, pad_b = 68, 28, 26, 42
    plot_w = width - pad_l - pad_r
    plot_h = height - pad_t - pad_b

    def sx(val: float) -> float:
        return pad_l + ((val - min_x) / span_x) * plot_w if max_x > min_x else pad_l + plot_w * 0.45

    def sy(val: float) -> float:
        # Lower MAE is better -> place lower error higher visually? Keep standard Y axis (bottom=low MAE, top=high MAE) with explicit label.
        return pad_t + plot_h - ((val - min_y) / span_y) * plot_h if max_y > min_y else pad_t + plot_h * 0.5

    pareto_pts = sorted([e for e in valid if e.get('pareto_optimal')], key=lambda e: e['compute_units'])
    polyline = ''
    if len(pareto_pts) >= 2:
        coords = ' '.join(f"{sx(p['compute_units']):.1f},{sy(p['validation_error']):.1f}" for p in pareto_pts)
        polyline = f'<polyline points="{coords}" fill="none" stroke="#237a6c" stroke-width="2" stroke-dasharray="5,4"/>'

    circles = []
    for idx, entry in enumerate(valid):
        cx, cy = sx(entry['compute_units']), sy(entry['validation_error'])
        status = entry.get('investment_status', '')
        fill = '#237a6c' if status in ('frontier_leader', 'pareto_efficient') else ('#c17b40' if status == 'underperforming_compute' else '#6a7f7a')
        short = escape(entry['name'].replace('images/', ''))
        right_side = cx > (pad_l + plot_w * 0.66)
        tx = cx - 9.0 if right_side else cx + 9.0
        anchor = 'end' if right_side else 'start'
        ty = min(max(cy + 4 - (idx % 2) * 11, pad_t + 12), pad_t + plot_h - 6)
        circles.append(
            f'<g><circle cx="{cx:.1f}" cy="{cy:.1f}" r="6" fill="{fill}" stroke="#ffffff" stroke-width="1.5">'
            f'<title>{short}: MAE={entry["validation_error"]:.5f}, Compute={entry["compute_units"]}</title></circle>'
            f'<text x="{tx:.1f}" y="{ty:.1f}" text-anchor="{anchor}" font-size="11" fill="#163c43" font-family="IBM Plex Mono, monospace">{short}</text></g>'
        )

    return (
        f'<svg viewBox="0 0 {width} {height}" role="img" aria-label="Compute Compass Pareto frontier of compute units versus validation MAE" '
        'style="width:100%;max-width:680px;height:auto;border:1px solid #b7c7c0;border-radius:8px;background:#fbfaf5">'
        f'<text x="{pad_l}" y="17" font-size="12" font-weight="600" fill="#163c43" font-family="IBM Plex Sans, sans-serif">'
        'Compute Compass · Validation MAE vs. Compute Units (lower-left = higher efficiency)</text>'
        f'<line x1="{pad_l}" y1="{pad_t}" x2="{pad_l}" y2="{pad_t + plot_h}" stroke="#8ca39c"/>'
        f'<line x1="{pad_l}" y1="{pad_t + plot_h}" x2="{pad_l + plot_w}" y2="{pad_t + plot_h}" stroke="#8ca39c"/>'
        f'<text x="{pad_l - 8}" y="{pad_t + 10}" text-anchor="end" font-size="10" fill="#526b66" font-family="IBM Plex Mono, monospace">{max_y:.4f}</text>'
        f'<text x="{pad_l - 8}" y="{pad_t + plot_h}" text-anchor="end" font-size="10" fill="#526b66" font-family="IBM Plex Mono, monospace">{min_y:.4f}</text>'
        f'<text x="{pad_l}" y="{height - 10}" font-size="10" fill="#526b66" font-family="IBM Plex Mono, monospace">Compute: {min_x:.0f} units</text>'
        f'<text x="{pad_l + plot_w}" y="{height - 10}" text-anchor="end" font-size="10" fill="#526b66" font-family="IBM Plex Mono, monospace">{max_x:.0f} units</text>'
        + polyline
        + ''.join(circles)
        + '</svg>'
    )


def freeze(session, versions, dataset_fingerprint):
    """Caller supplies tested versions; the freeze verifies their saved training receipts."""
    for label,version in versions.items():
        if label=='persistence':
            continue
        row=session.read()['stages'].get(version['stage_id'])
        if not row or row['status']!='complete' or row['sources'].get('candidate.py')!=version['source']:
            raise ValueError('Freeze requires a completed execution of exactly this source.')
    with session.stage('images/freeze',inputs={'versions':versions,'dataset':dataset_fingerprint}) as stage:
        if stage.needs_run:
            stage.record({'versions':versions,'dataset_fingerprint':dataset_fingerprint})
    return stage.result,stage.id
