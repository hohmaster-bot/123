"""Package 85 part A (RULES/combat.md "Styles of Ranniag"): the three styles taken from the shipped catalog. The tables
below are written BY HAND from the documents of the owner, not from the JSON: for every style, weapon and level 3, 5,
7, 8, 10, 12 the techniques that are open; the price and the dice of each; a fight with Me liquescit with every press
cancelled in the combat log. Run: python Wp_claude/tests/model/test_p85b.py"""
import os
import sys
import tempfile
from dataclasses import replace

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, ROOT)

from _runner import Suite  # noqa: E402

from wp.app import ui_data  # noqa: E402
from wp.app.session import Session  # noqa: E402
from wp.model import attack_view as av  # noqa: E402
from wp.model import maneuver_view as mv  # noqa: E402
from wp.model import records as rec  # noqa: E402
from wp.model import special as spc  # noqa: E402
from wp.model import style_lines as sl  # noqa: E402

S = Suite("test_p85b")
TMP = tempfile.mkdtemp(prefix="wp_p85b_")
LEVELS = (3, 5, 7, 8, 10, 12)
ME, NINIA, SEMPER = "me_liquescit", "ninia_agit", "semper_eligit"
STANCE = {ME: "me_liquescit.stance", NINIA: "ninia_agit.concert"}
COUNT = [0]


def run(s, command, **params):
    r = s.dispatch(command, **params)
    assert r.ok, (command, r.reason, r.params)
    return r


def take(s, kind, eid):
    return run(s, "catalog_add", kind=kind, entry=ui_data.catalog_entry(s, kind, eid))


def hero(gid, level, held=(), rules="ranniag", stance=True):
    """A character with the style at the level and the weapons in the hands; rich enough to pay any one price."""
    COUNT[0] += 1
    base = os.path.join(TMP, str(COUNT[0]))
    s = Session(os.path.join(base, "characters"), os.path.join(base, "settings"))
    s.new("Actor")
    if rules:
        take(s, "mechanics", rules)
    take(s, "weapon_groups", gid)
    ch = s.character
    s.character = replace(ch, weapons=tuple(
        replace(e, weapon=replace(e.weapon, grades=level)) if e.gid == gid else e for e in ch.weapons),
        balance_bonus=30, balance_current=30, spirit_current=30)
    for wid in held:
        take(s, "weapons", wid)
        run(s, "equip_hands", iid=s.character.items[-1].iid)
    if stance and gid in STANCE and any(f.fid == STANCE[gid] for f in s.character.feats):
        run(s, "set_active_stance", fid=STANCE[gid], pay="spirit")
    else:
        run(s, "set_iterative_count", n=0)
    return s


def views(s):
    return {m.mid.split(".")[1]: (m, mv.view_one(s.character, m)) for m in s.character.maneuvers}


def opened(s):
    """The techniques that can be made with what is in the hands at this level (the price aside)."""
    return " ".join(sorted(k for k, (_m, v) in views(s).items()
                           if any(not w.need for w in v.weapons)
                           and not any(r.startswith(mv.GROUP_LEVEL) for r in v.reasons)))


def table(gid, held):
    return [opened(hero(gid, n, held)) for n in LEVELS]


def words(*rows):
    return [" ".join(sorted(r.split())) for r in rows]


# ------------------------------------------------------------------ which technique opens when (by hand)
ALWAYS7 = "peak integrity rubin_up"


@S.case("me-bare", "bare hand: peak from 5; 7: integrity, rubin, peak A; 10: the fire lord; 12: the older one and the "
        "speed fight", words("", "peak", ALWAYS7 + " peak_a", ALWAYS7 + " peak_a", ALWAYS7 + " peak_a lord",
                             ALWAYS7 + " peak_a speed_up lord_old"))
def _():
    return table(ME, ())


@S.case("me-knuckles", "knuckles: peak B from 7, the tail 8, the crushing one 9", words(
    "", "peak", ALWAYS7 + " peak_b", ALWAYS7 + " peak_b tail", ALWAYS7 + " peak_b tail crush lord",
    ALWAYS7 + " peak_b tail crush lord_old"))
