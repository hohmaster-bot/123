"""The damage as a throw of its own (package 87A M6; RULES/combat.md "Damage as a throw of its own"), without Qt.

A Moment = one attack that was made: the character as it was (`then`: every number of its damage comes from there, never from
now), its hits (one row a strike, a target, a hand) and what it was made with. last(session) is the newest attack of this
round in the combat log that is not cancelled, so an undo gives the attack before back; out of combat it is the attack
copied last (Session.plain_attack). of_row(...) = a row of the list as if it were made now.

ticks(session, moment) = the switches of the damage its owner has for this attack; damage(...) = the text of the throw and
the ids of the switches in it (the command throw_damage pays them). The crit and "which strikes hit" are ticks of the
window only (Session.strike_ticks), good for one throw."""
from dataclasses import dataclass, replace
from typing import Any, NamedTuple, Tuple

from wp.app import attack_rows as ar
from wp.app import press_data as pd
from wp.app import quick_more as qm
from wp.app import roll_text as rt
from wp.app import throw_rows as tw
from wp.app.strike_after import after_buttons
from wp.core import effects as ef
from wp.model import attack_kind as akd
from wp.model import counted
from wp.model import defense_view as dfv
from wp.model import formula_vars as fv
from wp.model import standard as std
from wp.model import strike as stk
from wp.model import twf
from wp.model.actives import chosen as ac_chosen
from wp.rules_data import rules as rd

ATTACK, MANEUVER, FREE = "use_attack", "use_maneuver", "free_attack"
ABILITY, SPELL = "use_active", "cast_spell"         # package 87A2: only those that roll to hit (app/throw_rows.py)
THROWS = (ABILITY, SPELL)
WEAPONS = (ATTACK, MANEUVER, FREE)                  # the presses of the wheel of the attacks
PRESSES = WEAPONS + THROWS
APART, TOGETHER = "apart", "together"
SETTING = "roll_damage_way"
KINDS = (akd.MELEE, akd.RANGED, akd.THROWN)
PLAIN_LID = 0                          # the attack out of combat: it has no line


class Hit(NamedTuple):
    row: dict                          # an attack row (attack_rows.py) with "name" in words
    target: stk.Target


@dataclass(frozen=True)
class Moment:
    lid: int
    kind: str                          # attack / maneuver
    oid: str                           # the attack record, the maneuver
    record: str                        # the attack record of the weapon
    name: str
    hits: Tuple[Hit, ...]
    then: Any
    way: str = ""
    ends: str = ""                     # the status whose charge this damage uses up (package 87A2)
    case: int = 0                      # which throw of a spell (package 91, app/spell_throws.py)
    made: Tuple = ((), "")             # the ticks and the metamagic of the cast


def damage_types():
    return tuple(dfv.TYPES)


def apart(session):
    return session.setting(SETTING) != TOGETHER


# ------------------------------------------------------------------ the rows of one attack
def _hit(row, maneuver="", free=False):
    return Hit(row, ar.target_of(row, maneuver, free))


def aimed(tr, session, rows):
    """Package 83 E1: -N to hit and +N to the lucky attack (its number gets lower by N)."""
    n = pd.aimed_number(session.character)
    return [dict(r, to_hit=r["to_hit"] - n, lucky=r["lucky"] - n, name="%s, %s" % (r["name"], tr("way.aimed")),
                 hit_lines=tuple(r["hit_lines"]) + (("way_aimed", -n, ()),)) for r in rows]


def rows_of(tr, session, rid, ch=None, way=""):
    """The rows of one press of an attack: the attack, and the off hand of two weapons; their names in words."""
    if way in std.HANDS:                       # package 87B: both weapons / this one alone
        ch = twf.toggled(session.character if ch is None else ch, rid, way == std.DOUBLE)
    rows = ar.rows(session, ch)
    for i, r in enumerate(rows):
        if r["kind"] == "attack" and r["id"] == rid:
            off = ar.offs(rows, i)
            named = [dict(x, name=qm.attack_name(tr, x)) for x in [r] + off]
            return aimed(tr, session, named) if way == pd.AIMED else named
    return []


def maneuver_named(tr, row):
    entries = [dict(r, name=qm.attack_name(tr, r)) for r in row["rows"]]
    seconds = tuple(r and dict(r, name=qm.attack_name(tr, r)) for r in row.get("seconds", ()))
    return dict(row, rows=entries, seconds=seconds, weapon_names=tuple(r["name"] for r in entries))


