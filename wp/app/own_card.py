"""The card at the right of the forms of own things (package 99, ergo/ux3_builder.html): what comes out, at once. Computed on a COPY of the
hero with the commands of the program and read by the views of the screen: never a second calculation of numbers. Qt-free.

card(session, tr, kind, entry, base) -> Card(sub, title, lines, changes, checks): lines = how it will stand on the screen, changes =
((name, before, after), ...), checks = ((good, words), ...). base = the entry it is compared with: the pattern of a new one, the
stored one of an old one (None = the hero without it).
check(kind, entry, ch, made) -> ((good, key, params), ...): the first set of ux3_prompt.txt that these forms need."""
from collections import namedtuple
from dataclasses import replace

from wp.app import attack_rows as ar
from wp.app import effect_editor as ee
from wp.app import effect_text as et
from wp.app import own_things as ot
from wp.app import quick_more as qm
from wp.app import roll_text as rt
from wp.app import sharing
from wp.catalog import technique_rows
from wp.commands import CommandError, dispatch
from wp.commands import catalog_take_cmds as take
from wp.commands import entry_follow as ef
from wp.core import bonuses as bo
from wp.core import effects as cef
from wp.core import formula as cf
from wp.model import defense_view as dfv
from wp.model import derived_view as dv
from wp.model import maneuver_view as mv
from wp.model import screen_view as sv
from wp.model import thing_sources as ts
from wp.rules_data import rules as rd

Card = namedtuple("Card", "sub title lines changes checks")
EMPTY = Card("", "", (), (), ())
SID = "own_preview"                    # the id of the thing on the copy of the hero
WEAPONS, SPELLS, STATUSES, FEATS = "weapons", "spells", "statuses", "feats"
ATTACKS = 3                            # so many attacks of the hands are compared (UI)
BROKEN = (KeyError, ValueError, TypeError, AttributeError, IndexError)


# ------------------------------------------------------------------ the copy of the hero
def _entry(kind, entry):
    e = dict(entry, id=SID)
    if not str(e.get("name") or "").strip():
        e["name"] = "?"
    return e


def _with(session, kind, entry):
    """(the hero with the thing in use, its record): worn, in the hands, switched on; a price is not paid."""
    from wp.app import ui_data
    e = _entry(kind, entry)
    more = {}
    if kind == WEAPONS:
        from wp.catalog import weapons_catalog as wcat
        more["levels"] = wcat.qualification_levels(session.catalog(WEAPONS))
    if kind in sharing.ITEM_KINDS:
        more["statuses"] = sharing.take_statuses(session, e)
    ch = take.taken(session.character, kind, e, **more)
    coll = ef.COLLECTION[kind]
    rec = next(r for r in getattr(ch, coll) if r.source == take.CATALOG + SID)
    if coll == ef.ITEMS:
        rec = replace(rec, qualified=True)
        if kind == WEAPONS or rec.shield:
            on = replace(rec, in_hands=True, carried=True)
            items = tuple(on if i.iid == rec.iid else replace(i, in_hands=False) for i in ch.items)
        else:
            on = replace(rec, equipped=not rec.consumable, carried=True)
            items = tuple(on if i.iid == rec.iid else replace(i, equipped=False) if on.equipped and i.equipped and i.slot == rec.slot and rec.slot
                          else i for i in ch.items)
        return replace(ch, items=items), on
    if coll == ef.STATUSES:
        return _started(ch, rec.sid), rec
    if coll == ef.SPELLS:
        ch = replace(ch, in_combat=False)
        for i, row in enumerate(rec.status_block):
            if row.kind != "debuff":
                try:
                    ch = dispatch(ch, "spell_status", spid=rec.spid, index=i).state
                except CommandError:
                    pass                       # it is said by the checks
        return ch, rec
    for name in rec.brought:
        what, _sep, sid = name.partition(":")
        if what == STATUSES:
            ch = _started(ch, sid)
    if rec.is_stance:
        ch = replace(ch, active_stance=rec.fid)
    return ch, rec


def _started(ch, sid):
    try:
        return dispatch(ch, "activate_status", sid=sid).state
    except CommandError:
        return replace(ch, statuses=tuple(replace(s, active=True) if s.sid == sid else s for s in ch.statuses))


def _activated(ch, iid, on):
    return replace(ch, items=tuple(replace(i, activated=on, active_until="short" if on else "") if i.iid == iid else i for i in ch.items))


