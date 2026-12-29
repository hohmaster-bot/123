"""Package 53: what the Spells tab needs (D25: wp/ui reads only wp/app). Qt-free; no spell rule is computed here: the
prices come from the commands' own price functions, the cast numbers from a dry run of cast_spell (ui_data.cast_offer).

- known_rows(session): the character's spells (spid, name, circle, school, record);
- catalog_rows(session): the spell catalog entries (eid, name, circle, school, entry, taken);
- filtered(rows, circle, school, text): the rows that pass the filters (circle None / school "" = any);
- schools(rows): the school names for the filter (the main word, "evocation (fire)" -> "evocation");
- card(spell or entry): ((field, text), ...) of the spell card shown on hover (empty fields left out);
- circle_offer(session, circle): the cast numbers of a circle (cached per call by the caller);
- new_price(session, circle): the training price of a new spell (learn_spell / catalog Buy);
- upgrade_preview(session, spid, name, metamagic): {price, used, need, max, after, taken} before a spell upgrade.
Package 54:
- metamagic_options(session, spid): ((feat id, rise, feat name, Metamagic), ...) the character can cast the spell with
  (the "Metamagiya" button exists only when the character has a metamagic feat);
- metamagic_offer(session, spid, fid, up): the dry run of the cast with it (new circle, mana, balance ...) + the
  effect text and the changed damage;
- damage(session, rec, metamagic=None): the damage parts at the caster level (dice, die, flat, type, percent, max).
"""
from wp.app import ui_data
from wp.model import stance_view as stv

CARD = ("school", "levels", "casting_time", "components", "range", "target", "area", "duration", "save", "sr", "book")
DEBUFF = "debuff"                     # the kind of a status row (SpellStatus.kind)
KNOWN, ALL = "known", "all"
NAME = 1                               # the row fields: (id, name, circle, school, record ...)
CIRCLE = 2
SCHOOL = 3
MODES = (KNOWN, ALL)


def _circles():
    from wp.core import magic as mg
    return tuple(mg.CIRCLES)


CIRCLES = _circles()                   # the circles a spell may be taken at (0-9)


def known_rows(session):
    ch = session.character
    return [(s.spid, s.name, int(s.circle), s.school, s) for s in sorted(ch.spells, key=lambda s: (s.circle, s.name))]


def catalog_rows(session):
    from wp.catalog import store as cs
    ch = session.character
    taken = {s.source[len("catalog:"):] for s in ch.spells if s.source.startswith("catalog:")}
    out = []
    from wp.app import module_view as mv                  # package 86 F4
    mid = mv.mid_of(session)
    for e, _layer in cs.merged(session.catalog("spells")):
        if e["id"] not in taken and not mv.shows(e, mid, kind="spells"):
            continue
        try:
            circle = int(e.get("circle", 0))
        except (TypeError, ValueError):
            continue
        out.append((e["id"], e.get("name", e["id"]), circle, str(e.get("school", "") or ""), e, e["id"] in taken))
    return sorted(out, key=lambda r: (r[CIRCLE], r[NAME].lower()))


def school_word(school):
    return (school or "").split("(")[0].strip().lower()


def schools(rows):
    return sorted({school_word(r[SCHOOL]) for r in rows if school_word(r[SCHOOL])})


def filtered(rows, circle=None, school="", text=""):
    t = (text or "").strip().lower()
    return [r for r in rows if (circle is None or r[CIRCLE] == int(circle))
            and (not school or school_word(r[SCHOOL]) == school) and (not t or t in r[NAME].lower())]


def card(rec):
    """((field, text), ...): the spell card fields of a Spell record or a catalog entry dict that are not empty."""
    get = rec.get if isinstance(rec, dict) else (lambda k, d="": getattr(rec, k, d))
    return tuple((k, str(get(k, "") or "")) for k in CARD if str(get(k, "") or "").strip())


def description(rec):
    return str(rec.get("description", "") if isinstance(rec, dict) else rec.text)


def circle_offer(session, circle):
    return ui_data.cast_offer(session, circle=int(circle))


def new_price(session, circle):
    from wp.commands.spell_cmds import new_spell_price
    from wp.rules_data import rules as rd
    ch = session.character
    with rd.using(ch):
        return new_spell_price(ch, int(circle))


def plain_cost(session, sp):
    """The mana of a spell that cannot be cast now (its offer has no numbers): its own cost, else the table of the circles."""
    from wp.core import magic as mg
    return int(sp.mana_cost) if sp.mana_cost is not None else mg.circle_mana(sp.circle)


def upgrade_preview(session, spid, name="", metamagic=0):
    """The numbers of one spell upgrade before buying (the command keeps every rule): price, slots used / needed /
    max / after, the taken upgrades ((name, slots), ...); None when the spell is gone."""
    from wp.commands import spell_cmds as sc
    from wp.core import training as tr
    sp = next((s for s in session.character.spells if s.spid == spid), None)
    if sp is None:
        return None
    used = sc.slots_used(sp)
    need = sc.upgrade_slots(sp, name, max(0, int(metamagic or 0)))
    return {"price": tr.mastery_cost(sp.circle), "used": used, "need": need, "max": int(tr.MASTERY_SLOTS),
            "after": used + need, "taken": tuple((u.name, int(u.slots)) for u in sp.upgrades)}


