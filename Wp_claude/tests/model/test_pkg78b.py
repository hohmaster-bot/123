"""Package 78 part B (weapon mastery): RULES/weapons.md "Training any group", "Ways of use", "Choosing the bonuses",
combat.md "Attack records". Numbers by hand from the rules. Run: python Wp_claude/tests/model/test_pkg78b.py"""
import os
import sys
import tempfile
from dataclasses import replace

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402
import class_kit as ck  # noqa: E402

from wp.app import attack_rows as ar  # noqa: E402
from wp.app import forms  # noqa: E402
from wp.app import mastery_data as md  # noqa: E402
from wp.app import purchase_forms as pf  # noqa: E402
from wp.app import purchases as pu  # noqa: E402
from wp.app.session import Session  # noqa: E402
from wp.commands import CommandError, dispatch  # noqa: E402
from wp.core import weapons as wpn  # noqa: E402
from wp.i18n import i18n  # noqa: E402
from wp.model import attack_view as av  # noqa: E402
from wp.model import factory  # noqa: E402
from wp.model import mastery as mst  # noqa: E402
from wp.model import records as rec  # noqa: E402
from wp.model.character import Item  # noqa: E402
from wp.storage import character_io as cio  # noqa: E402

S = Suite("test_pkg78b")
TMP = tempfile.mkdtemp(prefix="wp_p78b_")

GROUP3 = {"id": "blades", "name": "Blades", "scale": 3, "difficulty": 1, "parents": [], "basic": False}
SAWS = {"id": "saws", "name": "Saws", "scale": 2, "difficulty": 1, "parents": ["blades"], "basic": False}
AXES = {"id": "axes", "name": "Axes", "scale": 2, "difficulty": 1, "parents": [], "basic": False}
BASIC = {"id": "basic_simple", "name": "Basic", "scale": 3, "difficulty": 1, "parents": [], "basic": True}


def saw(**kw):
    base = dict(iid="saw", name="Nirgod", kind="weapon", groups=("saws", "axes"), in_hands=True, hands=1,
                required_level=4, damage_medium="1d8", damage_small="1d6")
    base.update(kw)
    return Item(**base)


def hero(*items, **kw):
    ch = factory.new_character()
    return replace(ch, items=ch.items + items, training=5000, **kw)


def buy(ch, entry, parents=(), name="buy_weapon_grade"):
    return dispatch(ch, name, wid=entry["id"], entry=dict(entry), parents=[dict(p) for p in parents])


def with_saws(ch, grades=0, basics=False):
    ch = dispatch(ch, "set_mastery", wid="saws", entry=dict(SAWS), parents=[dict(GROUP3)], grades=grades,
                  basics=basics).state
    return dispatch(ch, "set_mastery", wid="axes", entry=dict(AXES), grades=0).state


def hit(ch, weapon="saw"):
    return next(a for a in av.all_attacks(ch) if a.weapon == weapon)


def reason(fn):
    try:
        fn()
    except CommandError as e:
        return e.reason
    return ""


@S.case("penalty", "weapons.md: required 4: level 0 -> -4, 3 -> -4, 4 -> 0 (no -2 one level below)", (-4, -4, 0))
def _():
    return tuple(wpn.qualification_penalty(n, 4) for n in (0, 3, 4))


@S.case("unarmed-3", "weapons.md Q20: unarmed combat needs Skilled 4; at level 3 the attack is -4, at 4 it is 0", (-4, 0))
def _():
    ch = hero()
    rec_ = rec.default_unarmed()
    item = next(i for i in ch.items if i.iid == "unarmed")
    out = []
    for grades in (3, 4):
        c = dispatch(ch, "set_mastery", wid="unarmed_combat", grades=grades).state
        out.append(av.qualification(c, rec_, item))
    return tuple(out)


@S.case("buy-new-group", "a group not on the sheet: (30 + 5*0) * 1 * 2 = 60, level 1, its parent comes at level 0, one journal line",
        (60, 1, 0, 4940, 1))
def _():
    r = buy(hero(), SAWS, (GROUP3,))
    s = r.state
    return (r.info["cost"], mst.level(s, "saws"), mst.level(s, "blades"), s.training, len(s.log))


@S.case("basics-new-group", "basics of a scale 2 group not on the sheet: 100, level 4; the parent at 0", (100, 4, 0))
def _():
    r = buy(hero(), SAWS, (GROUP3,), "buy_combat_basics")
    return r.info["cost"], mst.level(r.state, "saws"), mst.level(r.state, "blades")


