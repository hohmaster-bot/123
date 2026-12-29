"""Package 89B: the class Mekhanik played press by press at the levels 1, 3 and 6. The numbers are counted by hand from
Wp_claude/RULES/classes_src/mekhanik.txt (the hero: Int 16, Dex 14, the rest 10).
Run: python Wp_claude/tests/model/test_p89b_mekhanik.py"""
import io
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from dataclasses import replace  # noqa: E402

from _runner import Suite  # noqa: E402  (puts the root of the program on the path)
import class_kit as k  # noqa: E402

from wp.catalog import store as cs  # noqa: E402
from wp.commands import dispatch  # noqa: E402
from wp.model import attack_view as av  # noqa: E402
from wp.model import size_view  # noqa: E402
from wp.model import class_view as cv  # noqa: E402
from wp.model import defense_view as dfv  # noqa: E402
from wp.model import derived_view as dv  # noqa: E402
from wp.model import moves  # noqa: E402
from wp.model import stats_view  # noqa: E402
from wp.model import summons as sm  # noqa: E402

S = Suite("test_p89b_mekhanik")
SOURCE = os.path.join(HERE, "..", "..", "RULES", "classes_src", "mekhanik.txt")
WEAPONS = {e["id"]: e for e in cs.load_shipped("weapons").entries}
ARMOR = {e["id"]: e for e in cs.load_shipped("armor_shields").entries}
FUEL = "mekh_fuel"


def take(ch, *aids):
    """Abilities by their short id; a first talent brings the base ability of its branch; "id=choice"."""
    for a in aids:
        a, _x, choice = a.partition("=")
        e = k.ABILITIES["mekh_" + a]
        ch = dispatch(ch, "catalog_add", kind="class_abilities", entry=e, grants=[k.ABILITIES[b] for b in e.get("brings", ())]).state
        if choice:
            ch = dispatch(ch, "set_ability_choice", fid=ch.feats[-1].fid, value=choice).state
    return ch


def mech(level, *aids):
    ch = k.packed(k.hero(die=6, stats={"int": 16, "dex": 14}), "mekhanik_1")
    ch = take(replace(ch, level=level), *aids)
    return fuel(ch, k.pool(ch, FUEL)[1])


def fuel(ch, n):
    return replace(ch, pools=tuple(replace(p, current=n) if p.pid == FUEL else p for p in ch.pools))


def left(ch):
    return k.pool(ch, FUEL)[0]


def use(ch, fid, aid=None, **kw):
    return dispatch(ch, "use_active", fid="mekh_" + fid, aid=aid or fid, **kw).state


def refused(ch, fid, aid=None, **kw):
    return k.refused(ch, "use_active", fid="mekh_" + fid, aid=aid or fid, **kw)


def ticks(ch, n):
    for _i in range(n):
        ch = dispatch(ch, "tick").state
    return ch


def on(ch, sid="mekh_exo"):
    return any(s.sid == sid and s.active for s in ch.statuses)


def card(ch, name):
    return next(b for b in sm.view(ch)["creatures"] if b["head"]["name"] == name)


ALPHA, ART, FIGHTER = (next(c["name"] for c in k.ABILITIES[a]["creatures"]) for a in ("mekh_alpha", "mekh_art", "mekh_doll"))


# ------------------------------------------------------------------ the text and the tables
def clean(t):
    return re.sub(r"\s+", " ", t.replace("*", "").replace("\\", "")).strip()


@S.case("texts", "every line of every ability stands in the source word for word", [])
def _():
    with io.open(SOURCE, encoding="utf-8") as f:
        src = clean(f.read())
    return [(e["id"], line[:50]) for e in k.ABILITIES.values() if e.get("class") == "mekhanik"
            for line in e["text"].split("\n") if clean(line) and clean(line) not in src]


@S.case("tables", "the fuel by the table of the text, the difficulty 10 + level / 2 + Int 3, the points 4 + level and 1 + level",
        {1: (3, 13, 5, 2), 3: (7, 14, 7, 4), 6: (16, 16, 10, 7)})
