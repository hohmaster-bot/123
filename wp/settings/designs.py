"""Design profiles (package 75 A, owner 2026-12-21: "the design is a thing of its own, kept by the program; every character
has its own design, panel and rules; never the things, only the design").

A design = how the program looks: the app settings marked "design" in the schema (theme, density, text, flask sizes ...)
and the two layout profiles, classic (blocks, tabs, strips, the size of the quick panel) and lite (package 75 D). What
points to the things of ONE character stays with the character and is never copied: the cells of the quick panel, the radial
menus (package 79), the "!"
notes, the order of its pools (OWN_FIELDS, OWN_KEYS). Game data is not here at all; the rule set is in the character.

AppSettings keeps: designs = ({"id", "name", "content"}, ...); design = the id of the live one; owners = {character name:
{"design": id, "own": {...}}}; owner = the character whose own part is live. LIVE = the usual values and profiles: every
reader and every command works on them as before; the record of the live design has no content, the record of the live
owner no "own": a thing is written in one place only.

enter(app, name, names) = the character `name` is opened: its own part and its design become live. A character of `names`
without a record gets the shipped look (owner, package 76, Q516); only while no character has a design yet it gets the look of
now, which belongs to nobody. given(app, name, did) = the look the player chose for a new character. Commands: design_choose, design_copy, design_rename, design_delete, design_load.
"""
from dataclasses import replace

from wp.commands.base import CommandError
from wp.core.frozen import FrozenDict
from wp.settings import schema as sch
from wp.settings import settings_cmds as sc
from wp.settings import store as st

OWN_FIELDS = ("quick_layout", "radial_menus", "radial_known", "radial_outer_off", "radial_outer_scroll", "notes")
OWN_KEYS = ("pool_order", "pools_large")
NAMES = ("id", "name")
SHIPPED = FrozenDict()                 # a content with nothing in it = the look of the program


def design_keys():
    return tuple(k for k, s in sch.KEYS.items() if s.get("design"))


# ------------------------------------------------------------------ what is live now
def live_content(app):
    out = {"values": {k: app.values[k] for k in design_keys() if k in app.values}}
    for mode in st.MODES:
        out[mode] = {k: v for k, v in st.profile(app, mode).items() if k not in NAMES + OWN_FIELDS}
    return st.freeze(out)


def live_own(app):
    prof = st.profile(app, "classic")
    return st.freeze({"values": {k: app.values[k] for k in OWN_KEYS if k in app.values},
                      "fields": {k: prof[k] for k in OWN_FIELDS if k in prof}})


def _put(app, keys, values):
    """The app values with these keys taken only from `values`."""
    kept = {k: v for k, v in app.values.items() if k not in keys}
    return replace(app, values=FrozenDict(dict(kept, **{k: v for k, v in dict(values).items() if k in keys})))


def _set_profile(app, mode, prof):
    return sc._with_profile(app, mode, st.freeze(prof))


def _show_content(app, content):
    app = _put(app, design_keys(), content.get("values", {}))
    for mode in st.MODES:
        now = st.profile(app, mode)
        new = dict(content.get(mode) or st._shipped_profiles()[mode][0])
        keep = {k: now[k] for k in NAMES + OWN_FIELDS if k in now}
        app = _set_profile(app, mode, dict({k: v for k, v in new.items() if k not in NAMES + OWN_FIELDS}, **keep))
    return app


def _show_own(app, own):
    app = _put(app, OWN_KEYS, own.get("values", {}))
    prof = {k: v for k, v in st.profile(app, "classic").items() if k not in OWN_FIELDS}
    prof.update({k: v for k, v in dict(own.get("fields", {})).items() if k in OWN_FIELDS})
    return _set_profile(app, "classic", prof)


# ------------------------------------------------------------------ records
def record(app, did):
    return next((d for d in app.designs if d["id"] == did), None)


def content(app, did):
    return live_content(app) if did == app.design else record(app, did).get("content", FrozenDict())


def own(app, name):
    return live_own(app) if name == app.owner else app.owners[name].get("own", FrozenDict())


def users(app, did):
    return tuple(sorted(n for n, o in app.owners.items() if o["design"] == did))


def _add(app, name, data):
    did, counter = sc._new_id(app, name, (d["id"] for d in app.designs))
    rec = st.freeze({"id": did, "name": name, "content": data})
    return replace(app, designs=app.designs + (rec,), counter=counter), did


def _record(app, rec):
    return replace(app, designs=tuple(st.freeze(rec) if d["id"] == rec["id"] else d for d in app.designs))


def _owner(app, name, rec):
    return replace(app, owners=FrozenDict(dict(app.owners, **{name: st.freeze(rec)})))


def adopt(app, names):
    """Every character without a record gets a design of its own: the shipped look, no cells and no notes. The look, the cells
    and the notes of now go to it only while they belong to nobody."""
    data, mine = SHIPPED if app.owners else live_content(app), live_own(app) if not app.owner else st.freeze({})
    for name in names:
        if name not in app.owners:
            app, did = _add(app, name, data)
            app = _owner(app, name, {"design": did, "own": mine})
    return app


def given(app, name, did=""):
    """A new character with a look of the player's choice: its own copy of the design `did`, "" = the shipped look."""
    app, new = _add(app, name, content(app, _need(app, did)["id"]) if did else SHIPPED)
    return _owner(app, name, {"design": new, "own": FrozenDict()})