def index_of(row, record):
    """The entry of the weapon pressed; else the first one it works with."""
    return row["records"].index(record) if record in row["records"] else next(
        (n for n, need in enumerate(row["needs"]) if not need), 0)


def _maneuver_hits(tr, row, i):
    out, times = [], max(1, row["targets"])
    pairs = row.get("seconds") or (None,) * len(row["rows"])
    for k, entry in [(k, x) for k in (range(len(row["rows"])) if row["per_natural"] else (i,))
                     for x in (row["rows"][k], pairs[k]) if x is not None]:
        name = "%s (%s)" % (row["name"], entry["name"])
        out += [_hit(dict(entry, name=name), row["id"]) for _n in range(row["strikes"][k] * times)]
        extra = dict(entry, name=tr("special.roll.extra", name=name), to_hit=entry["to_hit"] + row["extra_hit"])
        out += [_hit(extra, row["id"]) for _n in range(row["extra"] * times)]
    return tuple(out)


def _of_attack(tr, session, lid, ch, rid, way=""):
    rows = rows_of(tr, session, rid, ch, way)
    return Moment(lid, "attack", rid, rid, rows[0]["name"], tuple(_hit(r) for r in rows), ch, way) if rows else None


def _of_maneuver(tr, session, lid, ch, mid, record="", targets=None):
    row = next((r for r in ar.rows(session, ch) if r["kind"] == "maneuver" and r["id"] == mid), None)
    if row is None or not row["rows"] or row["damage_mode"] == "none" or row["roll"] == "none":
        return None                    # no roll to hit: its damage was thrown by the press itself
    row = maneuver_named(tr, dict(row, targets=int(targets)) if targets else row)
    i = index_of(row, record)
    return Moment(lid, "maneuver", mid, row["records"][i], row["name"], _maneuver_hits(tr, row, i), ch)


def _of_free(tr, session, lid, ch, rid):
    row = ar.free_row(session, rid, ch)
    if row is None:
        return None
    from wp.app import mastery_data
    named = dict(row, name=qm.attack_name(tr, dict(row, way=mastery_data.way_name(session, row))))
    return Moment(lid, "attack", rid, rid, named["name"], (_hit(named, free=True),), ch)


def ability(tr, ch, fid, aid, choice="", lid=None, asked=None):
    """A press of an ability as an attack, with or without a roll to hit; None = it throws nothing."""
    f, a = tw.active(_Of(ch), fid, aid)
    if a is None:
        return None
    row = tw.of_active(tr, ch, f, a, choice or ac_chosen(ch, a.ends_status), asked)
    return None if row is None else Moment(lid, "ability", fid + "/" + aid, "", row["name"], (_hit(row),), ch,
                                           ends=a.ends_status)


def spell_now(tr, session, spid, case=0):
    """The throw of a spell: of its last cast while that is the last attack, else as it would be now (package 87A2 C3);
    case = which of its throws."""
    moment = last(tr, session)
    if is_row(moment, "spell", spid):
        if case == moment.case:
            return moment
        with rd.using(moment.then):
            return spell(tr, moment.then, spid, *moment.made, lid=moment.lid, case=case)
    with rd.using(session.character):
        return spell(tr, session.character, spid, tw.ticks_of(session), case=case)


def spell(tr, ch, spid, ticks=(), metamagic="", lid=None, case=0):
    sp = next((x for x in ch.spells if x.spid == spid), None)
    row = tw.of_spell(tr, ch, sp, ticks, metamagic, case) if sp is not None else None
    return None if row is None else Moment(lid, "spell", spid, "", row["name"], (_hit(row),) * row["times"], ch, case=case,
                                           made=(tuple(ticks or ()), metamagic))


def later_hit(tr, moment):
    """The roll to hit of the second ray and the next ones: without what lasts for one roll only (package 95R)."""
    if not counted.once(moment.then):
        return {}
    then = counted.later(moment.then)
    with rd.using(then):
        row = spell(tr, then, moment.oid, *moment.made).hits[0].row
    return {"to_hit": row["to_hit"], "hit_lines": row["hit_lines"]}


def hurts(row):
    return bool(row["dice"] or row["damage"] or row["parts"])


def named(tr, moment, text):
    """The words of the damage button: "Damage 5d6", "Healing 1d8+5"."""
    row = moment.hits[0].row
    text = "%s %s" % (row["word"], text) if row.get("word") else tr("strike.damage", text=text)
    return text + tr("spell_damage.each", n=row["times"]) if row.get("times", 1) > 1 else text


class _Of:
    def __init__(self, ch):
        self.character = ch