def _():
    return table(ME, ("me_knuckles",))


@S.case("me-dagger", "dagger: the thorn 7, the shock 8", words(
    "", "peak", ALWAYS7 + " ship", ALWAYS7 + " ship shock", ALWAYS7 + " ship shock lord",
    ALWAYS7 + " ship shock lord_old"))
def _():
    return table(ME, ("me_dagger",))


@S.case("me-flame", "liquid flame needs level 6 itself: nothing at 5; 7 the fire, 8 the dragon, 9 the bones", words(
    "", "", ALWAYS7 + " fire", ALWAYS7 + " fire sky_dragon", ALWAYS7 + " fire sky_dragon bones lord",
    ALWAYS7 + " fire sky_dragon bones lord_old"))
def _():
    return table(ME, ("liquid_flame",))


NI10 = "accent shift"
NI12 = NI10 + " amplify impromptu"


@S.case("ninia-wand", "wand: the holy guide at 4 to 5, the older one from 6 alone; 9 the conductor", words(
    "", "holy", "holy_old", "holy_old", "holy_old conductor " + NI10, "holy_old conductor " + NI12))
def _():
    return table(NINIA, ("verdante_wand",))


@S.case("ninia-strings", "strings: maj 4, etude 7, the saint 9", words(
    "", "maj", "maj etude", "maj etude", "maj etude saint " + NI10, "maj etude saint " + NI12))
def _():
    return table(NINIA, ("string_instrument",))


@S.case("ninia-wind", "wind: echo 4, the check of mistakes 8", words(
    "", "echo", "echo", "echo check", "echo check " + NI10, "echo check " + NI12))
def _():
    return table(NINIA, ("wind_instrument",))


@S.case("semper-long", "long bow: mark 4, opening 5, its better form 7 replaces it, concentration 6", words(
    "", "red_mark opening", "red_mark concentration opening_up", "red_mark concentration opening_up new_target",
    "red_mark concentration opening_up new_target coordinated",
    "red_mark concentration opening_up new_target coordinated memory"))
def _():
    return table(SEMPER, ("longbow",))


@S.case("semper-composite", "the composite long bow takes the techniques of the long bow", True)
def _():
    return table(SEMPER, ("composite_longbow",)) == table(SEMPER, ("longbow",))


@S.case("semper-siege", "siege bow: the siege technique 6, the titan 7, no concentration", words(
    "", "red_mark opening", "red_mark siege titan opening_up", "red_mark siege titan opening_up new_target",
    "red_mark siege titan opening_up new_target coordinated",
    "red_mark siege titan opening_up new_target coordinated memory"))
def _():
    return table(SEMPER, ("siege_bow",))


@S.case("semper-cqb", "CQB needs level 6 itself: the stun 6, the fuse 8, persistence 10 (expert 3)", words(
    "", "", "red_mark stun", "red_mark stun new_target fuse", "red_mark stun new_target fuse persist",
    "red_mark stun new_target fuse persist"))
def _():
    return table(SEMPER, ("cqb",))


@S.case("cqb-beside", "CQB takes no hand: a bow (2 hands) and CQB are held together and each has its techniques",
        (2, True, True))
def _():
    from wp.model import derived_view as dv
    s = hero(SEMPER, 7, ("longbow", "cqb"))
    got = opened(s).split()
    return dv.hands_used(s.character), "stun" in got, "concentration" in got


# ------------------------------------------------------------------ prices and numbers (by hand)
def price(s, key):
    m = views(s)[key][0]
    sp = spc.of(m)
    actions = 1 if m.actions is None else m.actions
    balance = "all" if sp.balance_all else m.cost_balance
    return balance, m.cost_spirit, m.cost_reactions, actions


