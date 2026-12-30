"""Data the Classic UI needs from the core layers it must not import itself (package 35; D25: wp/ui imports only
wp.app, wp.i18n, wp.theme, wp.panels). Thin read-only helpers over a Session; nothing here changes anything.

journal_kinds() -> the journal kinds (the filter of the Journal tab) + "other".
catalog_kinds() -> every catalog kind (game-module data: nothing is hard-coded in the UI).
catalog_rows(session, kind) -> ((id, name, layer), ...) sorted by id (shipped / override / user entries).
catalog_index(session, source, kind) -> the catalog index of package 39 (sources, types, filtered rows, warnings).
setting_range(key) / profile_field_range(mode, field) -> (min, max) of an app setting / a profile field.
layout_warnings(session, mode) -> the layout warnings of the active profile (never refusals).
background_path(session) -> the file of the own background picture, or "" (none, unknown or missing).
"""
import json
from dataclasses import replace

from wp.catalog import schema as csch
from wp.catalog import store as cs
from wp.commands import journal
from wp.settings import images
from wp.settings import schema as sch
from wp.settings import screen_settings as ss
from wp.settings import store as st


def journal_kinds():
    return tuple(journal.KIND) + (journal.OTHER,)


def catalog_kinds():
    return tuple(csch.KINDS)


WHERE_SOME = ("templates",)            # package 87C S1: a kind that is shown only where the rule set has some of it


def kind_shown(session, kind):
    from wp.app import module_view as mv
    return kind not in WHERE_SOME or bool(mv.listed(session, [e for e, _l in cs.merged(session.catalog(kind))], kind))


def catalog_rows(session, kind):
    return tuple(sorted((e["id"], str(e.get("name") or e.get("title") or ""), layer)
                        for e, layer in cs.merged(session.catalog(kind))))


ALL = ""                               # the "All" choice of the catalog filters (package 39)
PACKS = "packs"                        # package 40: the ready packs (their own tab of the catalog window)


def catalog_index(session, source="", kind="", text="", fields=None):
    """Package 39 (D38): the two filters of the catalog window (wp/catalog/catalog_index.py); works without a
    character. Package 42 P5: fields = the field filters of the kind ({field: value})."""
    from wp.app import creation as cr
    from wp.app import module_view as mv
    from wp.catalog import catalog_index as cix
    fields = dict(fields or {})
    here = fields.get("module") == mv.HERE                     # package 86 F4: whose things are shown
    if here:
        del fields["module"]
    out = cix.index({k: session.catalog(k) for k in csch.KINDS}, source, kind, text, fields)
    if here:
        mid = mv.mid_of(session)
        out["rows"] = tuple(r for r in out["rows"] if mv.shows(r.entry, mid, mv.HERE, r.kind))
    out["rows"] = tuple(r for r in out["rows"]           # package 86: tower bonuses are of the class, not things
                        if not (r.kind == "items" and "tower" in (r.entry.get("tags") or ())))
    if kind in ("", "statuses"):           # package 102, B5: a status of a spell by its English name
        from wp.app import status_names
        out["rows"] = tuple(r._replace(name=status_names.shown(r.entry)) if r.kind == "statuses" else r for r in out["rows"])
    ch = session.character
    if ch is not None:                     # package 83 A11
        out["rows"] = tuple(r for r in out["rows"] if cr.offered(ch, r.kind, r.id))
    return out


def module_name(mid):
    """Package 46 P4: the name of a game module of the module list (wp/catalog/data/modules.json)."""
    from wp.catalog import catalog_filters as cf
    return cf.MODULE_NAMES.get(mid, mid)


def catalog_all(session, kind):
    """Every entry of a kind, the own ones too, as the catalog shows it."""
    return tuple(e for e, _layer in cs.merged(session.catalog(kind)))


def catalog_entry(session, kind, eid):
    """One catalog entry as a plain dict, or None."""
    for e, _layer in cs.merged(session.catalog(kind)):
        if e["id"] == eid:
            return json.loads(json.dumps(e))
    return None


FEAT_WARNINGS = ("option_over", "below_level", "needs", "excludes", "choice_needed")   # the first value is an ability id
NAMED_SECOND = ("needs", "excludes")                                      # the second value too