def _():
    out = {}
    for lvl in (1, 3, 6):
        ch = mech(lvl)
        out[lvl] = (k.pool(ch, FUEL)[1], k.number(ch, "mekh_dc"), cv.allowed(ch, k.ABILITIES["mekh_exo_armor"]["pick"]),
                    cv.allowed(ch, k.ABILITIES["mekh_alpha_fast"]["pick"]))
    return out


# ------------------------------------------------------------------ the exoskeleton
SUIT = ("exo_armor", "exo_armor", "exo_engine", "exo_water", "exo_element=fire")


@S.case("exo", "level 1, five points: off nothing counts; on: 1 fuel, 3 actions, AC 12 + 4 = 16, fire 5, swims as fast as it walks",
        (((12, 0, ()), 3), (16, 5, True), (2, 0), (12, 0, ())))
def _():
    ch = dispatch(mech(1, *SUIT), "start_combat").state
    off = (dv.ac(ch), dfv.resist(ch, "fire"), moves.moves(ch)), left(ch)
    r = use(ch, "exo")
    swim = {m[0]: m[1] for m in moves.moves(r)}
    now = dv.ac(r), dfv.resist(r, "fire"), swim == {"swim": dv.speed(r)}
    end = use(r, "exo")
    return off, now, (left(r), r.actions_current), (dv.ac(end), dfv.resist(end, "fire"), moves.moves(end))


@S.case("five rounds", "1 fuel after every five rounds, the reminder one round before; no fuel = off; the economical suit: ten rounds",
        ((True, 2, 0), (True, 2, 1), (True, 1, 0), (True, 1), (False, 0), (True, 2), (True, 1)))
def _():
    def soon(ch):
        return sum(1 for n in ch.trigger_notes if n.tid == sm.PAY and not n.handled)
    ch = use(dispatch(mech(1, *SUIT), "start_combat").state, "exo")
    a, b = ticks(ch, 3), ticks(ch, 4)
    c = ticks(ch, 5)
    d = ticks(c, 4)
    e = ticks(fuel(d, 0), 1)
    slow = use(dispatch(mech(1, "exo_economy"), "start_combat").state, "exo")
    return (on(a), left(a), soon(a)), (on(b), left(b), soon(b)), (on(c), left(c), soon(c)), (on(d), left(d)), (on(e), left(e)), \
        (on(ticks(slow, 9)), left(ticks(slow, 9))), (on(ticks(slow, 10)), left(ticks(slow, 10)))


@S.case("a level", "level 1 -> 2: one more point of the suit and one of the inventions are said with the level", (("class.remind.left", (2,)),))
def _():
    ch = mech(1, "exo_armor", "exo_armor", "exo_armor", "exo_shield", "exo_shield", "alpha_fast", "alpha_combat")
    ch = dispatch(ch, "add_experience", amount=1000).state
    return dispatch(ch, "level_up", hp_roll=3).info["reminders"][2:]


@S.case("old notes", "the reminder of the payment is gone with its round, that of the drones and of the payment with the combat", (1, 0, (1, 0)))
def _():
    ch = use(dispatch(mech(1, *SUIT), "start_combat").state, "exo")

    def notes(ch, *kinds):
        return sum(1 for n in ch.trigger_notes if n.tid in kinds and not n.handled)
    soon = ticks(ch, 4)
    off = ticks(fuel(soon, 0), 1)
    ch = ticks(use(dispatch(mech(1, "art_strong"), "start_combat").state, "art"), 1)
    return notes(soon, sm.PAY), notes(off, sm.PAY), (notes(ch, sm.TURN), notes(dispatch(ch, "end_combat").state, sm.PAY, sm.TURN))


@S.case("why not", "no fuel; worn armor", ("not_enough_need_per", "press_needs_no_armor"))
def _():
    ch = mech(1, *SUIT)
    worn = dispatch(ch, "catalog_add", kind="armor_shields", entry=next(e for e in ARMOR.values() if e["kind"] == "armor")).state
    worn = dispatch(worn, "equip_item", iid=worn.items[-1].iid).state
    return refused(fuel(ch, 0), "exo"), refused(worn, "exo")


@S.case("points", "a set changed in one step; before the first start it is free, after it dropping costs 2 time points, adding never; "
        "too few time points: refused", (["exo_engine", "exo_water"], 2, 1, "not_enough_ov_need", 0))