# ------------------------------------------------------------------ the numbers of the screen
def numbers(ch):
    """{key: value} of what the main screen shows."""
    out = {"param." + n: sv.stat_value(ch, n) for n in ("attack_melee", "attack_ranged", "fort", "ref", "will", "initiative", "cmb", "cmd")}
    out.update({"own.num.ac": dv.ac(ch), "own.num.speed": sv.counter_value(ch, "speed"), "own.num.hp": dv.hp_pool(ch).max,
                "own.num.mana": dv.mana_pool(ch).max, "own.num.balance": dv.balance_pool(ch).max, "own.num.spirit": dv.spirit_pool(ch).max,
                "own.num.temp_hp": ch.temp_hp, "own.num.dr": dfv.dr(ch), "own.num.sr": dfv.spell_resistance(ch)})
    out.update({"stat." + a: dv.ability_current(ch, a) for a in ch.abilities})
    return {k: _plain(v) for k, v in out.items()}


def _plain(v):
    return int(getattr(v, "total", getattr(v, "value", v)) or 0)


def strikes(tr, ch):
    """{(what, the attack): words}: to hit and damage of the attacks of the hands now."""
    out = {}
    for r in [x for x in ar.attack_rows(ch) if x["kind"] == "attack"][:ATTACKS]:
        name = qm.attack_name(tr, r)
        out[tr("own.num.hit", name=name)], out[tr("own.num.damage", name=name)] = "%+d" % r["to_hit"], qm.damage_short(r)
    return out


def _differ(tr, a, b):
    signed = lambda k, n: "%+d" % n if k.startswith("param.") and not k.endswith("cmd") else str(n)      # noqa: E731
    return tuple((tr(k), signed(k, a[k]), signed(k, b[k])) for k in b if k in a and a[k] != b[k])


# ------------------------------------------------------------------ the parts of the card
def _weapon_row(ch, iid):
    with rd.using(ch):
        return next((r for r in ar.attack_rows(ch) if r["weapon"] == iid), None)


def _weapon_facts(tr, r):
    """(to hit, damage, crit, confirmation) of an attack as words."""
    return ("%+d" % r["to_hit"], " ".join(x for x in (qm.damage_short(r), "/".join(rt.type_word(tr, t) for t in r["types"] if t)) if x),
            rt.threat(r["crit_range"]), "1d20%+d" % (r["to_hit"] + rt.confirm_bonus(r)))


def _weapon(session, tr, entry, base):
    ch, it = _with(session, WEAPONS, entry)
    works = _needs_on(entry) and _priced(entry)
    ch = _activated(ch, it.iid, works)
    r = _weapon_row(ch, it.iid)
    if r is None:
        return (), (), (ch, it)
    hit, damage, crit, sure = _weapon_facts(tr, r)
    lines = [tr("own.card.activated")] * works + [tr("own.card.hit", n=hit, crit=crit, sure=sure), tr("own.card.damage", text=damage)]
    changes = ()
    if base:
        old, was = _with(session, WEAPONS, base)
        q = _weapon_row(_activated(old, was.iid, _needs_on(base)), was.iid)
        if q is not None:
            a, b = _weapon_facts(tr, q), (hit, damage, crit, sure)
            names = ("own.card.name_hit", "own.card.name_damage", "own.card.name_crit", "own.card.name_sure")
            changes = tuple((tr(n), x, y) for n, x, y in zip(names, a, b) if x != y)
    return tuple(lines), changes, (ch, it)


def _needs_on(entry):
    """The thing has something that works only while it is activated."""
    return bool(entry.get("effects_on") or entry.get("enchant"))


def _priced(entry):
    """Without a price of activation nothing of it ever works (model/items.item_active)."""
    return int(entry.get("activation_day") or 0) > 0 or int(entry.get("activation_decade") or 0) > 0


def _on_hero(session, tr, kind, entry, base):
    ch, rec = _with(session, kind, entry)
    if kind in sharing.ITEM_KINDS and _needs_on(entry):
        ch = _activated(ch, rec.iid, True)
    before = session.character
    if base:
        before, old = _with(session, kind, base)
        if kind in sharing.ITEM_KINDS and _needs_on(base):
            before = _activated(before, old.iid, True)
    with rd.using(ch):
        after, hits = numbers(ch), strikes(tr, ch)
    with rd.using(before):
        was, had = numbers(before), strikes(tr, before)
    lines = [ot.says(session, tr, kind, entry)]
    if kind == SPELLS:
        here = [s for s in ch.statuses if s not in session.character.statuses and s.active]
        lines += [et_status(session, tr, s) for s in here]
    return tuple(x for x in lines if x), tuple((k, had[k], v) for k, v in hits.items() if k in had and had[k] != v) + _differ(tr, was, after), (ch, rec)


