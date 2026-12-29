"""The data of the status window (package 56, owner 2026-12-08; RULES/buffs.md "Status window"). Qt-free (D25): the
window shows these rows and runs the commands they name; no game number is computed here (the rounds of a spell status
come from the dry formula of the command module, status_cmds.rounds).

The source switcher (SOURCES): "active now", every status of the character, then the statuses by their source (the source
kinds of wp/model/status_kinds.py: class, race, item, feat, stance, spells, ability ...; own, basic), the player's own saved sources (group:<name>, e.g. "Soyuzniki"), the STATUS
CATALOG and the statuses of the SPELL CATALOG (statuses a spell gives, without damage). One status of the sheet is one
row whichever source shows it (one state, two places: the Class tab switches the same record).

A row (Row): key, name, kind (buff / debuff / timer / ""), place (where it lives: sheet / catalog / spell / spell
catalog), sid (the sheet status or None), active, remaining, duration, escape DC, the text, the effect lines, the
aftermath (name, asked), the catalog entry to apply (catalog rows), the spell and row index (spell rows).
"""
from typing import Any, NamedTuple, Optional, Tuple

from wp.catalog import store as cs
from wp.core import effects as ef
from wp.model import feat_marks as fm
from wp.model import spell_blocks
from wp.model import status_kinds as sk

ACTIVE, ALL = "active", "all"
CLASS, RACE, SPELLS, QUIRK, ITEM, OTHER = sk.CLASS, sk.RACE, sk.SPELL, sk.QUIRK, sk.ITEM, sk.OTHER
CATALOG, SPELL_CATALOG = "catalog", "spell_catalog"
GROUP = "group:"
CATEGORIES = sk.SOURCE_KINDS              # package 72: the source kinds of the status list, one list for both places
SOURCES = (ACTIVE, ALL) + CATEGORIES + sk.TABS + (CATALOG, SPELL_CATALOG)
FIXED = (ACTIVE, ALL)
# the status words the window needs (wp/ui imports nothing of the core, D25)
TICKS, END_OF_COMBAT, TIMER, DEBUFF = ef.TICKS, ef.END_OF_COMBAT, ef.TIMER, ef.DEBUFF
PICKED_ENDS = ef.PICKED_ENDS
SHEET, ENTRY, SPELL_ROW, SPELL_ENTRY = "sheet", "entry", "spell", "spell_entry"   # Row.place
STATE = "state"                        # package 63 (Q426): the state below 0 HP (not a status record: a row to see)
OWN = "own"


class Row(NamedTuple):
    key: str
    name: str
    kind: str
    place: str
    category: str = ""
    sid: Optional[str] = None
    active: bool = False
    remaining: int = 0
    duration: str = ""
    escape_dc: str = ""
    text: str = ""
    effects: Tuple[str, ...] = ()
    aftermath: Optional[Tuple[str, bool]] = None
    entry: Any = None                  # the catalog entry (place ENTRY / SPELL_ENTRY): apply_status
    spid: str = ""                     # place SPELL_ROW: spell_status
    index: int = 0
    rounds: Optional[int] = None       # place SPELL_ROW: the rounds of its formula now (None = until ended)
    source: str = ""                   # the stored source ref of a sheet status / the catalog id of an entry
    group: str = ""
    full_ticks: int = 0
    aftermath_rule: str = ""           # package 57: the duration rule of the aftermath, its number, the rounds lasted,
    aftermath_n: int = 0               # the rounds the aftermath gets now (rule "lasted": factor x lasted)
    lasted: int = 0
    aftermath_rounds: Optional[int] = None
    duration_text: str = ""            # package 58: the original duration text of a spell status ("1 hour/level")
    nominal_rounds: int = 0            # package 58: >0 = until ended by the owner rule (more than 20 rounds)
    favorite: bool = False


def category(ch, st):
    """The source of a status of the sheet as the window groups it (package 72: wp/model/status_kinds.py)."""
    return sk.kind_of(ch, st)