def _feat_name(session, fid):
    """The name of an ability: the character's record, else the class ability catalog (a copy <id>_<n>: its base)."""
    ch = session.character
    f = next((x for x in (ch.feats if ch is not None else ()) if x.fid == fid), None)
    if f is not None and f.title:
        return f.title
    e = (catalog_entry(session, "class_abilities", fid) or catalog_entry(session, "feats", fid)
         or catalog_entry(session, "race_abilities", fid) or {})
    return str(e.get("name") or fid)




def lock_text(session, tr, why):
    """Package 58 (GP69): the reason a catalog training is locked ("training.locked.<kind>", (id,)) in words, the
    needed ability by its name, a race by the name of its module (the race abilities live in a module); a quirk and
    a tag have no catalog name and stay as written."""
    key, vals = why[0], list(why[1])
    _head, _dot, kind = key.rpartition(".")
    if vals and kind == "feat":
        vals[0] = _feat_name(session, vals[0])
    elif vals and kind == "race":
        vals[0] = module_name(vals[0])
    return tr(key, values=tuple(vals))


def _group_name(session, group, tr):
    """The words of a choice group (creation.group.<id>), else the names of the character's abilities in it ("A, B")."""
    named = tr("creation.group." + group)
    if not named.startswith("creation.group."):          # package 89B: a set of options has its words
        return named
    ch = session.character
    names = [f.title or f.fid for f in (ch.feats if ch is not None else ()) if getattr(f, "group", "") == group]
    return ", ".join(dict.fromkeys(names)) or group


def warning_texts(session, tr, warnings):
    """Package 58 (P8, GP30): the texts of the warnings of a command result. A warning is an id ("base_over") or a
    tuple (id, values...) of the class view (choice groups, levels, needs, the choice window, professionalism):
    ids of abilities and groups are shown by their NAMES, never raw ids (GP69)."""
    out = []
    for w in warnings or ():
        if isinstance(w, str):
            out.append(tr("warning." + w))
            continue
        wid, vals = str(w[0]), list(w[1:])
        if wid in ("group_over", "group_left") and vals:
            vals[0] = _group_name(session, vals[0], tr)
        if wid in FEAT_WARNINGS and vals:
            vals[0] = _feat_name(session, vals[0])
        if wid in NAMED_SECOND and len(vals) > 1:
            vals[1] = _feat_name(session, vals[1])
        if wid == "choice_needed" and len(vals) > 1:
            vals[1] = tr("choice.kind." + str(vals[1]))
        out.append(tr("warning." + wid, values=tuple(vals)))
    return out


NOTE_SOURCES = {"pack": ("packs", None), "feat": (None, "feats"), "item": (None, "items"), "status": (None, "statuses"),
                "quirk": (None, "quirks"), "injury": (None, "injuries")}


def note_source(session, src):
    """Package 58 (GP26): the name of the carrier of a reminder note ("pack:volsh_prof_1" -> the pack name, a feat /
    item / status / quirk / injury of the sheet -> its name); "" when unknown."""
    kind, _, oid = str(src or "").partition(":")
    if kind not in NOTE_SOURCES:
        return ""
    catalog, coll = NOTE_SOURCES[kind]
    if catalog is not None:
        e = catalog_entry(session, catalog, oid) or {}
        return str(e.get("name") or oid)
    ch = session.character
    for rec in getattr(ch, coll, ()) if ch is not None else ():
        rid = next((getattr(rec, k) for k in ("fid", "iid", "sid", "kid", "jid") if hasattr(rec, k)), "")
        if rid == oid:
            return str(getattr(rec, "title", "") or getattr(rec, "name", "") or oid)
    return oid


def training_texts(session, tr):
    """{training id: hover text} (package 55): the entry text and, for a purchase, the price formula of the rules."""
    out = {}
    for e, _layer in cs.merged(session.catalog("trainings")):
        lines = [str(e.get("text") or "")]
        if e.get("price_text"):
            lines.append(tr("tabs_page.training.price_rule", text=e["price_text"]))
        out[e["id"]] = "\n".join(x for x in lines if x)
    return out


