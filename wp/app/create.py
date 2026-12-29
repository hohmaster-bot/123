"""Package 79b part A: making an own thing - first WHAT, then only its fields. Qt-free (data: forms.json "views", "chooser").

A VIEW is a type of the chooser: the catalog kind, the preset values, the sections of its form. view_of(kind, entry) = the
view an existing entry is edited with. A new entry = preset + seed (a catalog entry taken as a pattern) + what the player
typed; "take" adds it to the sheet at once with the ordinary command (catalog_add).
"""
from wp.app import forms, ui_data
from wp.catalog import store as cs
from wp.core import weapons as wpn
from wp.model import ids

VIEWS, CHOOSER = forms.DEF["views"], forms.DEF["chooser"]
SPECIAL = "@"                              # a field "@name" is a widget of its own (wp/ui/create_boxes.py)
EFFECTS = {"@effects": "effects", "@effects_off": "effects_off", "@effects_on": "effects_on"}
USAGE, COST = "@usage", "@cost"
BOX_FIELDS = {"@orglines": "lines", "@attacks": "maneuvers", "@press_status": "use_status"}       # package 84: a box whose field has another name
MANEUVERS, STANCES = "@maneuvers", "@stances"       # "@lines" too (package 83 D1)
WEAPONS = "weapons"
SECTIONS = ("main", "effects", "use", "extra", "all")
NOT_SEEDED = ("id", "sample", "name_en", "name_i18n", "source", "from_friend")     # of a pattern: the new entry is not it
ANY_OF_KIND = ("ability", "feat", "attack", "buff", "debuff", "poison", "strike")     # every entry of the kind can be the pattern
BY_KIND = {"race_abilities": "race_ability", "class_abilities": "class_ability", "classes": "class", "skills": "skill",
           "trainings": "training", "summon_templates": "summon", "weapons": "weapon", "spells": "spell",
           "organizations": "organization"}
BASE_KIND_OF_ITEMS = "base"
GROUP_LEVELS = wpn.MAX_LEVEL               # the levels a weapon group or a style is trained in
pool_slug = ids.slug                       # the id of an own resource made in a form
new_id = ids.make_id                       # (a name, the ids that are taken) -> an id of a row


def view_of(kind, entry):
    """The view an entry of this kind is edited with; "" = the kind has no view (the plain form)."""
    if kind in BY_KIND:
        return BY_KIND[kind]
    if kind == "armor_shields":
        return "shield" if entry.get("kind") == "shield" else "armor"
    if kind == "items":
        if entry.get("base_buff") or entry.get("kind") == BASE_KIND_OF_ITEMS:
            return "base_buff"
        if entry.get("consumable"):
            return "consumable"
        return "worn" if entry.get("slot") else "thing"
    if kind == "feats":
        if entry.get("maneuvers") and not entry.get("effects") and not entry.get("use_cost") and not entry.get("use_status") and not entry.get("cost"):
            return "attack"                    # package 99: nothing but a special attack
        return "ability" if entry.get("use_cost") or entry.get("use_status") else "feat"
    if kind == "statuses":
        if entry.get("strike"):                # package 87A: a switch of the damage
            return "strike"
        if entry.get("per_tick_hp") or entry.get("per_tick_dice"):
            return "poison"
        return "debuff" if entry.get("kind") == "debuff" else "buff"
    if kind == "weapon_groups":
        return "style" if entry.get("style") else "group"
    return ""


def group_of(kind):
    """The chooser group that fits a catalog kind ("" = the All tab)."""
    return next((g for g, types in CHOOSER if any(VIEWS[t]["kind"] == kind for t in types)), "")


def kind_of(view):
    return VIEWS[view]["kind"]


def _entry(session, kind, eid):
    return ui_data.catalog_entry(session, kind, eid)


def patterns(session, view):
    """((id, name), ...): the catalog entries that can be the pattern of this view, by name."""
    spec = VIEWS[view]
    if not spec.get("template"):
        return ()
    kind, match = spec["kind"], spec.get("match", {})
    out = []
    for e, _layer in cs.merged(session.catalog(kind)):
        if match and any(e.get(k) != v for k, v in match.items()):
            continue
        if view not in ANY_OF_KIND and not match and view_of(kind, e) != view:
            continue
        out.append((e["id"], str(e.get("name") or e["id"])))
    return tuple(sorted(out, key=lambda x: (x[1].casefold(), x[0])))