def effect_lines(effects):
    """"target +N (type)" per effect; a situational one says when; a formula stays a formula."""
    out = []
    for e in effects:
        v = e.value if isinstance(e.value, str) else "%+d" % int(e.value)
        bt = "" if e.btype in ("", "flat") else " (%s)" % e.btype
        sit = " [%s]" % e.situational if e.situational else ""
        out.append("%s %s%s%s" % (e.target, v, bt, sit))
    return tuple(out)


def one_shot_lines(records):
    return tuple(" ".join([o.resource] + [str(o.dice)] * bool(o.dice) + ["%+d" % o.amount] * bool(o.amount or not o.dice))
                 for o in records)


def _sheet_row(ch, st):
    from wp.model import aftermath
    return Row(key="sheet:" + st.sid, name=ef.shown_name(st), kind=st.kind, place=SHEET, category=category(ch, st), sid=st.sid,
               active=st.active, remaining=st.remaining, duration=st.duration, escape_dc=st.escape_dc, text=st.note,
               effects=effect_lines(ef.effects_of(st)) + one_shot_lines(st.one_shot),
               aftermath=aftermath.text_of(ch, st), source=st.source, group=st.own_source, full_ticks=st.full_ticks,
               duration_text=st.duration_text, nominal_rounds=st.nominal_rounds,
               favorite=st.favorite, **_rule(st))


def _rule(st):
    """Package 57: the aftermath duration fields of a row (the factor 0 = the rule constant)."""
    from wp.model import aftermath
    from wp.rules_data import rules as rd
    n = st.aftermath_n
    if st.aftermath_rule == ef.AFTER_LASTED and n <= 0:
        n = int(rd.const("tick.aftermath_lasted_factor"))
    return {"aftermath_rule": st.aftermath_rule if st.aftermath else "", "aftermath_n": n, "lasted": st.rounds_lasted,
            "aftermath_rounds": aftermath.rounds_of(st.aftermath_rule, st.aftermath_n, st.rounds_lasted)}


def groups(ch):
    """The own sources named by the statuses of the sheet (their names, in the order first used)."""
    return tuple(dict.fromkeys(s.own_source for s in ch.statuses if s.own_source))


OWN_FIELD = "own_source"
KIND = "statuses"
MISSING_NOTE = "status_window.own_source_missing"


def catalog_groups(session):
    """Package 57 (owner Q405): the own sources of the status CATALOG (user files, shared by all characters)."""
    return tuple(dict.fromkeys(str(e.get(OWN_FIELD)) for e, _l in cs.merged(session.catalog(KIND)) if e.get(OWN_FIELD)))


def all_groups(session):
    ch = session.character
    return tuple(dict.fromkeys(catalog_groups(session) + (groups(ch) if ch else ())))


def missing_sources(session, ch):
    """The own sources the statuses of the character name that the catalog does not have (opened with a warning)."""
    have = set(catalog_groups(session))
    return tuple(g for g in groups(ch) if g not in have)


def missing_notes(session, ch):
    """The one-shot reminders of a character just opened: one per own source missing from the catalog."""
    return tuple((MISSING_NOTE, (g,)) for g in missing_sources(session, ch))


def save_as_source(session, row, group):
    """"Sokhranit' kak istochnik...": the status of the row goes to the CATALOG as an entry of the own source `group`
    (a catalog command: the user file statuses.json, shared by all characters); a status of the sheet is linked to it
    (set_status_group: the same record shows under the source). Returns the result of the catalog command."""
    from wp.catalog import convert
    group = str(group or "").strip()
    ch = session.character
    if row.place == SHEET:
        st = next(s for s in ch.statuses if s.sid == row.sid)
        fields = convert.entry_from_status(st, group)
    else:
        fields = {k: v for k, v in dict(row.entry or {}).items() if k not in ("id", "sample", "module")}
        fields[OWN_FIELD] = group
    res = session.catalog_command(KIND, "catalog_add_entry", fields=fields)
    if res.ok and row.place == SHEET:
        session.dispatch("set_status_group", sid=row.sid, group=group)
    return res