def take_params(session, kind, eid):
    """The parameters of catalog_buy / catalog_add for one entry (package 39): {"kind", "entry", "grants"} (grants =
    the catalog feats a race ability grants for free), or None when the entry is gone. Package 40: a pack gives the
    parameters of pack_buy / pack_add ({"pack", "entries", "grants"}, wp/catalog/packs.py)."""
    entry = catalog_entry(session, kind, eid)
    if entry is None:
        return None
    if kind == PACKS:
        from wp.catalog import packs
        return packs.params(entry, lambda k, i: catalog_entry(session, k, i))
    wanted = entry.get("grants_feats", ()) if kind in ("race_abilities", "class_abilities") else ()
    grants = [catalog_entry(session, "feats", f) for f in wanted]
    if kind == "class_abilities":          # package 89B: the ability of the branch comes with its first talent
        grants += [catalog_entry(session, kind, b) for b in entry.get("brings", ())]
    out = {"kind": kind, "entry": entry, "grants": [g for g in grants if g]}
    if entry.get("organisation"):          # package 84: the thing brings the card of its brand
        card = catalog_entry(session, "organizations", entry["organisation"])
        if card:
            out["organisation"] = card
    if kind == "weapons":                  # package 42 P4: the qualification levels of the weapons catalog (meta)
        from wp.catalog import weapons_catalog as wcat
        out["levels"] = wcat.qualification_levels(session.catalog("weapons"))
    if kind == "weapon_groups":            # package 78: the parents come to the sheet with the group
        from wp.app import mastery_data
        out["parents"] = mastery_data.item_group_entries(session, entry.get("parents", ()))
    from wp.catalog import convert
    if kind in convert.ITEM_KINDS:         # package 78: a taken item brings the statuses it names
        from wp.app import sharing
        named = sharing.take_statuses(session, entry)
        if named:
            out["statuses"] = named
    return out


SUB_PROBE = "?"                        # the sub-skill name of the dry run of a family (catalog_offer only)


def needs_sub(session, kind, eid):
    """Package 44 P4 (owner decision 5): Add / Buy of a skill family entry (param) asks the sub-skill name."""
    if kind != "skills":
        return False
    e = catalog_entry(session, kind, eid)
    return bool(e and e.get("param"))


def rules_change(session, command, params):
    """Package 47: True when the command switches an already chosen rule set in the editor mode (the window asks
    first: "the rules will change"); outside the editor mode the Session refuses it (editor_mode_needed)."""
    from wp.commands import mechanics_cmds
    return bool(session.editor_mode and mechanics_cmds.needs_editor(session.character, command, params or {}))


def take_command(kind, key):
    """The command of Buy / Add (key buy / add) for an entry of a kind (package 40: packs have their own)."""
    return ("pack_" if kind == PACKS else "catalog_") + key


def catalog_offer(session, kind, eid, **more):
    """Can the open character Buy / Add the entry? {"buy": None or the refusal, "add": ...} by a dry run of the two
    commands (pure functions: nothing is stored); more = what the click adds (the circle of a spell). A refusal has .reason and .params (i18n.text_for gives its text)."""
    from wp.catalog import schema
    from wp.commands import CommandError, dispatch, mechanics_cmds
    ch = session.character
    out = {}
    for key in ("buy", "add"):
        p = take_params(session, kind, eid) if ch is not None and kind in schema.TAKE else None
        if p is None:
            out[key] = CommandError("not taken", "kind_not_taken", values=(kind,))
            continue
        if needs_sub(session, kind, eid):  # package 44 P4: the name is asked on the click; the dry run uses a probe
            p = dict(p, sub=SUB_PROBE)
        p = dict(p, **more)
        if not session.editor_mode and mechanics_cmds.needs_editor(ch, take_command(kind, key), p):
            out[key] = CommandError("editor mode needed", "editor_mode_needed", values=(take_command(kind, key),))
            continue                       # package 50 (GP16): the Session refuses it outside the editor mode
        try:
            dispatch(ch, take_command(kind, key), **p)
            out[key] = None
        except CommandError as e:
            out[key] = e
    return out


def race_labels(session):
    """{race id: name} of the race groups (package 40): the race packs of the catalog."""
    return {e["id"]: str(e.get("name") or e["id"]) for e, _layer in cs.merged(session.catalog(PACKS))
            if e.get("pack_kind") == "race"}


def notes(session):
    """The "!" notes of the active classic profile (package 38): ({"id", "target", "text"}, ...)."""
    from wp.settings import notes as nt
    return nt.notes(session.profile("classic"))


def note_targets(session):
    """Every place a note may sit (the profile blocks, then tab:<id> of every tab)."""
    from wp.settings import note_cmds
    from wp.settings import notes as nt
    return nt.targets(session.profile("classic"), note_cmds.tabs())


NOTE_TAB = "tab:"