@S.case("me-prices", "(balance, spirit, reactions, actions)", [
    (2, 0, 0, 1), (0, 0, 0, 2), (5, 0, 0, 0), (3, 0, 0, 1), (2, 0, 0, 1), (6, 0, 0, 2), (4, 0, 0, 1), (10, 0, 0, 0),
    (3, 0, 0, 1), (10, 0, 0, 1), (6, 0, 0, 1), (0, 4, 0, 0), (8, 0, 0, 1), (0, 0, 0, 0), (8, 0, 0, 1)])
def _():
    s = hero(ME, 9)                  # the sheet has them all below 10 ...
    first = [price(s, k) for k in ("peak", "integrity", "rubin_up", "peak_a", "peak_b", "ship", "fire", "tail",
                                   "shock", "sky_dragon", "crush", "bones", "lord", "speed_up")]
    return first + [price(hero(ME, 12), "lord_old")]     # ... the older lord replaces the lord at 12


@S.case("ninia-prices", "(balance, spirit, reactions, actions)", [
    (0, 0, 0, 2), (4, 0, 0, 2), (4, 0, 0, 2), (0, 0, 0, 2), (0, 0, 0, 2), (6, 0, 0, 2), (0, 0, 0, 2), (0, 0, 0, 2),
    (8, 0, 0, 3), (0, 0, 0, 2), (0, 8, 0, 2), (0, 0, 1, 0)])
def _():
    low, high = hero(NINIA, 4), hero(NINIA, 12)
    return [price(low, "holy")] + [price(high, k) for k in (
        "maj", "echo", "holy_old", "etude", "check", "accent", "conductor", "saint", "shift", "amplify", "impromptu")]


@S.case("semper-prices", "(balance, spirit, reactions, actions)", [
    (0, 4, 0, 0), ("all", 0, 0, 0), (5, 0, 0, 1), (0, 0, 0, 1), (4, 0, 0, 2), ("all", 0, 0, 0), (6, 0, 0, 1),
    ("all", 0, 0, 3), (2, 0, 1, 0), (3, 0, 1, 0), (6, 0, 0, 1), (0, 0, 0, 0)])
def _():
    low, high = hero(SEMPER, 5), hero(SEMPER, 12)
    return [price(low, "red_mark"), price(low, "opening")] + [price(high, k) for k in (
        "concentration", "siege", "stun", "opening_up", "titan", "new_target", "fuse", "coordinated", "persist",
        "memory")]


def shot(s, key):
    """(dice, to hit, damage, crit from, strikes) of the technique with the first weapon it opens with."""
    m, v = views(s)[key]
    w = next(x for x in v.weapons if not x.need)
    r = next(x for x in rec.visible(s.character) if x.rid == w.record)
    return w.view.dice[1], w.to_hit, w.damage, w.view.crit_range, spc.strikes(s.character, m, r)


@S.case("me-numbers", "Str 10: lord 3d6 with the crit of the knuckles (19), older 3d6 from 14; knuckles 1d4 -> 1d6 by peak B; crush 2d6; thorn 3 "
        "strikes; fire -2", [("3d6", 0, 0, 19, 1), ("3d6", 0, 0, 14, 1), ("1d6", 0, 0, 19, 1), ("2d6", 0, 0, 19, 1),
                             ("1d4", 0, 0, 19, 3), ("1d4", -2, 0, 18, 1)])
def _():
    return [shot(hero(ME, 10, ("me_knuckles",)), "lord"), shot(hero(ME, 12, ("me_knuckles",)), "lord_old"),
            shot(hero(ME, 7, ("me_knuckles",)), "peak_b"), shot(hero(ME, 9, ("me_knuckles",)), "crush"),
            shot(hero(ME, 7, ("me_dagger",)), "ship"), shot(hero(ME, 7, ("liquid_flame",)), "fire")]


@S.case("semper-numbers", "siege 1d10 -> 1d12; titan 2d6 and a crit from 18; coordinated -4; extra -6; fuse +2",
        [("1d12", 0, 0, 20, 1), ("2d6", 0, 0, 18, 1), ("1d8", -4, 0, 20, 1), ("1d8", -6, 0, 20, 1),
         ("1d4", 0, 2, 20, 1), ("1d8", 0, 0, 20, 1)])