@S.case("buy-refused", "no entry given: no such weapon; Basic/simple cannot be trained", ("no_weapon", "group_basic_simple_cannot"))
def _():
    ch = hero()
    return (reason(lambda: dispatch(ch, "buy_weapon_grade", wid="saws")),
            reason(lambda: buy(ch, BASIC)))


@S.case("catalog-add", "Add puts the group at level 0 with its parent, free; again refused; Basic/simple refused",
        ((0, 0, 0), 5000, "group_already_sheet", "group_basic_simple_cannot"))
def _():
    ch = dispatch(hero(), "catalog_add", kind="weapon_groups", entry=dict(SAWS), parents=[dict(GROUP3)]).state
    return ((mst.level(ch, "saws"), mst.level(ch, "blades"), mst.node(ch, "saws").weapon.grades), ch.training,
            reason(lambda: dispatch(ch, "catalog_add", kind="weapon_groups", entry=dict(SAWS))),
            reason(lambda: dispatch(ch, "catalog_add", kind="weapon_groups", entry=dict(BASIC))))


@S.case("named", "weapons.md: basics of the sword 50, its variety 100, its group 150 -> the sword is at 4, not 12", (300, 4, 1, 1, "Nirgod"))
def _():
    ch = hero(saw(groups=("saws",)))
    start = ch.training
    ch = buy(ch, SAWS, (GROUP3,), "buy_combat_basics").state
    ch = buy(ch, GROUP3, (), "buy_combat_basics").state
    ch = dispatch(ch, "buy_combat_basics", wid="named:saw", parents=[dict(SAWS), dict(GROUP3)]).state
    n = mst.node(ch, "named:saw")
    return (start - ch.training, mst.level(ch, "named:saw"), n.weapon.scale, n.weapon.difficulty, n.title)


@S.case("named-item-gone", "the node stays when the item goes; its title is the stored one", (True, "Nirgod", 4))
def _():
    ch = hero(saw(groups=("saws",)))
    ch = dispatch(ch, "buy_combat_basics", wid="named:saw", parents=[dict(SAWS)]).state
    ch = dispatch(ch, "remove_item", iid="saw").state
    return mst.node(ch, "named:saw") is not None, mst.stored_title(ch, "named:saw"), mst.level(ch, "named:saw")


@S.case("auto-way", "the way with the highest level, a tie = the first; the player can set another, and back to automatic",
        (("saws", "saws", "axes", "saws"), (-4, 0, -4, 0), (0, 1, 1, 0)))
def _():
    ch = with_saws(hero(saw()))
    ways, hits, records = [mst.auto_way(ch, ch.item("saw"))], [], [len([r for r in ch.attacks if r.item == "saw"])]
    hits.append(av.qualification(ch, rec.default_record(ch, ch.item("saw")), ch.item("saw")))
    ch = dispatch(ch, "buy_combat_basics", wid="saws").state           # saws 4, axes 0
    ways.append(mst.auto_way(ch, ch.item("saw")))
    hits.append(av.qualification(ch, rec.default_record(ch, ch.item("saw")), ch.item("saw")))
    ch = dispatch(ch, "set_weapon_use", iid="saw", way="axes").state
    r = rec.main_record(ch, "saw")
    ways.append(r.group)
    records.append(len([x for x in ch.attacks if x.item == "saw"]))
    hits.append(av.qualification(ch, r, ch.item("saw")))
    keep = ch
    ch = dispatch(ch, "set_weapon_use", iid="saw", way="").state       # a record that holds only the way is removed
    ways.append(mst.auto_way(ch, ch.item("saw")))
    records.append(len([x for x in keep.attacks if x.item == "saw"]))
    records.append(len([x for x in ch.attacks if x.item == "saw"]))
    hits.append(av.qualification(ch, rec.default_record(ch, ch.item("saw")), ch.item("saw")))
    return tuple(ways), tuple(hits), tuple(records[:4])


@S.case("use-keeps-record", "automatic on a record with other settings keeps the record and sets the automatic group",
        ("saws", "dex", 1))
def _():
    ch = with_saws(hero(saw()), basics=True)
    ch = dispatch(ch, "add_attack", iid="saw", group="axes", stat="dex").state
    ch = dispatch(ch, "set_weapon_use", iid="saw", way="").state
    r = rec.main_record(ch, "saw")
    return r.group, r.stat, len([x for x in ch.attacks if x.item == "saw"])