def _():
    from wp.app import options_view as ov
    ch = mech(1, "exo_engine")
    ch = dispatch(ch, "change_options", group="mekh_exo", take=[{"entry": k.ABILITIES["mekh_exo_water"]}]).state
    got = sorted(f.fid[5:] for f in ch.feats if f.group == "mekh_exo")
    before = ov.price(ch, "mekh_exo", {})
    ch = replace(use(ch, "exo"), ov=3)
    price = ov.price(ch, "mekh_exo", {"mekh_exo_engine": 1})
    more = ov.price(ch, "mekh_exo", {"mekh_exo_engine": 1, "mekh_exo_water": 1, "mekh_exo_armor": 1})
    r = dispatch(ch, "change_options", group="mekh_exo", drop=("mekh_exo_water",), ov=price)
    return got, price - before, r.state.ov, k.refused(replace(ch, ov=1), "change_options", group="mekh_exo", drop=("mekh_exo_water",), ov=2), more


@S.case("limits", "armor 3 times at level 1, 4 times at level 4: more is said, not refused", (("option_over",), ()))
def _():
    four = ("exo_armor",) * 4
    return tuple(tuple(w[0] for w in cv.warnings(mech(lvl, *four)) if w[0] == "option_over") for lvl in (1, 4))


@S.case("huge", "the massive build: two sizes: AC and attack -2, CMB and CMD +2 against the same hero without it", (-2, 2, "huge"))
def _():
    ch = use(mech(1, "exo_huge"), "exo")
    small = use(mech(1), "exo")
    return dv.ac(ch) - dv.ac(small), stats_view.cmd(ch).total - stats_view.cmd(small).total, size_view.size(ch)


@S.case("rockets", "three rockets: 3 fuel, 3d6 fire", ((3, 0), (("3d6", 0, "fire"),)))
def _():
    from wp.model import actives, throws
    ch = use(mech(3, "exo_rockets"), "exo")
    f, a = actives.find(ch, "mekh_exo_rockets", "rockets")
    before = left(ch)
    r = use(ch, "exo_rockets", "rockets", asked=3)
    return (before - left(r), left(r) - 3), tuple(tuple(x) for x in throws.of_active(ch, a, asked=3))


# ------------------------------------------------------------------ the machines
@S.case("alpha", "level 1: HP 7, AC 10 + Dex 2 + 4 and the armor of the exoskeleton 4 more, though it is off; hit 1 + 2, 1d8+2; "
        "off she weighs 2 in the bag, on nothing", ((7, 20, 3, "1d8+2", 3), (0, 2)))
def _():
    ch = mech(1, "exo_armor", "exo_armor", "alpha_fast")
    ch = use(ch, "alpha")
    b = card(ch, ALPHA)
    a = b["attack"]["attacks"][0]
    off = dispatch(ch, "creature_toggle_active", cid=b["head"]["id"]).state
    from wp.model import creature_gear as cg
    return (b["head"]["hp_max"], b["defence"]["ac_cells"]["2"], a["bonus"], a["damage"], b["head"]["actions_max"]), \
        (cg.bulk_off(ch), cg.bulk_off(off))


@S.case("alpha with a sword", "level 6 with the combat talent: BAB 6 + Str 2 = 8 with the sword of the owner; the sword is not his any "
        "more, taken back it is", (True, 8, 0, 1))
def _():
    ch = use(mech(6, "alpha_combat"), "alpha")
    ch = dispatch(ch, "catalog_add", kind="weapons", entry=WEAPONS["dagger"]).state
    n = len(ch.items)
    iid, cid = ch.items[-1].iid, card(ch, ALPHA)["head"]["id"]
    r = dispatch(ch, "creature_give", cid=cid, iid=iid).state
    b = card(r, ALPHA)
    back = dispatch(r, "creature_take", cid=cid, iid=b["head"]["things"][0][0]).state
    return b["head"]["gear"], b["attack"]["attacks"][1]["bonus"], len(r.items) - (n - 1), len(back.items) - (n - 1)


@S.case("alpha destroyed", "down: the press says when she is back; after the long rest she is whole again",
        ("creature_destroyed", 42, "allowed"))