def et_status(session, tr, s):
    """A status as the list of statuses says it: its effects and how long."""
    words = ", ".join(et.effect(tr, session.character, e) for e in s.effects)
    long = tr("own.card.rounds", n=s.remaining) if s.duration == cef.TICKS else tr("own.card.by_hand", n=s.nominal_rounds) if s.nominal_rounds else ""
    return ": ".join(x for x in (s.name, ", ".join(y for y in (words, long) if y)) if x)


def _ids(entry, kind):
    """The ids of its special attacks on the sheet: a thing says its own before them (model/thing_sources.py)."""
    head = SID + "." if kind in sharing.ITEM_KINDS else ""
    return {head + str(m.get("id")) for m in entry.get("maneuvers") or ()}


def _techniques(session, tr, kind, entry, ch):
    out = []
    for m in ch.maneuvers:
        if m.mid in _ids(entry, kind):
            with rd.using(ch):
                row = ar.maneuver_row(ch, mv.view_one(ch, m))
            out += [tr("own.card.technique", name=m.name, weapon=r["name"] or tr("attack.unarmed"), n="%+d" % r["to_hit"], damage=qm.damage_short(r))
                    for r in row["rows"][:ATTACKS]] or [tr("own.card.technique_none", name=m.name)]
    return tuple(out)


def card(session, tr, kind, entry, base=None):
    if session.character is None or kind not in ef.COLLECTION or kind == ef.TRAININGS:
        return EMPTY
    title = str(entry.get("name") or "").strip()
    sub = nk_dot(tr("own.group." + ot.group_of(kind, entry)), tr("own.mine"))
    made = None
    try:
        if kind == WEAPONS:
            lines, changes, made = _weapon(session, tr, entry, base)
        else:
            lines, changes, made = _on_hero(session, tr, kind, entry, base)
        if made is not None:
            made = (ts.sync(made[0]), made[1])
            lines += _techniques(session, tr, kind, entry, made[0])
    except (CommandError,) + BROKEN:
        lines, changes = (tr("own.card.broken"),), ()
    return Card(sub, title, lines, changes, tuple((ok, tr(key, **_said(tr, p))) for ok, key, p in check(session, kind, entry, made)))


def technique(session, tr, mid, params, name=""):
    """The card of the window of one special attack of the hero (wp/ui/special_dialog.py)."""
    from wp.app import special_preview as spv
    sub = tr("own.group.attack")
    try:
        ch, m = spv.made(session, tr, mid, params)
        entry = {"maneuvers": [technique_rows.row(m)]}
        with rd.using(ch):
            lines = _techniques(session, tr, FEATS, entry, ch)
            rows = _costs(ch, entry) + _hands(session, FEATS, entry, ch)
        rows += [(False, "own.check.formula", {"text": x}) for x in _unread(entry)]
    except (CommandError,) + BROKEN:
        return Card(sub, name, (tr("own.card.broken"),), (), ())
    return Card(sub, name, lines, (), tuple((ok, tr(key, **_said(tr, p))) for ok, key, p in rows))


def _unread(entry):
    """The formulas of the special attacks that cannot be read: the DC of the save."""
    out = []
    for m in entry["maneuvers"]:
        text = str((m.get("special") or {}).get("save_dc") or "")
        try:
            if text:
                cf.validate(text)
        except cf.FormulaError:
            out.append(text)
    return out


def nk_dot(*words):
    return " \u00b7 ".join(w for w in words if w)


def _said(tr, params):
    return {k: tr(v[1:]) if isinstance(v, str) and v.startswith("@") else v for k, v in params.items()}


