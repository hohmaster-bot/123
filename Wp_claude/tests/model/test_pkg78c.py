"""Package 78 part C (sharing of items): owner "vstavit' v katalog tekst i on sozdayot ... predmet".
C1: item -> catalog entry -> code -> import -> take gives the same Item except the state of the character.
C2 linked own entries travel; C5 a code of a stranger is refused in words. Run: python Wp_claude/tests/model/test_pkg78c.py"""
import os
import sys
import tempfile
from types import SimpleNamespace
from dataclasses import replace

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402

from wp.app import catalog_files as cf  # noqa: E402
from wp.app import sharing  # noqa: E402
from wp.app import ui_data  # noqa: E402
from wp.i18n import i18n  # noqa: E402
from wp.app.session import Session  # noqa: E402
from wp.catalog import armor_catalog as acat  # noqa: E402
from wp.catalog import convert  # noqa: E402
from wp.catalog import item_fields as itf  # noqa: E402
from wp.catalog import store as cs  # noqa: E402
from wp.catalog import weapons_catalog as wcat  # noqa: E402
from wp.commands import dispatch  # noqa: E402
from wp.core.effects import Effect, OneShot, Status  # noqa: E402
from wp.core.natural import NaturalAttack  # noqa: E402
from wp.core.rerolls import Reroll  # noqa: E402
from wp.core.resource_types import PoolAction, PoolGrant  # noqa: E402
from wp.core.triggers import Trigger  # noqa: E402
from wp.model import factory  # noqa: E402
from wp.model.character import Item, Usage  # noqa: E402
from wp.model.class_types import QualificationAbility, SpellDamage  # noqa: E402

S = Suite("test_pkg78c")
TMP = tempfile.mkdtemp(prefix="wp_p78c_")
_N = [0]


def session():
    """A session with an empty user folder (a new player)."""
    _N[0] += 1
    root = os.path.join(TMP, "player%d" % _N[0])
    s = Session(os.path.join(root, "characters"), os.path.join(root, "user"))
    return s


def levels(s):
    return wcat.qualification_levels(s.catalog("weapons"))


def shapes():
    """One item of every shape of the package text."""
    return {
        "plain": Item("a", "Rope", weight_l=2.5, text="50 ft", price_sp=10.5),
        "consumable": Item("b", "Tonic", consumable=True, quantity=5, delete_when_empty=True, pouch=True,
                           on_use=(OneShot("hp", 2, "1d8"), OneShot("temp_hp", 3)), aftermath_rule="rounds",
                           aftermath_n=3, aftermath_ask=True),
        "charges": Item("c", "Wand", usage=Usage(5, 2, "long_rest", 3, 1), activation_day=2, activation_decade=4),
        "immaterial": Item("d", "Blessing", base_buff=True, carried=False, base_slot_cost=3,
                           effects_off=(Effect("ac", 2, "deflection"),),
                           effects_on=(Effect("skill:all", "level / 2", "competence", note="note"),)),
        "weapon": Item("e", "Saw sword", kind="weapon", groups=("saws",), hands=1, required_level=4,
                       damage_small="1d6", damage_medium="1d8", crit_range=19, keen=True, dmg_type="S",
                       damage_parts=(SpellDamage(dice_count="1", die_size=6, damage_type="fire"),), enchant=1,
                       masterwork=True, weight_l=4, hp=20, durability=10, hp_current=3, in_hands=True),
        "weapon_no_group": Item("f", "Stick", kind="weapon", damage_medium="1d4", attack_kind="thrown", range_ft=20),
        "armor": Item("g", "Scale", armor=6, armor_type="medium", slot="armor", max_dex=2, skill_penalty=-4,
                      hp=20, durability=10, weight_l=30, enchant=2, speed_penalty_ft=10, spell_failure_pct=25,
                      spell_penalty_mana=1, touch_bonus=1, equipped=True, brand="Smith"),
        "armor_no_slot": Item("h", "Loose plate", armor=8, armor_type="heavy", durable=False),
        "shield": Item("i", "Kite", kind="shield", shield=2, shield_type="heavy", hands=1, max_dex=None,
                       skill_penalty=-2, weight_l=10, durable=True),
        "odd_shield": Item("j", "Odd", kind="shield", shield=1),
        "bracers": Item("k", "Bracers", armor=2, slot="arms"),
        "rich": Item("l", "Talisman", kind="misc", natural=1, qualification_n=3, qualification_bought=2,
                     tags=("trophy",), condition_tag="combat_only", ilvl=5, requirements="Wis 13",
                     requirements_met=True, wkind="", finesse=True, variable=("damage",), damage_text="Vary.",
                     pools=(PoolGrant("ki", "Ki", "level", "1", "long_rest",
                                      actions=(PoolAction("use", "Use", kind="spend", amount=2),)),),
                     natural_attacks=(NaturalAttack("tail", "Tail", "1d6", damage_mult=0.5, iterative_step=-4),),
                     rerolls=(Reroll("luck", "Luck", 3, 1, "long_rest"),),
                     triggers=(Trigger("t1", "combat_start", "remember", "", "", 0, {"a": 1}),),
                     qualification_abilities=(QualificationAbility("q1", "sharper", (Effect("damage", 1),), 2),)),
        "unarmed_like": Item("m", "Fist", kind="weapon", wkind="unarmed_combat", groups=("contact",), damage_medium="1d3"),
    }