def seed(session, view, eid="", name_of=None, preset=None):
    """The start values of a new entry: the pattern (its name said as the player's own), then the preset of the view and
    of the chooser where the pattern says nothing."""
    spec, out = VIEWS[view], {}
    if eid:
        e = _entry(session, spec["kind"], eid) or {}
        out = {k: v for k, v in e.items() if k not in NOT_SEEDED}
        if name_of is not None:
            out["name"] = name_of(str(e.get("name") or eid))
        if spec["kind"] == WEAPONS and not out.get("wkind"):      # package 99: made of a longsword = counts as a longsword
            out["wkind"] = eid
    for k, v in dict(spec.get("preset", {}), **(preset or {})).items():
        if out.get(k) in (None, "", []):
            out[k] = list(v) if isinstance(v, list) else v
    return out


def fields(session, view, values, eid=""):
    """The fields of the form of this view: of the entry eid, or of a new one with these start values."""
    spec = VIEWS[view]
    out = forms.fields(session, forms.CATALOG + spec["kind"], eid, None if eid else values)
    choices = spec.get("choices", {})
    return [f._replace(kind=forms.ENUM, choices=tuple(choices[f.key])) if f.key in choices else f for f in out]


def filled(view, key, value):
    """A field that says something of its own (not empty, not what the view presets)."""
    if value is None or value is False or value == "" or (isinstance(value, (list, tuple, dict)) and not value):
        return False
    return VIEWS[view].get("preset", {}).get(key) != value


def layout(view, fs):
    """((section, (key, ...)), ...): the sections of the view with what the kind has; every other field goes to "all"."""
    spec, have = VIEWS[view], [f.key for f in fs]
    used, out = set(), []
    for name in SECTIONS[:-1]:
        keys = tuple(k for k in spec["sections"].get(name, ()) if k in have or k.startswith(SPECIAL))
        used.update(keys)
        out.append((name, keys))
    used.update([EFFECTS[k] for k in used if k in EFFECTS])   # the widget stands for the stored field
    used.update([k[1:] for k in used if k.startswith(SPECIAL)])
    used.update([BOX_FIELDS[k] for k in used if k in BOX_FIELDS])
    if COST in [k for _n, keys in out for k in keys]:
        used.update(("use_cost", "usage", "pools"))           # for a spell too (package 80)
    out.append(("all", tuple(k for k in have if k not in used)))
    return tuple(out)


def _blank(v):
    return v is None or v == "" or (isinstance(v, (str, list, tuple, dict)) and not v)


def compose(view, start, typed, drafts):
    """The fields of the new entry: the start values, over them what the player typed (an emptied field goes) and what the
    special widgets give ({field: value}; empty = none); what the view cannot do without is filled in when still empty
    (a weapon without a group has no attack: the group Basic/simple)."""
    out = dict(start)
    for k, v in list(typed.items()) + list(drafts.items()):
        if _blank(v):
            out.pop(k, None)
        else:
            out[k] = v
    for k, v in VIEWS[view].get("default", {}).items():
        if _blank(out.get(k)):
            out[k] = list(v) if isinstance(v, list) else v
    return out


def take(session, kind, eid, sub=""):
    """The new entry on the sheet with the ordinary free "take"; None when nothing can take it."""
    if session.character is None:
        return None
    p = ui_data.take_params(session, kind, eid)
    if p is None:
        return None
    if sub:
        p = dict(p, sub=sub)
    return session.dispatch(ui_data.take_command(kind, "add"), **p)


def refresh_group(session, gid):
    """Package 79b: a group on the sheet brings what its catalog entry says now; () when it is not on the sheet."""
    ch = session.character
    if ch is None or not any(e.gid == gid for e in ch.weapons):
        return ()
    return (session.dispatch("set_group_grants", wid=gid, entry=_entry(session, "weapon_groups", gid)),)


def add_to_group(session, gid, field, row):
    """Package 79b, "add a maneuver to the group": the row goes into the catalog entry (the player's own copy of a shipped
    one) and the sheet follows. The results, the first refused one ends the work."""
    entry = _entry(session, "weapon_groups", gid) or {}
    rows = list(entry.get(field, ())) + [row]
    r = session.catalog_command("weapon_groups", "catalog_edit_entry", eid=gid, **{field: rows})
    return (r,) + (refresh_group(session, gid) if r.ok else ())


def can_take(session, view):
    from wp.catalog import schema
    return session.character is not None and VIEWS[view]["kind"] in schema.TAKE