def _entry_row(ch, e, key, place, entry, extra=None):
    from wp.catalog import convert
    st = convert.status_from_entry(dict(e, id=str(e.get("id") or e.get("name", ""))))
    refs = ("catalog:" + str(e.get("id", "")), "spell:catalog:" + str(e.get("id", "")))
    on = next((s for s in ch.statuses if s.source in refs), None)
    return Row(key=key, name=st.name, kind=st.kind, place=place, category=CATALOG, sid=on.sid if on else None,
               active=bool(on and on.active), remaining=on.remaining if on else 0, duration=st.duration,
               escape_dc=st.escape_dc, text=st.note, effects=effect_lines(st.effects) + one_shot_lines(st.one_shot),
               entry=entry,
               source=str(e.get("id", "")), full_ticks=st.full_ticks, aftermath=_entry_after(e),
               group=str(e.get("own_source") or ""), duration_text=st.duration_text,
               **dict(_rule(st), **(extra or {})))


def _entry_after(e):
    """(aftermath name, asked) of a catalog entry, or None."""
    aid = str(e.get("aftermath") or "")
    if not aid:
        return None
    from wp.model import aftermath
    have = aftermath.catalog_entry(aid)
    return (have["name"] if have else aid), bool(e.get("aftermath_ask"))


def _spell_rows(ch):
    from wp.commands import status_cmds as sc
    out = []
    for sp in ch.spells:
        for i, row in enumerate(spell_blocks.of(sp)):
            try:
                n = sc.rounds(ch, row)
            except Exception:              # a broken formula: shown as "until ended" (the command refuses it)
                n = None
            e = sc.row_entry(sp, row, i)
            r = _entry_row(ch, e, "spell:%s:%d" % (sp.spid, i), SPELL_ROW, e,
                           {"spid": sp.spid, "index": i, "rounds": n})
            on = next((s for s in ch.statuses if s.source == "spell:" + sp.spid and s.name == r.name), None)
            long_n = n if n is not None and n > sc.until_ended_over() else 0     # package 58: the owner rule
            out.append(r._replace(category=SPELLS, sid=on.sid if on else None, active=bool(on and on.active),
                                  remaining=on.remaining if on else 0, kind=row.kind,
                                  nominal_rounds=on.nominal_rounds if on else long_n))
    return out


def _spell_catalog_rows(session, ch):
    from wp.commands import status_cmds as sc
    out = []
    for e, _layer in cs.merged(session.catalog("spells")):
        if not e.get("status_block"):
            continue
        for i, row in enumerate(spell_blocks.from_entry(e)):
            ent = dict(sc.row_entry(_Spell(e["id"], e["name"], str(e.get("duration") or "")), row, i), id="spellcat_%s_%d" % (e["id"], i))
            r = _entry_row(ch, ent, "spellcat:%s:%d" % (e["id"], i), SPELL_ENTRY, ent)
            out.append(r._replace(category=SPELL_CATALOG, kind=row.kind,
                                  text=r.text + ("\n" if r.text else "") + "(%s: %s)" % (e["name"], row.rounds)))
    return out


class _Spell(NamedTuple):
    spid: str
    name: str
    duration: str = ""


def rows(session, source):
    """The rows of one source of the switcher (read with the character's rule constants, GOTCHAS)."""
    ch = session.character
    if ch is None:
        return ()
    from wp.rules_data import rules as rd
    with rd.using(ch):
        return _rows(session, ch, source)