def shipped(s):
    """Every shipped item, weapon and armor as the item a take gives."""
    out = []
    for e, _l in cs.merged(s.catalog("items")):
        out.append(("items:" + e["id"], convert.item_from_entry(e, "x")))
    cat = wcat.load_default()
    out += [("weapons:" + w.wid, wcat.make_item(cat, w.wid, "x")) for w in cat.weapons]
    for st in acat.load_sets().values():
        out += [("armor:" + r.aid, acat.make_item(r, "x")) for r in st.rows]
    return out


def travel(item):
    """item of player 1 -> entry -> code -> player 2 pastes and takes it -> (the item of player 2, the entry kind)."""
    one, two = session(), session()
    kind, entry = convert.entry_from_item(item, levels(one))
    r = one.catalog_command(kind, "catalog_add_entry", fields=dict(entry), path="")
    assert r.ok, (r.reason, r.params)
    code = cf.entry_code(one, kind, r.info["id"])
    got = cf.import_code(two, code)
    assert got.ok, (got.reason, got.params)
    found = next(e for e, _l in cs.merged(two.catalog(kind)) if e["id"] == got.info["id"])
    ch = dispatch(factory.new_character(), "catalog_add", kind=kind, entry=dict(found), levels=levels(two)).state
    return ch.items[-1], kind


def differences(item):
    other, _kind = travel(item)
    return itf.same(item, other)


@S.case("shapes", "package 78 C1: every shape of item comes back the same except the state (package 80: a weapon without "
        "a group comes back as a simple one, which is what it is)", {"weapon_no_group": ("groups",)})
def _():
    out = {}
    for name, item in shapes().items():
        bad = differences(item)
        if bad:
            out[name] = bad
    return out


@S.case("kinds", "package 78 C1: weapons (groups or weapon), armor_shields (armor or a shield), else items",
        ("items", "weapons", "weapons", "armor_shields", "armor_shields", "items", "items"))
def _():
    sh = shapes()
    return tuple(convert.item_entry_kind(sh[n]) for n in
                 ("plain", "weapon", "weapon_no_group", "armor", "shield", "odd_shield", "bracers"))


@S.case("shipped", "package 78 C1: every shipped item, weapon and armor comes back the same", ({}, True))
def _():
    s = session()
    rows = shipped(s)
    out = {}
    for name, item in rows:
        bad = differences(item)
        if bad:
            out[name] = bad
    return out, len(rows) >= 40


@S.case("state", "package 78 C1: current charges, rerolls left, HP, worn, qualified and the source do not travel",
        (5, 3, None, False, False, 0, False, 3, 0))
def _():
    sh = shapes()
    wand, rich = travel(sh["charges"])[0], travel(sh["rich"])[0]
    saw, plate = travel(sh["weapon"])[0], travel(sh["armor"])[0]
    return (wand.usage.charges_current, rich.rerolls[0].charges_current, saw.hp_current, saw.in_hands, plate.equipped,
            rich.qualification_bought, rich.requirements_met, rich.qualification_n, wand.usage.cooldown_current)


def add(s, kind, **fields):
    r = s.catalog_command(kind, "catalog_add_entry", fields=fields, path="")
    assert r.ok, (r.reason, r.params)
    return r.info["id"]


def own(s, kind):
    return [dict(e) for e, layer in cs.merged(s.catalog(kind)) if layer != cs.SHIPPED]


def maker():
    """Player 1: the saw-sword of the owner - an own group with an own parent group, a status of use of the sheet,
    a damage part; all made through the commands a form runs."""
    s = session()
    s.new("maker")
    parent = add(s, "weapon_groups", name="Blades of mine", scale=3, difficulty=1)
    group = add(s, "weapon_groups", name="Saws", scale=2, difficulty=1, parents=[parent, "contact"])
    assert s.dispatch("add_status", status=Status("Saw rage", sid="saw_rage", duration="ticks", aftermath="",
                                                  effects=(Effect("attack", 2, "morale"),)), ticks=3).ok
    assert s.dispatch("add_entry", collection="items", record=Item(
        "saw", "Saw sword", kind="weapon", groups=(group,), hands=1, damage_medium="1d8", damage_small="1d6",
        damage_parts=(SpellDamage(dice_count="1", die_size=6, damage_type="fire"),), consumable=True, quantity=2,
        on_use_status="saw_rage", source="own")).ok
    return s, group, parent