def _stow(app):
    """The live design and the live own part written into their records."""
    if record(app, app.design) is not None:
        app = _record(app, dict(record(app, app.design), content=live_content(app)))
    if app.owner in app.owners:
        app = _owner(app, app.owner, dict(app.owners[app.owner], own=live_own(app)))
    return replace(app, design="", owner="")


def _show(app, name):
    """Nothing is live (after _stow): the character `name` comes on."""
    rec = app.owners[name]
    app = _show_content(app, content(app, rec["design"]))
    app = _show_own(app, rec.get("own", FrozenDict()))
    app = _record(app, {k: v for k, v in record(app, rec["design"]).items() if k != "content"})
    return replace(_owner(app, name, {"design": rec["design"]}), design=rec["design"], owner=name)


def enter(app, name, names=()):
    app = adopt(app, tuple(names) + (name,))
    if name == app.owner and app.owners[name]["design"] == app.design:
        return app
    return _show(_stow(app), name)


# ------------------------------------------------------------------ the files of the characters
def copied(app, name, new_name):
    """The character was copied (duplicate, "Save as"): the same things, so the same cells; its own copy of the design."""
    if name not in app.owners:
        return app
    app, did = _add(app, new_name, content(app, app.owners[name]["design"]))
    return _owner(app, new_name, {"design": did, "own": own(app, name)})


def renamed(app, name, new_name):
    if name not in app.owners:
        return app
    rec = record(app, app.owners[name]["design"])
    if rec["name"] == name and len(users(app, rec["id"])) == 1:        # the design named after its character
        app = _record(app, dict(rec, name=new_name))
    owners = {new_name if n == name else n: o for n, o in app.owners.items()}
    return replace(app, owners=FrozenDict(owners), owner=new_name if app.owner == name else app.owner)


def removed(app, name):
    """The character went to the trash: its design stays in the list as a saved one."""
    if name == app.owner:
        app = _show_own(_stow(app), {})
    return replace(app, owners=FrozenDict({n: o for n, o in app.owners.items() if n != name}))


def view(app, names=()):
    """((id, name, is it the live one, the characters that use it), ...), and the characters whose design can be loaded."""
    return {"designs": tuple((d["id"], d["name"], d["id"] == app.design, users(app, d["id"])) for d in app.designs),
            "owner": app.owner,
            "others": tuple(n for n in sorted(app.owners) if n != app.owner and (not names or n in names))}


# ------------------------------------------------------------------ commands
def _need(app, did):
    rec = record(app, did or app.design)
    if rec is None:
        raise CommandError("no design %r" % (did,), "not_found", values=("designs", did))
    return rec


def _open(app):
    if app.owner not in app.owners:
        raise CommandError("no character is open", "no_character")
    return app.owner


@sc.settings_command
def design_choose(app, did=""):
    """The open character uses this design from now on."""
    name, rec = _open(app), _need(app, did)
    if rec["id"] == app.design:
        return sc.SettingsResult(app, {"id": rec["id"]})
    app = _stow(app)
    app = _owner(app, name, dict(app.owners[name], design=rec["id"]))
    return sc.SettingsResult(_show(app, name), {"id": rec["id"]})


@sc.settings_command
def design_copy(app, did="", name=""):
    """A saved copy of a design ("" = the one shown now)."""
    rec = _need(app, did)
    if not str(name).strip():
        raise CommandError("a profile needs a name", "name_needed")
    app, new = _add(app, str(name).strip(), content(app, rec["id"]))
    return sc.SettingsResult(app, {"id": new})


@sc.settings_command
def design_rename(app, did="", name=""):
    rec = _need(app, did)
    if not str(name).strip():
        raise CommandError("a profile needs a name", "name_needed")
    return sc.SettingsResult(_record(app, dict(rec, name=str(name).strip())), {"id": rec["id"]})


@sc.settings_command
def design_delete(app, did=""):
    """A design somebody uses is refused: that character would be left without one."""
    rec = _need(app, did)
    who = users(app, rec["id"])
    if who or rec["id"] == app.design:
        raise CommandError("the design is used by %s" % ", ".join(who), "design_used", values=(", ".join(who),))
    return sc.SettingsResult(replace(app, designs=tuple(d for d in app.designs if d["id"] != rec["id"]),
                                     retired=app.retired + (rec["id"],)), {"id": rec["id"]})


@sc.settings_command
def design_load(app, did="", character=""):
    """"Load the profile of a character": the design of another character (or a saved one) COPIED over the design of the open
    one. A design other characters use too is left alone: the open character gets its own copy then."""
    name = _open(app)
    if character and character not in app.owners:
        raise CommandError("no character %r" % (character,), "not_found", values=("characters", character))
    src = _need(app, app.owners[character]["design"] if character else did)
    if src["id"] == app.design:
        return sc.SettingsResult(app, {"id": app.design})
    data = content(app, src["id"])
    if len(users(app, app.design)) > 1:
        app, new = _add(_stow(app), name, data)
        app = _show(_owner(app, name, dict(app.owners[name], design=new)), name)
    else:
        app = _show_content(app, data)
    return sc.SettingsResult(app, {"id": app.design})