def _():
    ch = use(mech(6, "alpha_fast"), "alpha")
    cid = card(ch, ALPHA)["head"]["id"]
    ch = dispatch(ch, "creature_damage", cid=cid, amount=100).state
    why = refused(ch, "alpha")
    ch = dispatch(ch, "long_rest").state
    return why, card(ch, ALPHA)["head"]["hp"], refused(ch, "alpha")


@S.case("alpha put away", "she is off, not deleted: called again she has the wounds she had; the call costs 1 fuel each time; a swarm put away "
        "stays too, its HP are its own", (False, 32, 14, (1, False)))
def _():
    ch = use(mech(6, "alpha_fast"), "alpha")
    cid = card(ch, ALPHA)["head"]["id"]
    ch = dispatch(ch, "creature_damage", cid=cid, amount=10).state
    ch = dispatch(ch, "creature_toggle_active", cid=cid).state
    off = card(ch, ALPHA)["head"]["active"]
    ch = use(ch, "alpha")
    sw = use(mech(6, "swarm_flash"), "swarm")
    sw = dispatch(sw, "creature_dismiss", cid=sw.creatures[0].cid).state
    return off, card(ch, ALPHA)["head"]["hp"], left(ch), (len(sw.creatures), sw.creatures[0].active if sw.creatures else None)


@S.case("undo in the middle", "a combat through the program: the suit, Alpha, two rounds; the undo of the last three gives the fuel, the "
        "actions and the round back; the line of the suit cancelled alone gives its fuel only", ((14, 3), (15, 1), 15))
def _():
    import tempfile
    from wp.app.session import Session
    tmp = tempfile.mkdtemp(prefix="wp_p89b_")
    s = Session(os.path.join(tmp, "characters"), os.path.join(tmp, "settings"))
    s.new("M", mech(6, "alpha_fast"))
    s.dispatch("start_combat")
    s.dispatch("use_active", fid="mekh_exo", aid="exo")
    lid = s.fight_lines()[-1].lid
    s.dispatch("use_active", fid="mekh_alpha", aid="alpha")
    s.dispatch("tick")
    s.dispatch("tick")
    now = left(s.character), s.character.combat_round
    s.fight_turn_line(lid)
    single = left(s.character)
    s.undo()
    for _i in range(3):
        s.undo()
    return now, (left(s.character), s.character.combat_round), single


@S.case("fuel of a combat", "written out by hand. Level 1 (3): suit 2, Alpha 1, round 5: 0, round 10: off. Level 3 (7): suit 6, Alpha 5, "
        "three drones 2, two dolls 0, round 5: off. Level 6 (16): 15, 14, 11, 9, round 5: 8, after six rounds 8 and on",
        (([2, 1, 0], False), ([6, 5, 2, 0], False), ([15, 14, 11, 9, 8], True)))
def _():
    out = []
    for lvl in (1, 3, 6):
        ch = dispatch(mech(lvl, "alpha_fast", "art_fire", "doll_control"), "start_combat").state
        said = []
        ch = use(ch, "exo")
        said.append(left(ch))
        ch = use(ch, "alpha")
        said.append(left(ch))
        if lvl > 1:
            for _i in range(3):
                ch = use(ch, "art")
            said.append(left(ch))
            ch = dispatch(ch, "catalog_add", kind="weapons", entry=WEAPONS["dagger"]).state
            ch = dispatch(ch, "catalog_add", kind="weapons", entry=WEAPONS["club"]).state
            for it in ch.items[-2:]:
                ch = use(ch, "doll", choice=it.iid, label=it.name)
            said.append(left(ch))
        ch = ticks(ch, 10 if lvl == 1 else 6)
        out.append((said + ([left(ch)] if lvl != 3 else []), on(ch)))
    return tuple(out)


@S.case("drones", "three drones are one card of three; level 6: Int 3 + 6 / 2 = 6 to hit; reloading spends one; not more than the level at once", (1, 3, 6, 2, 6))
def _():
    ch = mech(6, "art_fire")
    for _i in range(3):
        ch = use(ch, "art")
    b = card(ch, ART)
    i = next(i for i, a in enumerate(b["attack"]["attacks"]) if a["bursts"] or a["spends"])
    after = dispatch(ch, "creature_attack", cid=b["head"]["id"], attack=i).state
    if b["attack"]["attacks"][i]["bursts"]:
        after = dispatch(after, "creature_throw", cid=b["head"]["id"], what="damage", name="x", attack=i).state
    return len(ch.creatures), b["head"]["count"], b["attack"]["attacks"][0]["bonus"], card(after, ART)["head"]["count"], b["head"]["most"]


