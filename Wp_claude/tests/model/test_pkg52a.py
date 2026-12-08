"""Package 52 (core): the containers really work (owner: "the base and the inventory must REALLY work").
- move_item: bag / unload (Razgruzka) / base; the base is not carried (RULES/gear.md "Base contents": no weight, base
  slots), over the slots = the warning base_over, never refused; the unload is carried, base 10 L ("Belt (unload)":
  "Consumables slots (potions, scrolls). Base 10 L."), effects pouch_capacity add; over = pouch_over, a
  non-consumable = pouch_not_consumable (warnings only);
- a base buff gives its bonus only at the base (owner "Strong": +2 Str); removing it removes the bonus;
- the doll: a wrong slot warns (wrong_slot) and the item goes in; one item per slot (swap takes the old one off);
  unequip removes the item bonus (D-SRC2);
- requirements (owner Part 2): unticked requirements and a missing qualification warn on equip, never block; the
  qualification is a catalog training (Add free, Buy refused: no price yet, Q385);
- the tower: "zanyato X iz Y" (tower items tagged tower, the class number tower_slots: professionalism 2 -> 4, Q339);
- own items and own abilities (permanent / on-off status / active with the hover number); save and reload; undo.
Numbers by hand: sword 20 L; potions 3 x 2 L = 6 L; rope 5 L; Str 10 + 2 = 12; level 1 "2 * level" = 2.
Run: python Wp_claude/tests/model/test_pkg52a.py"""
import os
import sys
import tempfile
from dataclasses import replace

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402
import class_kit as ck  # noqa: E402

from wp.app.session import Session  # noqa: E402
from wp.catalog import store as cs  # noqa: E402
from wp.commands import CommandError, dispatch  # noqa: E402
from wp.core.effects import Effect  # noqa: E402
from wp.model import actives  # noqa: E402
from wp.model import derived_view as dv  # noqa: E402
from wp.model import gear_view as gv  # noqa: E402
from wp.model import load_view as lv  # noqa: E402
from wp.model import sheet_numbers as sn  # noqa: E402
from wp.model.character import Character, Item  # noqa: E402
from wp.storage import character_io as cio  # noqa: E402

S = Suite("test_pkg52a")
ITEMS = {e["id"]: e for e in cs.load_shipped("items").entries}
QUAL = {e["id"]: e for e in cs.load_shipped("trainings", "qualifications").entries} \
    if "qualifications" in getattr(cs, "SHIPPED_FILES", ()) else None


def hero(*items):
    return Character(training=2000, items=tuple(items))


SWORD = Item("sword", "\u041c\u0435\u0447", kind="weapon", weight_l=20, hands=1)
POTION = Item("potion", "\u0417\u0435\u043b\u044c\u0435", weight_l=2, quantity=3, consumable=True)
ROPE = Item("rope", "\u0412\u0435\u0440\u0451\u0432\u043a\u0430", weight_l=5)


def run(ch, cmd, **kw):
    r = dispatch(ch, cmd, **kw)
    return r.state, tuple(r.info.get("warnings", ()))


def _move_base():
    ch = hero(SWORD)
    w0 = lv.carried_weight_l(ch)
    at_base, warn = run(ch, "move_item", iid="sword", place="base")
    back, _ = run(at_base, "move_item", iid="sword", place="bag")
    return (w0, lv.carried_weight_l(at_base), sn.base_view(at_base), warn, lv.carried_weight_l(back),
            gv.place(back.item("sword")))


# sword 20 L carried; at the base 0 L, 1 of 5 slots, no warning; back in the bag 20 L
S.case("move-base", "the base is not carried and takes 1 slot; back to the bag", (20, 0, (1, 5, False), (), 20, "bag"))(
    _move_base)


def _base_over():
    ch = hero(*[Item("b%d" % i, "B%d" % i) for i in range(6)])
    warn = ()
    for i in range(6):
        ch, warn = run(ch, "move_item", iid="b%d" % i, place="base")
    return sn.base_view(ch), warn