def _of_throw(tr, lid, command, p, ch):
    """The throw of a press; None = it is no attack: the damage of an ability without a roll to hit was thrown by the
    press itself, a spell throws later ("every round") or nothing."""
    got = ability(tr, ch, p.get("fid", ""), p.get("aid", ""), p.get("choice", ""), lid,
                  p.get("asked")) if command == ABILITY else spell(
        tr, ch, p.get("spid", ""), p.get("ticks", ()), p.get("metamagic", ""), lid)
    row = got.hits[0].row if got is not None else None
    return got if row and (row["hit"] or row.get("at_once")) and hurts(row) else None


def _moment(tr, session, lid, command, params, ch):
    p = dict(params or {})
    if command in THROWS:
        with rd.using(ch):
            return _of_throw(tr, lid, command, p, ch)
    with rd.using(ch):
        if command == ATTACK:
            return _of_attack(tr, session, lid, ch, p.get("rid", ""), p.get("way", ""))
        if command == FREE:
            return _of_free(tr, session, lid, ch, p.get("rid", ""))
        return _of_maneuver(tr, session, lid, ch, p.get("mid", ""), p.get("record", ""), p.get("targets"))


def of_line(tr, session, lid):
    """The attack of one line of the combat log; None = that line is no attack with a damage."""
    line = session.fight_line(lid)
    if line is None or line.command not in PRESSES:
        return None
    return _moment(tr, session, lid, line.command, line.params, line.before)


def last(tr, session):
    """The attack whose damage can be thrown now, or None."""
    ch = session.character
    if ch is None:
        return None
    if not ch.in_combat:
        kept = session.plain_attack
        return _moment(tr, session, PLAIN_LID, *kept) if kept else None
    for line in reversed(session.fight_lines()):
        if line.round != ch.combat_round:
            return None
        if line.command in PRESSES and not line.cancelled:
            found = of_line(tr, session, line.lid)
            if found is not None or line.command not in THROWS:      # a buff is no attack: the one before stays
                return found
    return None


def of_row(tr, session, kind, oid, record="", way="", whole=False, targets=1):
    """A row of the list as an attack of this moment: its damage thrown without an attack. whole (package 87B) = every strike
    of the press, for the attack and the damage at once; else one strike (of a pair: both weapons)."""
    ch = session.character
    with rd.using(ch):
        if kind == "attack":
            return _of_attack(tr, session, None, ch, oid, way)
        found = _of_maneuver(tr, session, None, ch, oid, record, targets)
        if found is None or whole:
            return found
        row = next(r for r in ar.rows(session, ch) if r["kind"] == "maneuver" and r["id"] == oid)
        one = found.hits[:1]
        return replace(found, hits=one + (found.hits[1:][:1] if row["seconds"][index_of(row, record)] is not None else ()))


# ------------------------------------------------------------------ the ticks
def state(session, moment):
    """{"missed": the numbers of the strikes that did not hit} of this attack; another attack = afresh."""
    kept = session.strike_ticks
    if moment is None or moment.case or kept.get("lid") != moment.lid or moment.lid is None:
        return {"lid": None if moment is None else moment.lid, "missed": ()}
    return kept


def thrown(tr, session):
    """The damage of the attack just made was thrown with it (package 87B)."""
    tick(session, last(tr, session), thrown=True)


def tick(session, moment, **what):
    session.strike_ticks = dict(state(session, moment), **what)


def forget(session):
    session.strike_ticks = {}


def _effect_words(tr, s):
    d, out = s.strike, []
    if d.get("max"):
        out.append(tr("strike.word.max"))
    out += [tr("strike.word." + key) for key in ("triple", "double") if d.get(key)][:1]
    if d.get("as_type"):
        out.append(rt.type_word(tr, d["as_type"]))
    out += [tr("strike.word." + key, n="%+d" % stk.number(s, key)) for key in ("hit", "confirm") if stk.number(s, key)]
    if stk.adds(s) and add_text(s) != "0":
        out.append("+" + add_text(s))
    for key in ("action_back", "morale"):
        if stk.number(s, key):
            out.append(tr("strike.gives." + key, n="%+d" % stk.number(s, key)))
    if (d.get("give_status") or {}).get("name"):
        out.append(tr("special.gives.status", name=d["give_status"]["name"]))
    if d.get("give_pool") and stk.number(s, "give_amount"):
        out.append(tr("special.gives.pool", n=stk.number(s, "give_amount"), name=_pool_name(tr, d["give_pool"])))
    return out


def _pool_name(tr, ref):
    return tr("special.pool." + ref) if ref in stk.COSTS + ("hp",) else ref