def _():
    siege, long_ = hero(SEMPER, 12, ("siege_bow",)), hero(SEMPER, 12, ("longbow", "cqb"))
    return [shot(siege, "siege"), shot(siege, "titan"), shot(long_, "coordinated"), shot(long_, "memory"),
            shot(long_, "fuse"), shot(long_, "opening_up")]


@S.case("save", "the better opening shot: Fortitude 13 + the level of the style (7) = 20; echo: Reflex 14",
        (("fort", 20), ("ref", 14)))
def _():
    a, b = hero(SEMPER, 7, ("longbow",)), hero(NINIA, 7, ("wind_instrument",))
    return spc.save_dc(a.character, views(a)["opening_up"][0]), spc.save_dc(b.character, views(b)["echo"][0])


# ------------------------------------------------------------------ passive lines, counters, rules
def lines(s):
    return " ".join(sorted(x.lid for _e, x in sl.working(s.character)))


@S.case("lines", "lines by level and weapon; without the stance of the style none", [
    "iskra rubin", "iskra iskra_up rubin rubin_round", "daughter iskra iskra_up peak_safe rubin rubin_round speed_fight",
    "", "breath daughter iskra iskra_up rubin rubin_round",
    "controlled domain jump memory priority sniper support use_weak"])
def _():
    a, b = hero(ME, 4), hero(ME, 6)
    c, d = hero(ME, 10), hero(ME, 10, stance=False)
    e = hero(ME, 10, ("me_dagger",))
    f = hero(SEMPER, 12, ("longbow",))
    return [lines(x) for x in (a, b, c, d, e, f)]


def pools(s):
    return {p.name: (p.current, p.max) for p in s.character.pools}


@S.case("spark", "Iskra 0..5: a fight starts with 0 below 12 (whatever stood), with 3 at 12; Ritm starts with 0",
        ((0, "5"), (3, "5"), (0, "5")))
def _():
    a, b, c = hero(ME, 10), hero(ME, 12), hero(NINIA, 8)
    out = []
    for s, name in ((a, "\u0418\u0441\u043a\u0440\u0430"), (b, "\u0418\u0441\u043a\u0440\u0430"),
                    (c, "\u0420\u0438\u0442\u043c")):
        s.character = replace(s.character, pools=tuple(replace(p, current=2) for p in s.character.pools))
        run(s, "start_combat")
        out.append(pools(s)[name])
    return tuple(out)


@S.case("stance", "the stance of Me liquescit: no dodge to AC, no flanking; the concert takes 10 spirit, 1 BP or 4 mana",
        (True, True, [("spirit", 10), ("bp", 1), ("mana", 4)], 20))
def _():
    from wp.model import derived_view as dv
    s = hero(ME, 5)
    flags = {e.target for _src, e in _active(s.character)}
    n = hero(NINIA, 5)
    price_ = [tuple(x) for x in next(f for f in n.character.feats if f.fid == STANCE[NINIA]).stance_price]
    return "no_dodge" in flags, "cannot_be_flanked" in flags, price_, n.character.spirit_current


def _active(ch):
    from wp.model import blocks as blk
    return tuple(blk.active_effects(ch))


@S.case("rules-off", "in Classic nothing of a style of Ranniag is on the sheet; back in Ranniag it is again",
        ((0, 0, 0, ""), True))
def _():
    s = hero(ME, 7, rules="")
    ch = s.character
    off = (len(ch.maneuvers), len([f for f in ch.feats if f.is_stance]), len(ch.pools), lines(s))
    take(s, "mechanics", "ranniag")
    return off, len(s.character.maneuvers) > 0