# 6 items of 1 slot on a base of 5: 6 of 5, over, the last move warns (not refused)
S.case("base-over", "over the base slots: a warning, never a block", ((6, 5, True), ("base_over",)))(_base_over)


def _pouch():
    ch = hero(POTION, ROPE)
    ch, w1 = run(ch, "move_item", iid="potion", place="pouch")
    v1 = gv.pouch_view(ch)
    weight = lv.carried_weight_l(ch)
    ch, w2 = run(ch, "move_item", iid="rope", place="pouch")
    return v1, w1, weight, gv.pouch_view(ch), w2


# potions 3 x 2 = 6 L of 10; still carried (weight 6 + rope 5 = 11); the rope: 11 of 10, two warnings
S.case("pouch", "the unload: 10 L, carried, warnings over / non-consumable",
       ((6, 10, False), (), 11, (11, 10, True), ("pouch_over", "pouch_not_consumable")))(_pouch)


def _pouch_capacity():
    belt = Item("belt", "\u041f\u043e\u044f\u0441", slot="belt", effects_off=(Effect("pouch_capacity", 5),))
    ch = run(hero(belt), "equip_item", iid="belt")[0]
    return gv.pouch_capacity(hero(belt)), gv.pouch_capacity(ch)


# an effect pouch_capacity +5 of a worn belt: 10 -> 15 (in the bag: 10)
S.case("pouch-capacity", "effects pouch_capacity add to the 10 L", (10, 15))(_pouch_capacity)


def _base_buff():
    ch, _ = run(hero(), "add_own_item", name="\u0421\u0438\u043b\u044c\u043d\u044b\u0439", kind="base")
    iid = ch.items[0].iid
    ch = dispatch(ch, "edit_entry", collection="items", oid=iid, effects_off=(Effect("stat:str", 2),),
                  base_slot_cost=10).state
    at_base = dv.ability_current(ch, "str")
    moved, _ = run(ch, "move_item", iid=iid, place="bag")
    gone = dispatch(ch, "remove_item", iid=iid).state
    it = ch.items[0]
    return (it.base_buff, it.carried, it.source, at_base, sn.base_view(ch), dv.ability_current(moved, "str"),
            dv.ability_current(gone, "str"))


# owner "Strong": 10 slots, +2 Str while at the base (12, 10 of 5 over); taken away or removed -> 10
S.case("base-buff", "a base item by hand: base buff, +2 Str at the base only",
       (True, False, "own", 12, (10, 5, True), 10, 10))(_base_buff)


def _wrong_slot():
    ring = Item("ring", "\u041a\u043e\u043b\u044c\u0446\u043e", slot="fingers", effects_off=(Effect("stat:dex", 2),))
    ch, warn = run(hero(ring), "equip_to_slot", iid="ring", slot="neck")
    off = dispatch(ch, "unequip_slot", slot="neck").state
    return warn, ch.item("ring").slot, ch.item("ring").equipped, dv.ability_current(ch, "dex"), \
        dv.ability_current(off, "dex")


# a ring put on the neck: allowed with the warning; worn: Dex 12; taken off: 10 (the bonus goes with the item)
S.case("doll-wrong-slot", "a wrong slot warns, never blocks; unequip removes the bonus",
       (("wrong_slot",), "neck", True, 12, 10))(_wrong_slot)


def _one_per_slot():
    a, b = Item("a", "A", slot="fingers"), Item("b", "B", slot="fingers")
    ch = run(hero(a, b), "equip_to_slot", iid="a", slot="fingers")[0]
    ch = run(ch, "equip_to_slot", iid="b", slot="fingers", swap=True)[0]
    return ch.item("a").equipped, ch.item("b").equipped, gv.place(ch.item("a"))


S.case("doll-one-per-slot", "one item per slot: the old one goes to the bag", (False, True, "bag"))(_one_per_slot)


def _from_base_to_doll():
    ring = Item("ring", "\u041a\u043e\u043b\u044c\u0446\u043e", slot="fingers", carried=False)
    ch = run(hero(ring), "equip_item", iid="ring")[0]
    return gv.place(ch.item("ring")), ch.item("ring").carried