def hit_of(session, sid):
    """What a switch adds to the attack beside the damage (package 87B)."""
    s = next((x for x in stk.switches(session.character) if x.sid == sid), None)
    return stk.number(s, "hit") if s is not None and not ef.is_effective(s) else 0


def boosted(session, row, sids):
    """The row with what these switches add to its attack (package 93: the numbers of a boost before it is pressed)."""
    names = {s.sid: s.name for s in stk.switches(session.character)}
    more = tuple(("bonuses", hit_of(session, sid), (names[sid],)) for sid in sids if hit_of(session, sid))
    row = ar.surer(row, [s for s in stk.switches(session.character) if s.sid in sids and not ef.is_effective(s)])
    return dict(row, to_hit=row["to_hit"] + sum(n for _l, n, _s in more), hit_lines=tuple(row["hit_lines"]) + more) if more else row


def lit(ch, sids):
    """The character with these switches on: the attack thrown with a boost that changes it too."""
    return replace(ch, statuses=tuple(replace(s, active=True) if s.sid in sids else s for s in ch.statuses)) if sids else ch


def add_text(s):
    """"1d8" / "1d8+2" / "3" of an add-on."""
    flat = stk.number(s, "flat")
    dice = str(s.strike.get("dice") or "")
    return dice + ("%+d" % flat if flat else "") if dice else str(flat)


def price_words(tr, ch, s):
    turn = [tr("strike.turn_actions", n=stk.number(s, "turn_actions"))] if stk.number(s, "turn_actions") else []
    out = turn + [tr("special.price." + p.kind, n=p.need, name=p.name) for p in stk.prices(ch, (s,))]
    if s.charges is not None:
        out.append(tr("strike.charges", n=s.charges.current, max=s.charges.max))
    return ", ".join(out)


def describe(tr, ch, s):
    """The hover of a switch: what it does, its price, its own words."""
    price = price_words(tr, ch, s)
    return "\n".join(x for x in (", ".join(_effect_words(tr, s)), tr("strike.price", list=price) if price else "",
                                 str(s.strike.get("text") or "") or s.note) if x)


def idle(tr, session, s):
    """Why this switch would do nothing with the next attack; "" = it works."""
    ch = session.character
    with rd.using(ch):
        why = stk.grey(ch, ch, s)
    return why_words(tr, ch, s, why)


def why_words(tr, then, s, why):
    """The reason of a grey switch in words; a condition about a resource says both numbers (package 88)."""
    pid, need = fv.pool_need(str(s.strike.get("condition") or "")) if why == stk.CONDITION else ("", None)
    if need is None:
        return tr("strike.why." + why) if why else ""
    name = next((p.name for p in then.pools if p.pid == pid), pid)
    return tr("strike.why.pool", name=name, have=fv.pool_current(then, pid), need=need)


def label(tr, s):
    """The word on the button of a switch: its name; extra damage says itself in dice, its owner stands in the hover (without
    dice in the button: two of them were the same word)."""
    if not stk.addon(s) or stk.number(s, "hit"):
        return s.name
    text = add_text(s)
    return "+" + text if text != "0" else "%s: %s" % (tr("strike.addon"), s.name)


def spoken(tr, s):
    """How the text of a throw calls it."""
    return "%s %s" % (tr("strike.addon").lower(), add_text(s)) if stk.addon(s) and not stk.number(s, "hit") else s.name


def row_formula(tr, session, row, maneuver=""):
    """The macro of the damage of a row while a switch is on; "" = no switch changes it."""
    ch = session.character
    if not stk.on(ch):
        return ""
    moment = Moment(None, "", "", "", "", (_hit(row, maneuver),), ch)
    return button_text(tr, session, moment) if _chosen(session, moment, moment.hits[0]) else ""


def ticks(tr, session, moment):
    """({"sid", "name", "on", "why" ("" = it works), "tip", "adds"}, ...): what fits the first strike of this attack."""
    ch = session.character
    if moment is None or not moment.hits or moment.hits[0].row.get("apart"):
        return ()
    out = []
    with rd.using(ch):
        for s in stk.switches(ch, moment.then):
            if stk.unfit(moment.then, s, moment.hits[0].target):
                continue
            s = stk.held(s, moment.hits[0].target)
            why, name = why_words(tr, moment.then, s, stk.grey(ch, moment.then, s)), s.name
            if stk.addon(s) and not stk.number(s, "hit"):
                name = "%s: %s" % (tr("strike.addon"), s.name)
            out.append({"sid": s.sid, "name": name, "label": label(tr, s), "on": s.active, "why": why, "tip": describe(tr, ch, s),
                        "adds": stk.adds(s), "addon": stk.addon(s), "has": stk.covered(ch, s), "one_of": s.strike.get("one_of", ""),
                        "text": add_text(s), "hit": stk.number(s, "hit")})
    return tuple(out)