def effect_catalog_kinds():
    """The catalog kinds whose entries the effect editor edits (package 38 P5)."""
    from wp.app import effect_editor as ee
    return tuple(ee.CATALOG_KINDS)


def setting_range(key):
    k = sch.KEYS[key]
    return int(k["min"]), int(k["max"])


def profile_field_range(mode, field):
    f = sch.FIELDS[mode][field]
    return int(f["min"]), int(f["max"])


def shipped_panels(mode, field="panels"):
    """The blocks of the layout profile that comes with the program (package 70: the board compares the player's own with it)."""
    return [dict(i) for i in st._shipped_profiles()[mode][0][field]]


def layout_warnings(session, mode="classic"):
    return ss.layout_warnings(session.app, mode, None, None)


def background_path(session):
    image = session.setting("background_image")
    if not image:
        return ""
    path, warn = images.resolve(session.app, image, session.user_dir)
    return path if warn is None else ""


def pack_info(session, pid):
    """(entries found, the sum of the prices of the entries that have one) of a pack (package 40; the price of a
    training is its catalog price: the Buy dry run shows the real one)."""
    p = take_params(session, PACKS, pid)
    if p is None:
        return 0, 0
    from wp.commands import catalog_take_cmds as tk
    total = 0
    for x in p["entries"]:
        v = tk.price(x["kind"], x["entry"])
        total += v if isinstance(v, int) else 0
    return len(p["entries"]), total


def cast_offer(session, spid="", circle=0, metamagic="", metamagic_up=None, ticks=None, stored=""):
    """Package 51 (G4): the live numbers of a cast for the window (hover, the cast result): a dry run of the core
    cast_spell on the open character (nothing is stored; the rules live only in the command) and the existing views:
    {spid, name, text, circle, spell_dc, cantrips (current, max) or None, failure_applies, failure_pct, failure_mode,
     mana_penalty, mana, balance, overload, slot, ot, pain, concentration_dc, refusal (a CommandError or None)}."""
    from wp.commands import CommandError, dispatch
    from wp.model import class_view
    from wp.commands import cast_more
    from wp.model import cast_time
    from wp.model import spell_view as sv
    from wp.rules_data import rules as rd
    ch = session.character
    sp = next((s for s in ch.spells if s.spid == spid), None) if spid else None
    c = sp.circle if sp is not None else int(circle)
    with rd.using(ch):
        v = sv.view(ch)
        out = {"spid": spid, "name": sp.name if sp else "", "text": sp.text if sp else "", "circle": c,
               "spell_dc": class_view.spell_dc(ch, c), "cantrips": class_view.cantrips(ch),
               "failure_applies": v.failure_applies, "failure_pct": v.failure_pct, "failure_mode": v.failure_mode,
               "mana_penalty": v.mana_penalty if c > 0 else 0, "refusal": None}
        try:
            params = {"spid": spid} if spid else {"circle": c}
            if metamagic:                  # package 54: the cast with a metamagic feat (the raised circle and cost)
                params.update(metamagic=metamagic, metamagic_up=metamagic_up)
            from wp.app import throw_rows as tw
            ticks = tw.ticks_of(session) if ticks is None else ticks
            params.update({"stored": stored} if stored else {"ticks": ticks} if ticks else {})     # package 91: they change the price
            r = dispatch(ch, "cast_spell", **params)
        except CommandError as e:
            out["refusal"] = e
            return out
    cost, res = r.info["cost"], r.info["result"]
    out["circle"] = r.info.get("circle", c)
    out.update(price=cast_time.Price(cast_time.OWN, cast_more.let_out_actions(ch)) if stored else cast_time.spell(sp),
               mana=cost.mana, balance=cost.balance, overload=cost.overload if ch.in_combat else None, slot=cost.slot_circle,
               ot=res.ot_gained, pain=res.pain_gained, concentration_dc=res.concentration_dc,
               mana_penalty=r.info.get("penalty", 0), other=r.info.get("other"))
    return out


REMEMBERED = ("last_character", "dialog_sizes", "window_places", "window_classic", "window_lite")


def seen_settings(session):
    """What of the app settings can be seen on the screen (package 90): without the remembered places, sizes and the last hero (the
    window reads the whole hero again by itself when another one opens)."""
    app = session.app
    return replace(app, owner="", values={k: v for k, v in app.values.items() if k not in REMEMBERED}), session.themes