S.case("base-to-doll", "putting on an item from the base brings it along", ("doll", True))(_from_base_to_doll)


def _requirements():
    it = Item("staff", "\u041f\u043e\u0441\u043e\u0445", slot="", hands=2, requirements="\u0418\u043d\u0442\u0435\u043b\u043b\u0435\u043a\u0442 13", needs_qualification="\u041f\u043e\u0441\u043e\u0445\u0438")
    ch = hero(it)
    marks0 = gv.requirement_marks(ch, it)
    held, warn = run(ch, "equip_hands", iid="staff")
    ticked = dispatch(ch, "set_requirements_met", iid="staff", on=True).state
    qual = replace(ticked, trainings=())
    from wp.model.training_taken import TrainingTaken
    owns = replace(ticked, trainings=(TrainingTaken("posohi", "\u041f\u043e\u0441\u043e\u0445\u0438", 1),))
    return (marks0, held.item("staff").in_hands, warn, gv.requirement_marks(qual, qual.item("staff")),
            run(owns, "equip_hands", iid="staff")[1])


# unticked + no qualification: both marks, held anyway with two warnings; ticked: only the qualification; owned: none
S.case("requirements", "requirements and qualification warn, never block",
       ((True, True), True, ("requirements_unmet", "qualification_missing"), (False, True), ()))(_requirements)


def _qualification_entry():
    entry = next(e for e, _l in cs.merged(cs.load_kind("trainings")) if e["id"] == "qualification_sample") \
        if hasattr(cs, "load_kind") else None
    return entry


def _qualification():
    s = Session(tempfile.mkdtemp(), tempfile.mkdtemp())
    it = Item("x", "X", needs_qualification="\u041a\u0432\u0430\u043b\u0438\u0444\u0438\u043a\u0430\u0446\u0438\u044f (\u043e\u0431\u0440\u0430\u0437\u0435\u0446)")
    s.new("Q", hero(it))
    from wp.app import ui_data
    p = ui_data.take_params(s, "trainings", "qualification_sample")
    buy = s.dispatch("catalog_buy", **p)
    direct = s.dispatch("buy_training", training=p["entry"]).reason      # the Training tab Buy: refused too
    missing0 = gv.requirement_marks(s.character, s.character.item("x"))[1]
    add = s.dispatch("catalog_add", **p)
    row = next(r for r in s.view("trainings") if r[0] == "qualification_sample")
    return (p["entry"].get("price"), buy.ok, buy.reason, direct, missing0, add.ok,
            gv.requirement_marks(s.character, s.character.item("x"))[1], row[3])


# the qualification is a catalog training with an EMPTY price: Buy refused (no_price), Add (free) gives it
S.case("qualification", "a named qualification: price empty, Buy refused, Add owns it, the warning goes",
       ("", False, "no_price", "no_price", True, True, False, ""))(_qualification)


def _tower():
    ch = ck.at(ck.pack(ck.hero(stats={"int": 16}), "volshebnik_1").state, professionalism=2)
    ch = ck.taken(ch, "volsh_tower")
    lab = dispatch(ch, "catalog_add", kind="items", entry=ITEMS["volsh_tower_lab"]).state
    own, _ = run(lab, "add_own_item", name="\u0421\u0435\u043a\u0440\u0435\u0442", kind="base", tower=True)
    own = dispatch(own, "edit_entry", collection="items", oid=own.items[-1].iid, base_slot_cost=4).state
    return gv.tower_view(ch), gv.tower_view(lab), gv.tower_view(own), lab.items[-1].tags


# owner Q339: professionalism 2 -> 4 tower slots; the Lab (1) -> 1 of 4; + an own tower item of 4 -> 5 of 4, over
S.case("tower", "the tower: 0 of 4, Lab 1 of 4, + own 4 -> 5 of 4 over",
       ((0, 4, False), (1, 4, False), (5, 4, True), ("tower",)))(_tower)