# ------------------------------------------------------------------ the throw
def mods_of(tr, chosen):
    return rt.Mods(any(s.strike.get("max") for s in chosen), any(s.strike.get("double") for s in chosen),
                   tuple((str(s.strike.get("dice") or ""), stk.number(s, "flat"), str(s.strike.get("type") or ""), spoken(tr, s))
                         for s in chosen if stk.adds(s)), next((str(s.strike["as_type"]) for s in chosen if s.strike.get("as_type")), ""),
                   triple=any(s.strike.get("triple") for s in chosen))


def _chosen(session, moment, hit, extra=(), free_only=False):
    if hit.row.get("apart"):               # package 91: a spell without a roll to hit, a healing
        return ()
    ch = session.character
    with rd.using(ch):
        got = stk.chosen(ch, moment.then, hit.target, extra)
    return tuple(s for s in got if not free_only or not stk.pays(s))


def button_text(tr, session, moment, extra=()):
    """What the damage button throws: "3d6+9", "(3d6+9)*2"."""
    if moment is None or not moment.hits:
        return ""
    hit = moment.hits[0]
    with rd.using(moment.then):
        return rt.damage_formula(tr, hit.row, mods=mods_of(tr, _chosen(session, moment, hit, extra)))


def damage(tr, session, moment, extra=(), instead=False, only=None):
    """(the text, the ids of the switches in it) of the damage of this attack, "" = every strike is unticked."""
    now, fmt = state(session, moment), session.setting("roll_format")
    instead = instead or bool(now.get("thrown"))       # package 87B: thrown with the attack already
    out, sids = [], []
    for n, hit in enumerate(moment.hits):
        if n in now["missed"] if only is None else n != only:
            continue
        chosen = _chosen(session, moment, hit, extra)
        sids += [s.sid for s in chosen if s.sid not in sids]
        row = hit.row
        if len(moment.hits) > 1 and only is None:
            row = dict(row, name="%s %d/%d" % (row["name"], n + 1, len(moment.hits)))
        with rd.using(moment.then):
            texts = [str(s.strike.get("text") or "") for s in chosen] + list(row.get("said", ())) + list(row.get("notes", ()))
            out.append(rt.damage(tr, row, mods_of(tr, chosen), texts, fmt, instead))
    return rt.NL.join(out), tuple(sids)


def together_mods(tr, session, moment):
    """The old way (the damage with the attack): the free switches that are on are in the first damage too."""
    if moment is None:
        return rt.PLAIN
    chosen = _chosen(session, moment, moment.hits[0], free_only=True)
    return mods_of(tr, chosen)._replace(said=tuple(str(s.strike["text"]) for s in chosen if s.strike.get("text")))


def boosts(tr, session, moment):
    """The add-ons of this attack for the outer circle of the wheel, the rows of ticks(): the ones that work; extra damage of a
    class (package 88) also while it does nothing (with "why") or is switched on already."""
    return tuple(x for x in ticks(tr, session, moment) if x["adds"] and (x["addon"] or not x["why"] and not x["on"]))


def boosts_now(tr, session, row, maneuver=""):
    """The same for a row of the list that was not made yet."""
    ch = session.character
    if not any(stk.adds(s) for s in stk.switches(ch)):
        return ()
    return boosts(tr, session, Moment(None, "", "", "", "", (_hit(row, maneuver),), ch))


def shown(tr, session):
    """The last attack when there is something to say under it, else None: with the damage apart always, with the damage
    together only for a character that has such switches."""
    moment = last(tr, session)
    return moment if moment is not None and (apart(session) or ticks(tr, session, moment) or after_buttons(session, moment)) else None


def double(moment):
    """Was this attack one with two weapons (package 87B)?"""
    return moment.kind == "attack" and len(moment.hits) > 1


def is_row(moment, kind, oid, record=""):
    """Is this attack the row of the list (a technique: under that weapon)?"""
    return moment is not None and (moment.kind, moment.oid) == (kind, oid) and (not record or moment.record == record)


def pay(session, sids):
    """Does the throw take or give something of the sheet?"""
    return any(stk.pays(s) or stk.gives(s) for s in stk.switches(session.character) if s.sid in sids)


def most_targets(session):
    with rd.using(session.character):
        return int(rd.const("special.max_targets", session.character))
