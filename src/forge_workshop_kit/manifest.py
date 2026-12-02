"""Workshop names and steps, without importing either lesson's runtime."""

import json
from copy import deepcopy
from functools import cache
from importlib.resources import files


@cache
def _manifest():
    return json.loads(
        files("forge_workshop_kit").joinpath("workshops.json").read_text(encoding="utf-8")
    )


def list_templates():
    """Return independent copies so callers cannot change shared metadata."""
    return tuple(deepcopy(_manifest()["templates"]))


def list_workshops():
    return tuple(row for row in list_templates() if row["kind"] == "workshop")


def list_mini_workshops():
    """Return condensed 55-minute workshop editions without altering list_templates()."""
    return tuple(deepcopy(_manifest().get("mini_workshops", [])))


def get_mini_workshop(identifier):
    for row in list_mini_workshops():
        if identifier in (row["slug"], row.get("mini_slug"), row["id"]):
            return row
    raise ValueError(f"Unknown mini workshop: {identifier}")


def get_workshop(workshop_id):
    for row in (*list_templates(), *list_mini_workshops()):
        if row["id"] == workshop_id:
            return row
    raise ValueError(f"Unknown workshop: {workshop_id}")


def template(slug):
    for row in (*list_templates(), *list_mini_workshops()):
        if row["slug"] == slug:
            return row
    raise ValueError(f"Unknown notebook template: {slug}")


def authoring(slug):
    """Authoring metadata is separate from participant runtime contracts."""
    return template(slug).get("authoring", {})


def deck_templates():
    return tuple(row for row in list_workshops() if row.get("authoring", {}).get("deck"))


def mini_deck_templates():
    return tuple(row for row in list_mini_workshops() if row.get("authoring", {}).get("deck"))