@S.case("use-refused", "a way the weapon has not is refused", "not_way")
def _():
    return reason(lambda: dispatch(with_saws(hero(saw())), "set_weapon_use", iid="saw", way="blades"))


@S.case("use-field", "the field 'use as' is in the item forms only for a weapon with two or more ways", (True, False, True, False))
def _():
    s = Session(os.path.join(TMP, "f", "characters"), os.path.join(TMP, "f", "settings"))
    s.new("Hero", with_saws(hero(saw(), saw(iid="one", name="One", groups=("saws",), in_hands=False))))
    has = lambda form, iid: any(f.key == "use_way" for f in forms.fields(s, form, iid))
    return has("items", "saw"), has("items", "one"), has("items_use", "saw"), has("items_use", "one")


@S.case("auto-second", "the second way is used when its level is higher: a group, then the named weapon",
        ("axes", "named:saw", (0, 0)))
def _():
    ch = dispatch(with_saws(hero(saw())), "set_mastery", wid="axes", grades=6).state
    first = mst.auto_way(ch, ch.item("saw"))
    hits = [av.qualification(ch, rec.default_record(ch, ch.item("saw")), ch.item("saw"))]
    ch = dispatch(ch, "set_mastery", wid="named:saw", grades=8, parents=[dict(SAWS), dict(GROUP3)]).state
    hits.append(av.qualification(ch, rec.default_record(ch, ch.item("saw")), ch.item("saw")))
    return first, mst.auto_way(ch, ch.item("saw")), tuple(hits)


@S.case("parents-kept", "a new group brings its parent to the sheet; a level lowered drops the bonus picks it does not open",
        (True, (5, 6), ()))
def _():
    ch = buy(hero(), SAWS, (GROUP3,)).state
    came = mst.node(ch, "blades") is not None
    ch = with_saws(hero(saw()), grades=7)
    for slot, bonus in ((5, "attack_1"), (6, "crit_1")):
        ch = dispatch(ch, "set_mastery_pick", wid="saws", slot=slot, bonus=bonus).state
    had = tuple(p.slot for p in mst.node(ch, "saws").picks)
    ch = dispatch(ch, "set_mastery", wid="saws", grades=0).state
    return came, had, mst.node(ch, "saws").picks


@S.case("picks", "level 7, attack +1, crit +1, parry +1: the attack of the group +1, crit one wider, parry +1", ((1, 1, 1), ""))
def _():
    ch = with_saws(hero(saw(crit_range=19)), grades=7)
    before = hit(ch)
    for slot, bonus in ((5, "attack_1"), (6, "crit_1"), (7, "parry_1")):
        ch = dispatch(ch, "set_mastery_pick", wid="saws", slot=slot, bonus=bonus).state
    after = hit(ch)
    return (after.to_hit - before.to_hit, before.crit_range - after.crit_range, after.parry - before.parry), ""


@S.case("picks-refused", "an expert pick before three specialist ones; the same specialist bonus twice below level 8; a level too low",
        ("pick_specialist_first", "pick_repeat", "pick_slot_level"))
def _():
    ch = with_saws(hero(saw()), grades=8)
    one = reason(lambda: dispatch(ch, "set_mastery_pick", wid="saws", slot=8, bonus="damage_3"))
    two = dispatch(ch, "set_mastery_pick", wid="saws", slot=5, bonus="attack_1").state
    two = reason(lambda: dispatch(two, "set_mastery_pick", wid="saws", slot=6, bonus="attack_1"))
    low = with_saws(hero(saw()), grades=5)
    return one, two, reason(lambda: dispatch(low, "set_mastery_pick", wid="saws", slot=6, bonus="attack_1"))


@S.case("picks-editor", "a free slot is filled in play, a filled one changes only in the editor mode",
        (True, "editor_mode_needed", True, ""))
def _():
    s = Session(os.path.join(TMP, "p", "characters"), os.path.join(TMP, "p", "settings"))
    s.new("Hero", with_saws(hero(saw()), grades=6))
    a = s.dispatch("set_mastery_pick", wid="saws", slot=5, bonus="attack_1").ok
    b = s.dispatch("set_mastery_pick", wid="saws", slot=5, bonus="crit_1").reason
    s.set_editor_mode(True)
    c = s.dispatch("set_mastery_pick", wid="saws", slot=5, bonus="").ok
    return a, b, c, "".join(p.bonus for p in mst.node(s.character, "saws").picks)