def pasted(code, s=None):
    s = s or session()
    if s.character is None:
        s.new("taker")
    return s, cf.import_code(s, code)


def take(s, kind, eid):
    p = ui_data.take_params(s, kind, eid)
    r = s.dispatch("catalog_add", **p)
    assert r.ok, (r.reason, r.params)
    return s.character.items[-1]


@S.case("linked", "package 78 C2: the own group, its own parent and the status of the sheet travel; the shipped group "
        "(contact) does not", (("statuses", "weapon_groups", "weapon_groups"), ("weapon_groups", "statuses"), True))
def _():
    one, group, parent = maker()
    code = sharing.item_code(one, "saw")
    kind, entry, linked = cs.import_bundle(code)
    two, got = pasted(code)
    assert got.ok, (got.reason, got.params)
    kinds = tuple(sorted(x["kind"] for x in linked))
    came = tuple(dict.fromkeys(k for k, _n in got.info["along"]))
    groups = {e["name"]: e for e in own(two, "weapon_groups")}
    linked_ok = (groups["Saws"]["parents"] == (groups["Blades of mine"]["id"], "contact")
                 and next(e for e in own(two, "weapons"))["groups"] == (groups["Saws"]["id"],))
    return kinds, came, linked_ok


@S.case("status-works", "package 78 C6: player 2 takes the saw: the same numbers; use starts the status, its effect acts",
        ((), True, 1, 2))
def _():
    one, group, _parent = maker()
    two, got = pasted(sharing.item_code(one, "saw"))
    item = take(two, got.info["kind"], got.info["id"])
    st = next(x for x in two.character.statuses if x.sid == item.on_use_status)
    assert not st.active
    r = two.dispatch("use_consumable", iid=item.iid)
    assert r.ok, (r.reason, r.params)
    item = two.character.item(item.iid)
    st = next(x for x in two.character.statuses if x.sid == item.on_use_status)
    mine = one.character.item("saw")
    diff = tuple(k for k in itf.same(mine, item) if k not in ("groups", "on_use_status", "quantity"))
    return diff, st.active, item.quantity, st.effects[0].value


@S.case("reuse", "package 78 C2: pasted twice: the linked entries are reused, the item is a new entry; the status on "
        "the sheet is not added twice", ((1, 2, 2, 2), 1))
def _():
    one, _g, _p = maker()
    code = sharing.item_code(one, "saw")
    two, first = pasted(code)
    _s, second = pasted(code, two)
    assert first.ok and second.ok
    counts = (len(own(two, "statuses")), len(own(two, "weapon_groups")), len(own(two, "weapons")),
              len({e["id"] for e in own(two, "weapons")}))
    take(two, "weapons", first.info["id"])
    take(two, "weapons", second.info["id"])
    return counts, sum(1 for x in two.character.statuses if x.name == "Saw rage")


@S.case("renumbered", "package 78 C2: the player already has another group with the same id: the incoming one gets "
        "a new id and the item points at it", (True, 2))
def _():
    one, group, _p = maker()
    two = session()
    taken = add(two, "weapon_groups", name="Saws", scale=1, difficulty=3)
    assert taken == group, "the same id on both sides"
    _s, got = pasted(sharing.item_code(one, "saw"), two)
    assert got.ok, (got.reason, got.params)
    new = next(e for e in own(two, "weapons"))["groups"]
    return new != (taken,) and new[0] in [e["id"] for e in own(two, "weapon_groups")], sum(
        1 for e in own(two, "weapon_groups") if e["name"] == "Saws")


@S.case("renumbered-reuse", "package 78 C2: the parent got a new id on the first paste; pasted again, the group is still "
        "recognised (its links compare after the renumbering)", (True, 1, 2))
def _():
    one, _g, parent = maker()
    name = next(e for e in own(one, "weapon_groups") if e["id"] == parent)["name"]
    two = session()
    assert add(two, "weapon_groups", name=name, scale=1, difficulty=3) == parent, "the same id on both sides"
    code = sharing.item_code(one, "saw")
    _s, first = pasted(code, two)
    _s, second = pasted(code, two)
    assert first.ok and second.ok, (first.reason, second.reason)
    names = [e["name"] for e in own(two, "weapon_groups")]
    return first.ok, names.count("Saws"), names.count(name)