# ------------------------------------------------------------------ the checks
def check(session, kind, entry, made=None):
    ch = session.character
    out = []
    for field, text in sharing.formulas(kind, entry):
        if str(text).strip() and text != cef.ALL:
            try:
                cf.validate(str(text))
            except cf.FormulaError:
                out.append((False, "own.check.formula", {"text": text}))
    if kind in sharing.ITEM_KINDS and _needs_on(entry):
        priced = _priced(entry)
        out.append((priced, "own.check.price" if priced else "own.check.no_price", {}))
    if kind == "items" and (entry.get("effects_off") or entry.get("effects_on")) and not any(entry.get(k) for k in ("slot", "base_buff", "consumable")):
        out.append((False, "own.check.no_slot", {}))
    out += _buttons(entry) + _pools(entry) + _costs(ch, entry)
    if made is not None:
        out += _doubled(session, entry, made)
        if kind == WEAPONS and _needs_on(entry) and _priced(entry):
            r = _weapon_row(_activated(made[0], made[1].iid, False), made[1].iid)
            if r is not None:
                out.append((None, "own.check.asleep", {"hit": "%+d" % r["to_hit"], "damage": qm.damage_short(r)}))
        if kind == SPELLS:
            out += [(None, "own.check.long", {"name": s.name}) for s in made[0].statuses if s.nominal_rounds and s not in ch.statuses]
        if entry.get("maneuvers"):
            out += _hands(session, kind, entry, made[0])
    return tuple(out)


def _buttons(entry):
    """A button that costs nothing, has no uses and does nothing."""
    out = []
    for a in entry.get("actives") or ():
        if isinstance(a, dict) and not any(a.get(k) for k in ("spend", "add_status", "drop_status", "throw", "mend", "rolls", "gives", "ask", "summons")):
            out.append((False, "own.check.idle_button", {"name": a.get("name") or a.get("id") or "?"}))
    return out


def _filled(entry):
    """The counters of the entry that a technique of it gives back."""
    return {str((m.get("special") or {}).get("give_pool") or "").rpartition(":")[-1] for m in entry.get("maneuvers") or ()}


def _pools(entry):
    out = []
    for p in entry.get("pools") or ():
        start = str(p.get("start") or "").strip()
        if str(p.get("restore") or "manual") == "manual" and start in ("", "0") and not p.get("auto") and not p.get("actions") \
                and str(p.get("id")) not in _filled(entry):
            out.append((False, "own.check.empty_pool", {"name": p.get("name") or p.get("id") or "?"}))
    return out


def _costs(ch, entry):
    """A price from a counter nobody has."""
    have = {p.pid for p in ch.pools} | {str(p.get("id")) for p in entry.get("pools") or ()}
    asked = [str((entry.get("use_cost") or {}).get("pool") or "")]
    asked += [str((m.get("special") or {}).get("cost_pool") or "").rpartition(":")[-1] for m in entry.get("maneuvers") or ()]
    return [(False, "own.check.no_pool", {"name": x}) for x in dict.fromkeys(asked) if x and x not in have]


def _carriers(ch, skip):
    """(name, effects) of everything that counts on the hero now, without the thing itself."""
    for f in ch.feats:
        if f.fid != skip and (not f.is_stance or ch.active_stance == f.fid):
            yield f.title or f.fid, f.effects
    for s in ch.statuses:
        if s.active and s.sid != skip:
            yield s.name, s.effects
    for it in ch.items:
        if it.iid != skip and (it.equipped or it.in_hands or it.base_buff):
            yield it.name, it.effects_on if it.activated and it.effects_on else it.effects_off


def _doubled(session, entry, made):
    """Two bonuses of one type on one number: only the larger one counts, the other source is named."""
    ch, rec = session.character, made[1]
    mine = [e for f in ("effects", "effects_off", "effects_on") for e in ee.draft_effects(entry.get(f) or ())]
    skip = next((getattr(rec, k) for k in ("iid", "fid", "sid", "spid") if hasattr(rec, k)), "")
    out = []
    for e in mine:
        if e.btype in bo.ADDING_TYPES or not e.btype or not str(e.value).lstrip("+-").isdigit() or int(e.value) <= 0:
            continue
        for name, effects in _carriers(ch, skip):
            other = max((int(x.value) for x in effects if x.target == e.target and x.btype == e.btype and str(x.value).lstrip("+-").isdigit()), default=0)
            if other > 0:
                out.append((int(e.value) > other, "own.check.same_more" if int(e.value) > other else "own.check.same_less",
                            {"type": "@btype." + e.btype, "name": name, "n": other}))
    return out


def _hands(session, kind, entry, ch):
    out = []
    for m in ch.maneuvers:
        if m.mid in _ids(entry, kind):
            v = mv.view_one(ch, m)
            if not ar.maneuver_row(ch, v)["rows"]:
                out.append((None, "own.check.hands", {"name": m.name}))
    return out