def state_row(ch):
    """Package 63 (owner Q426: "v statusakh net?"): the state below 0 HP chosen by the player (dying / resting /
    stabilized) as a row of "active now" (source "Sostoyanie"; name = the state id, the window names it); None when
    no state is set. remaining = the HP lost per tick in it (RULES/resources.md, with the traits)."""
    if not ch.negative_state:
        return None
    from wp.core import statuses as nst
    return Row(key=STATE + ":" + ch.negative_state, name=ch.negative_state, kind=DEBUFF, place=STATE, category=STATE,
               active=True, remaining=int(nst.hp_loss_per_tick(ch.negative_state, fm.traits(ch))))


def _rows(session, ch, source):
    sheet = [_sheet_row(ch, s) for s in ch.statuses]
    state = state_row(ch)
    if source in (ACTIVE, ALL) and state is not None:
        sheet = [state] + sheet
    if source == ACTIVE:
        return tuple(r for r in sheet if r.active)
    if source == ALL:
        return tuple(sheet)
    if source.startswith(GROUP):
        g = source[len(GROUP):]
        mine = [r for r in sheet if r.group == g]          # the sheet record is shown, not its catalog copy
        sids = {r.sid for r in mine}                  # the plain names: a row may show "... x3" (package 81)
        names, refs = {s.name for s in ch.statuses if s.sid in sids}, {r.source for r in mine}
        entries = [e for e, _l in cs.merged(session.catalog(KIND)) if e.get(OWN_FIELD) == g
                   and e.get("name") not in names and "catalog:" + str(e["id"]) not in refs]
        return tuple([_entry_row(ch, e, "catalog:" + e["id"], ENTRY, e) for e in entries] + mine)
    if source == CATALOG:
        return tuple(_entry_row(ch, e, "catalog:" + e["id"], ENTRY, e) for e, _l in cs.merged(session.catalog("statuses")))
    if source == SPELL_CATALOG:
        return tuple(_spell_catalog_rows(session, ch))
    out = [r for r in sheet if r.category == source]
    if source in sk.TABS:              # package 72: the tabs "Basic" and "Own" offer the catalog ones too
        refs = {r.source for r in out}
        out += [_entry_row(ch, e, "catalog:" + e["id"], ENTRY, e) for e, layer in cs.merged(session.catalog(KIND))
                if sk.entry_kind(e, layer != cs.USER) == source and "catalog:" + str(e["id"]) not in refs]
    if source == SPELLS:
        shown = {r.sid for r in out}
        out = [r for r in _spell_rows(ch) if r.sid is None or r.sid not in shown] + out
    return tuple(out)


def sources(session):
    """The switcher: active / all, the source kinds that have statuses now (the spells also by the known spells), the
    tabs "Own" and "Basic", the player's own sources (group:<name>), the two catalogs."""
    ch = session.character
    kinds = [category(ch, s) for s in ch.statuses] if ch else []
    if ch and any(spell_blocks.of(sp) for sp in ch.spells):
        kinds.append(SPELLS)
    return (FIXED + sk.present(kinds) + sk.TABS + tuple(GROUP + g for g in (all_groups(session) if ch else ()))
            + (CATALOG, SPELL_CATALOG))


def actions(row):
    """Which buttons a row allows: on, end, rounds, apply, timer, self, star, save, edit, delete."""
    if row is None:
        return ()
    out = []
    if row.place == STATE:             # package 63: set on the combat tab (set_negative_state); nothing to press here
        return ()
    if row.place == SHEET:
        out.append("end" if row.active else "on")
        if row.duration == ef.TICKS and row.active:     # package 58: was row.rounds (the button never showed)
            out.append("rounds")
        out += ["star", "save", "edit", "delete"]
    elif row.place == SPELL_ROW:
        out += (["self"] if row.kind != ef.DEBUFF else []) + ["timer"]
        if row.sid is not None:
            out += ["end" if row.active else "on"]
    else:
        out += ["apply", "timer", "save"]
    return tuple(out)


def state_tip(ch, state):
    """The text key about a state below 0 HP; with the trait "tough nut" dying takes no HP (queue task 65)."""
    return "defense_row.tip_state." + state + ("_tough" if state == "dying" and fm.traits(ch).diehard else "")