@S.case("tail-cut", "package 78 C5: a code without its last signs is refused although its data reads in full",
        ("catalog_error", True))
def _():
    s = session()
    s.new("taker")
    good = cs.export_entry("items", {"name": "Rope", "text": "long " * 40})
    r = cf.import_code(s, good[:-4])
    return r.reason, nothing_written(s)


@S.case("loop", "package 78 C2: two statuses that end into each other travel once each and point at each other", (True, 2))
def _():
    one = session()
    a = add(one, "statuses", name="Ping", duration="infinite", aftermath="pong")
    add(one, "statuses", name="Pong", duration="infinite", aftermath=a)
    two, got = pasted(sharing.entry_code(one, "statuses", a))
    assert got.ok, (got.reason, got.params)
    rows = {e["name"]: e for e in own(two, "statuses")}
    return (rows["Ping"]["aftermath"] == rows["Pong"]["id"] and rows["Pong"]["aftermath"] == rows["Ping"]["id"],
            len(rows))


@S.case("old-code", "package 78 C2: a code without \"with\" (made before) still imports", True)
def _():
    two, got = pasted(cs.export_entry("items", {"id": "old", "name": "Old ring", "slot": "ring", "sample": False}))
    return got.ok


@S.case("chat", "package 78 C4: the code inside a message, cut into lines, in ``` and quotes, with words around",
        (True,) * 4)
def _():
    code = cs.export_entry("items", {"id": "x", "name": "Rope", "weight_l": 5, "text": "long " * 40})
    lines = "\n".join(code[i:i + 30] for i in range(0, len(code), 30))
    texts = ("Here: " + code + " enjoy it", "```\n" + lines + "\n```", "> " + lines.replace("\n", "\n> ") + "\nthanks",
             "\u00ab" + code + "\u00bb, ok?")
    return tuple(pasted(t)[1].ok for t in texts)


def nothing_written(s):
    return not any(own(s, k) for k in ("items", "weapons", "armor_shields", "statuses", "weapon_groups", "feats"))


@S.case("refused", "package 78 C5: rubbish, a cut code, a huge one, an unknown kind, a wrong type, a broken formula, "
        "a broken linked entry, too many linked: a refusal with a Russian text, nothing written",
        (("catalog_error", "catalog_error", "catalog_error", "unknown_kind", "field_type", "bad_effect_formula",
          "field_type", "catalog_error", "bad_entry"), True, True))
def _():
    ok = {"name": "Good group", "scale": 1, "difficulty": 1}
    good = cs.export_entry("items", {"name": "Rope", "text": "long " * 40})
    codes = (
        "hello, this is not a code",
        good[:len(good) // 2],
        cs.CODE_PREFIX + "A" * 300000,
        cs.export_entry("potatoes", {"name": "P"}),
        cs.export_entry("items", {"name": "P", "quantity": "many"}),
        cs.export_entry("items", {"name": "P", "effects_off": [{"target": "ac", "value": "__import__('os')"}]}),
        cs.export_entry("weapons", {"name": "P", "groups": ["g"]},
                        [{"kind": "weapon_groups", "entry": dict(ok, id="g", scale="big")}]),
        cs.export_entry("items", {"name": "P"}, [{"kind": "weapon_groups", "entry": dict(ok, id=str(i))} for i in range(101)]),
        cs.export_entry("items", {"name": "P", "pools": [{"nonsense": 1}]},
                        [{"kind": "weapon_groups", "entry": dict(ok, id="g")}]),
    )
    s, reasons, russian, clean = session(), [], True, True
    s.new("taker")
    for code in codes:
        r = cf.import_code(s, code)
        reasons.append(r.reason)
        text = i18n.text_for(SimpleNamespace(reason=r.reason, params=r.params), "ru")
        russian = russian and any("\u0400" <= c <= "\u04ff" for c in text)
        clean = clean and nothing_written(s)
    return tuple(reasons), russian, clean


@S.case("check-shipped", "package 78 C5: every shipped entry of a kind a code may hold passes the check of an import",
        [])
def _():
    s, out = session(), []
    for kind in ("items", "weapons", "armor_shields", "statuses", "weapon_groups", "feats", "spells", "trainings"):
        for e, _l in cs.merged(s.catalog(kind)):
            try:
                sharing.check(s, kind, sharing.plain(e))
            except Exception as err:        # noqa: BLE001 - the test lists every failure
                out.append((kind, e["id"], str(err)))
    return out[:5]


if __name__ == "__main__":
    sys.exit(S.run())