# ------------------------------------------------------------------ a fight, every press cancelled in the log
def numbers(s):
    from wp.commands import action_cmds as act
    ch = s.character
    st = next((x for x in ch.statuses if x.active and x.attacks), None)
    spark = next(p.current for p in ch.pools)
    return (ch.balance_current, spark, ch.iterative_count, act.actions_current(ch),
            0 if st is None else st.attacks - st.attacks_used)


def cancel_last(s):
    r = s.fight_turn_line(s.fight_lines()[-1].lid)
    assert r.ok, r.reason
    return numbers(s)


def blow(s):
    rid = next(r for r in rec.visible(s.character) if r.item != rec.UNARMED).rid
    run(s, "use_attack", rid=rid)


def fight():
    s = hero(ME, 10, ("liquid_flame",))
    run(s, "start_combat")
    run(s, "set_active_stance", fid=STANCE[ME])
    s.character = replace(s.character, balance_current=30)
    return s


@S.case("peak", "Dragon peak: at iteration 0 one strike, after an attack two; 2 balance, +2 Iskra; cancelled = as before",
        (1, (28, 2, 1), True, 2, True))
def _():
    s = fight()
    first_view = views(s)["peak"]
    weapon = first_view[1].weapons[0]
    record = next(x for x in rec.visible(s.character) if x.rid == weapon.record)
    plain = spc.strikes(s.character, first_view[0], record)
    before = numbers(s)
    run(s, "use_maneuver", mid="me_liquescit.peak")
    after = numbers(s)[:3]
    back = cancel_last(s) == before
    blow(s)
    m = views(s)["peak"][0]
    with_penalty = spc.strikes(s.character, m, next(x for x in rec.visible(s.character) if x.rid == weapon.record))
    before = numbers(s)
    run(s, "use_maneuver", mid="me_liquescit.peak")
    return plain, after, back, with_penalty, cancel_last(s) == before


@S.case("sky", "Sky dragon: 10 balance, three attacks over two rounds without a penalty, then the penalty is back; "
        "every press cancelled and put back", ((20, 0, 0, 3), [2, 1, 0], (0, 0, 0), True, [True, True, True, True]))
def _():
    s = fight()
    start = numbers(s)
    run(s, "use_maneuver", mid="me_liquescit.sky_dragon")
    got = numbers(s)
    pressed = (got[0], got[1], got[2], got[4])
    back_status = cancel_last(s) == start
    assert s.fight_turn_line(s.fight_lines()[-1].lid, cancel=False).ok
    left, penalties, undone = [], [], [back_status]
    for i in range(3):
        if i == 2:
            run(s, "tick")
        r = next(x for x in rec.visible(s.character) if x.item != rec.UNARMED)
        penalties.append(dict((x.label, x.value) for x in av.attack(s.character, r).to_hit_lines).get("iterative", 0))
        before = numbers(s)
        blow(s)
        now = numbers(s)
        left.append(now[4])
        assert cancel_last(s) == before, (i, numbers(s), before)
        assert s.fight_turn_line(s.fight_lines()[-1].lid, cancel=False).ok
        undone.append(numbers(s) == now)
    return pressed, left, tuple(penalties), numbers(s)[4] == 0, undone


@S.case("outer-circle", "the outer circle of the knuckles at 12: the seven techniques of the style that are open with "
        "them (package 87B 4: also those without a roll), aimed and aggressive; never more than 12", (9, True, True))
def _():
    from wp.app import quick_cells as qc
    from wp.app import radial as geo
    from wp.app import radial_ways as rw
    from wp.i18n import i18n
    s = hero(ME, 12, ("me_knuckles",))
    rid = next(r for r in rec.visible(s.character) if r.item != rec.UNARMED).rid
    ways = rw.of(s, lambda key, **p: i18n.t(key, "ru", **p), {"kind": qc.ATTACK, "id": rid})
    page = rw.fitted(ways, geo.MOST)
    kinds = [w.do[0] for w in page]
    return len(ways), len(page) <= 12, rw.AIMED in kinds and rw.AGGRESSIVE in kinds


if __name__ == "__main__":
    sys.exit(S.run())