@S.case("doll", "level 6: HP 5 x 6, AC 11 + 6 / 2, two actions, BAB 3; its weapon is the owner's and comes back with it", (30, 14, 2, 3, 0, 1))
def _():
    ch = mech(6, "doll_haste")
    ch = dispatch(ch, "catalog_add", kind="weapons", entry=WEAPONS["dagger"]).state
    n = len(ch.items)
    ch = use(ch, "doll", choice=ch.items[-1].iid, label=ch.items[-1].name)
    b = card(ch, FIGHTER)
    back = dispatch(ch, "creature_dismiss", cid=b["head"]["id"]).state
    return b["head"]["hp_max"], b["defence"]["ac_cells"]["2"], b["head"]["actions_max"], b["attack"]["attacks"][0]["bonus"], \
        len(ch.items) - (n - 1), len(back.items) - (n - 1)


# ------------------------------------------------------------------ professionalism, rest
def craftsman(n):
    return k.packed(mech(6), *["mekhanik_prof_%d" % i for i in range(1, n + 1)])


@S.case("storage", "none without a professionalism; 3 for each; it fills the fuel; destroyed: gone for two long rests",
        (None, (3, 3), (3, 6), (4, 2), [(0, 0), (0, 0), (6, 6)]))
def _():
    ch = craftsman(2)
    none = next((p for p in mech(6).pools if p.pid == "mekh_storage"), None)
    full = dispatch(ch, "long_rest").state
    used = dispatch(fuel(full, 0), "pool_action", pid="mekh_storage", action="fill", n=2).state
    gone = dispatch(ch, "pool_action", pid="mekh_ruin", action="ruin", n=0).state
    rows = [k.pool(gone, "mekh_storage")]
    for _i in range(2):
        gone = dispatch(gone, "long_rest").state
        rows.append(k.pool(gone, "mekh_storage"))
    return none, k.pool(craftsman(1), "mekh_storage"), k.pool(ch, "mekh_storage"), (k.pool(used, "mekh_storage")[0], left(used)), rows


@S.case("factory", "a thing of the catalog, then a bonus of one's own in its place: always one", (["kinzhal"], [], "bonus", ""))
def _():
    from wp.app import prof_view as pv
    ch = dispatch(craftsman(1), "factory_choice", kind="weapons", entry=WEAPONS["dagger"]).state
    a = [i.iid for i in ch.items if "factory" in i.tags]
    ch = dispatch(ch, "factory_choice", name="bonus").state
    return a, [i.iid for i in ch.items if "factory" in i.tags], pv.factory_made(ch), pv.factory_made(craftsman(1))


@S.case("crafts", "every advanced craft +2 with two professionalisms, a simple one nothing", (2, 0))
def _():
    from wp.core import skills as sk
    from wp.model.character import Skill
    ch = craftsman(2)
    rows = tuple(Skill(n, "int", tier=t) for n, t in (("craft_1", sk.ADVANCED), ("craft_2", sk.NORMAL)))
    ch = replace(ch, skills=rows)
    bare = replace(ch, feats=tuple(f for f in ch.feats if f.fid != "mekh_factory"))
    return tuple(dv.skill_bonus(ch, s.name) - dv.skill_bonus(bare, s.name) for s in rows)


@S.case("refuel", "1 BP = a third of the maximum rounded up: 16 / 3 = 6; not in combat", (6, 1, "only_out_of_combat"))
def _():
    ch = replace(fuel(mech(6), 0), bp_current=2)
    r = dispatch(ch, "pool_action", pid=FUEL, action="refuel", n=0).state
    return left(r), ch.bp_current - r.bp_current, k.refused(dispatch(ch, "start_combat").state, "pool_action", pid=FUEL, action="refuel", n=0)


if __name__ == "__main__":
    sys.exit(S.run())