def _own_abilities():
    ch = hero()
    ch = dispatch(ch, "add_own_ability", title="\u0421\u0442\u043e\u0439\u043a\u043e\u0441\u0442\u044c \u043a\u0430\u043c\u043d\u044f", mode="permanent").state
    ch = dispatch(ch, "add_own_ability", title="\u042f\u0440\u043e\u0441\u0442\u044c", mode="toggle", text="+2 \u043a \u0430\u0442\u0430\u043a\u0435 \u0432 \u044f\u0440\u043e\u0441\u0442\u0438").state
    ch = dispatch(ch, "add_own_ability", title="\u0423\u0434\u0430\u0440", mode="active", charges_max=2, recharge="short_rest",
                  number_name="\u0423\u0440\u043e\u043d", number_formula="2 * level").state
    rage = next(f for f in ch.feats if f.title == "\u042f\u0440\u043e\u0441\u0442\u044c")
    status = next(s for s in ch.statuses if s.name == "\u042f\u0440\u043e\u0441\u0442\u044c")
    row = next(r for r in actives.rows(ch) if r[2] == "\u0423\u0434\u0430\u0440")
    used = dispatch(ch, "use_active", fid=row[0], aid=row[1]).state
    bad = None
    try:
        dispatch(ch, "add_own_ability", title="X", mode="active", number_formula="2 *")
    except CommandError as e:
        bad = e.reason
    return ([f.source for f in ch.feats], rage.brought == ("statuses:" + status.sid,), status.active,
            row[4]["numbers"], row[4]["charges"], actives.rows(used)[0][4]["charges"], bad)


# level 1: "2 * level" = 2; charges 2 -> 1 after one press; the toggle status starts off
S.case("own-abilities", "own abilities: permanent / on-off status / active with charges and the hover number",
       (["own", "own", "own"], True, False, (("\u0423\u0440\u043e\u043d", 2),), (2, 2), (1, 2), "bad_effect_formula"))(_own_abilities)


def _save_reload():
    it = Item("x", "X", text="\u041e\u043f\u0438\u0441\u0430\u043d\u0438\u0435", requirements="\u0421\u0438\u043b\u0430 13", requirements_met=True, needs_qualification="Q",
              pouch=True, tags=("tower",))
    ch = hero(it, replace(SWORD, carried=False))
    ch = dispatch(ch, "add_own_ability", title="\u0423\u0434\u0430\u0440", mode="active", charges_max=1, number_formula="level").state
    path = os.path.join(tempfile.mkdtemp(), "c.json")
    cio.save(ch, path)
    back = cio.load(path)
    x = back.item("x")
    return ((x.text, x.requirements, x.requirements_met, x.needs_qualification, x.pouch, x.tags),
            back.item("sword").carried, back.feats == ch.feats, gv.place(x))


S.case("save-reload", "the new fields and an own active survive save / load",
       (("\u041e\u043f\u0438\u0441\u0430\u043d\u0438\u0435", "\u0421\u0438\u043b\u0430 13", True, "Q", True, ("tower",)), False, True, "pouch"))(_save_reload)


def _undo():
    s = Session(tempfile.mkdtemp(), tempfile.mkdtemp())
    s.new("U", hero(SWORD))
    s.dispatch("move_item", iid="sword", place="base")
    after = gv.place(s.character.item("sword"))
    s.undo()
    return after, gv.place(s.character.item("sword"))


S.case("undo", "move_item is one undo step", ("base", "bag"))(_undo)


def _refusals():
    out = []
    for kw in ({"iid": "nope", "place": "base"}, {"iid": "sword", "place": "moon"}, {"iid": "sword", "place": "bag"}):
        try:
            dispatch(hero(SWORD), "move_item", **kw)
            out.append("ok")
        except CommandError as e:
            out.append(e.reason)
    return out


S.case("refusals", "impossible moves only: no item, no place, already there",
       ["no_such_item", "unknown_place", "already_there"])(_refusals)

if __name__ == "__main__":
    sys.exit(S.run())