@S.case("sheet-editor", "the sheet editor sets a level for free and takes a group off; outside the editor mode refused",
        ("editor_mode_needed", 6, 5000, True))
def _():
    s = Session(os.path.join(TMP, "e", "characters"), os.path.join(TMP, "e", "settings"))
    s.new("Hero", hero(saw()))
    out = s.dispatch("set_mastery", **dict(md.node_params(s, "contact"), grades=6)).reason
    s.set_editor_mode(True)
    s.dispatch("set_mastery", **dict(md.node_params(s, "contact"), grades=6))
    level, training = mst.level(s.character, "contact"), s.character.training
    s.dispatch("remove_mastery", wid="contact")
    return out, level, training, mst.node(s.character, "contact") is None


@S.case("remind", "a grade that opens a slot reminds to choose a bonus; a grade below 5 does not", (0, 1, "Saws"))
def _():
    ch = with_saws(hero(saw()), grades=3)
    r = dispatch(ch, "buy_weapon_grade", wid="saws")
    r2 = dispatch(r.state, "buy_weapon_grade", wid="saws")
    return len(r.info.get("reminders", ())), len(r2.info.get("reminders", ())), r2.info["reminders"][0][1][0]


def _own_catalog(s):
    for e in (dict(SAWS, parents=[]), AXES):
        res = s.catalog_command("weapon_groups", "catalog_add_entry", fields={k: v for k, v in e.items() if k != "id"})
        assert res.ok, (res.reason, res.params)


@S.case("training-own-group", "Training buys a group of the own catalog that is not on the sheet (60); the choice says not trained",
        (True, True, 4940, 1, True))
def _():
    s = Session(os.path.join(TMP, "t", "characters"), os.path.join(TMP, "t", "settings"))
    _own_catalog(s)
    s.new("Hero", hero())
    wid = next(w for w, t in pu.choices(s, "buy_weapon_grade") if "Saws" in t)
    untrained = dict(pu.choices(s, "buy_weapon_grade"))[wid] != md.group_name(s, wid)
    price = pu.offer(s, "buy_weapon_grade", wid)[0] == 60
    pu.buy(s, "buy_weapon_grade", wid)
    return untrained, price, s.character.training, mst.level(s.character, wid), dict(
        pu.choices(s, "buy_weapon_grade"))[wid] == md.group_name(s, wid)


@S.case("training-catalog", "the catalog training 'weapon grade' buys through the same command", (True, 1))
def _():
    s = Session(os.path.join(TMP, "c", "characters"), os.path.join(TMP, "c", "settings"))
    _own_catalog(s)
    s.new("Hero", hero())
    wid = next(w for w, t in pu.choices(s, "buy_weapon_grade") if "Axes" in t)
    plan = pf.plan(s, pf.CATALOG + "tr_weapon_grade", {"wid": wid})
    cmd, params = plan[0]
    return s.dispatch(cmd, **params).ok, mst.level(s.character, wid)


@S.case("names", "no id is shown: a group without a catalog entry by its stored title, without one 'unknown'", (True, True))
def _():
    s = Session(os.path.join(TMP, "n", "characters"), os.path.join(TMP, "n", "settings"))
    s.new("Hero", with_saws(hero(saw())))

    a = md.group_name(s, "saws") == "Saws"
    return a, md.group_name(s, "nothing") == i18n.t("mastery.unknown_group", s.setting("language"))


@S.case("row", "the attack row names the way when the weapon has two, and says it is not qualified", ("Saws", True))
def _():
    s = Session(os.path.join(TMP, "r", "characters"), os.path.join(TMP, "r", "settings"))
    s.new("Hero", with_saws(hero(saw())))
    r = next(x for x in ar.rows(s) if x["kind"] == "attack" and x["weapon"] == "saw")
    return r["way"], r["unqualified"]


@S.case("saved", "nodes, picks and the named weapon are saved and loaded", True)
def _():
    ch = with_saws(hero(saw()), grades=7)
    ch = dispatch(ch, "set_mastery_pick", wid="saws", slot=5, bonus="attack_1").state
    ch = dispatch(ch, "buy_weapon_grade", wid="named:saw").state
    return cio.loads(cio.dumps(ch)) == ch


if __name__ == "__main__":
    sys.exit(S.run())