def metamagic_feats(session):
    ch = session.character
    return tuple(f for f in ch.feats if getattr(f, "metamagic", None) is not None and stv.reached(ch, f))


def metamagic_options(session, spid):
    from wp.core import magic as mg
    sp = next((x for x in session.character.spells if x.spid == spid), None)
    if sp is None:
        return ()
    out = []
    for f in metamagic_feats(session):
        m = f.metamagic
        for up in range(int(m.circle_up), max(int(m.circle_up), int(m.circle_up_max)) + 1):
            if int(sp.circle) + up <= mg.CIRCLES[-1]:
                out.append((f.fid, up, m.name or f.title or f.fid, m))
    return tuple(out)


def damage(session, rec, metamagic=None):
    """((dice, die, flat, damage type, percent, maxed, max value), ...) at the caster level (the character level,
    Q170): a Spell record or a catalog entry; metamagic: the damage_percent / damage_max of a Metamagic."""
    from wp.commands.spell_cmds import damage_component
    from wp.model import classes as klass
    from wp.model import spell_damage as sdm
    ch = session.character
    raw = rec.get("damage", ()) if isinstance(rec, dict) else rec.damage
    pct = int(getattr(metamagic, "damage_percent", 100) or 100)
    maxed = bool(getattr(metamagic, "damage_max", False))
    out = []
    for d in raw or ():
        try:
            c = sdm.component(damage_component(d), klass.caster_level(ch), sdm.scores(ch))
        except Exception:                  # noqa: BLE001 - a broken catalog damage is not shown (views never raise)
            continue
        top = c["dice_count"] * int(c["die_size"]) + c["flat"]
        out.append((c["dice_count"], int(c["die_size"]), c["flat"], c["damage_type"], pct, maxed, top))
    return tuple(out)


def metamagic_offer(session, spid, fid, up):
    o = ui_data.cast_offer(session, spid=spid, metamagic=fid, metamagic_up=up)
    f = next((x for x in metamagic_feats(session) if x.fid == fid), None)
    sp = next((x for x in session.character.spells if x.spid == spid), None)
    m = f.metamagic if f is not None else None
    o["metamagic"] = {"fid": fid, "up": int(up), "name": (m.name or f.title) if m else fid,
                      "effect": m.effect if m else ""}
    o["damage"] = damage(session, sp, m) if sp is not None else ()
    return o


def until_ended_over(session):
    """Package 58 (owner 2026-12-09): a spell status of MORE rounds than this is put on until ended."""
    from wp.commands import status_cmds as sc
    from wp.rules_data import rules as rd
    with rd.using(session.character):
        return sc.until_ended_over()


def status_entries(session, rec):
    """The ready status entries of a spell (its effects included): a known Spell or a catalog entry."""
    from wp.commands import status_cmds as sc
    from wp.model import spell_blocks
    if isinstance(rec, dict):
        from wp.app import spell_self
        return tuple(e for e, _src in spell_self.statuses(rec)) if rec.get("status_block") else ()
    return tuple(sc.row_entry(rec, row, i) for i, row in enumerate(spell_blocks.of(rec)))


def status_rows(session, rec):
    """Package 56: the status block of a spell (a known Spell or a catalog entry): ((index, name, kind, rounds,
    duration formula, escape DC, text), ...); rounds = the formula on the current sheet for a known spell (None =
    until ended, or a catalog entry)."""
    from wp.commands import status_cmds as sc
    from wp.model import spell_blocks
    if rec is None:
        return ()
    block = spell_blocks.from_entry(rec) if isinstance(rec, dict) else spell_blocks.of(rec)
    out = []
    for i, row in enumerate(block):
        n = None
        if not isinstance(rec, dict):
            from wp.rules_data import rules as rd
            try:
                with rd.using(session.character):
                    n = sc.rounds(session.character, row)
            except Exception:              # a broken formula: no number (the command refuses it with a reason)
                n = None
        out.append((i, row.name, row.kind, n, row.rounds, row.escape_dc, row.text))
    return tuple(out)


def cast_actions(session, spid):
    """Package 83 B2: what a cast of this spell spends as it is (its number, else its casting time)."""
    return cast_price(session, spid).actions


def casting(session):
    """(the name, the actions left) of a cast of one round that is not finished yet; None = none (package 99)."""
    now = session.character.casting if session is not None and session.character is not None else None
    return (now["name"], int(now["left"])) if now else None


def casting_words(tr, found, lang):
    from wp.i18n import i18n
    return tr("casting.line." + i18n.plural_form(found[1], lang), name=found[0], n=found[1])


def cast_price(session, spid):
    """The price in a fight (model/cast_time.Price): actions, or a reaction, or nothing (minutes and hours)."""
    from wp.model import cast_time
    from wp.rules_data import rules as rd
    sp = next((x for x in session.character.spells if x.spid == spid), None)
    with rd.using(session.character):
        return cast_time.spell(sp)

