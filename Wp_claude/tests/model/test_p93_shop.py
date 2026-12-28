"""Package 93 stage 5 (RULES/weapons.md "The common shop of Ranniag"): the owner's document against the catalog, line by line:
the weapons, the armor, the paragraphs of the techniques; the prices of the shop; what a thing or a group changes in a number.
The document: RULES/classes_src/weapons_ranniag_common.txt. Numbers by hand from it.
Run: python Wp_claude/tests/model/test_p93_shop.py"""
import io
import json
import os
import re
import sys
import tempfile
from dataclasses import replace

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path[:0] = [os.path.join(HERE, "..", "core"), ROOT]
from _runner import Suite  # noqa: E402
import old_rolls  # noqa: E402,F401  the exact lines of the old look

from wp.app import attack_rows as ar  # noqa: E402
from wp.app import creation_view as cv  # noqa: E402
from wp.app import strikes as st  # noqa: E402
from wp.app import ui_data  # noqa: E402
from wp.app.session import Session  # noqa: E402
from wp.catalog import convert  # noqa: E402
from wp.catalog import store as cs  # noqa: E402
from wp.i18n import i18n  # noqa: E402
from wp.model import items as itm  # noqa: E402
from wp.model import mastery as mst  # noqa: E402
from wp.model import organisations as og  # noqa: E402
from wp.model import weapon_props as wpr  # noqa: E402
from wp.rules_data import rules as rd  # noqa: E402

S = Suite("test_p93_shop")
TMP = tempfile.mkdtemp(prefix="wp_p93_shop_")
SHOP = "rn_common"
tr = lambda key, **kw: i18n.t(key, "ru", **kw)
load = lambda kind: {e["id"]: e for e in cs.load_shipped(kind).entries}
WEAPONS, ARMOR, ITEMS, GROUPS = load("weapons"), load("armor_shields"), load("items"), load("weapon_groups")
OWN = [g for g, e in GROUPS.items() if g.startswith("rn_") and e.get("module") == "ranniag"]
with io.open(os.path.join(ROOT, "Wp_claude", "RULES", "classes_src", "weapons_ranniag_common.txt"), encoding="utf-8") as _f:
    DOC = [x.strip() for x in _f.read().split("\n")]
# the words of the levels, by the name and never by the number (the owner's standing rule)
LEVEL = (("\u041d\u043e\u0432\u0438\u0447\u043e\u043a", 1), ("\u0423\u0447\u0435\u043d\u0438\u043a", 2), ("\u0423\u0447\u0435\u043d\u0438\u0435", 2), ("\u041b\u044e\u0431\u0438\u0442\u0435\u043b\u044c", 3),
         ("\u041e\u043f\u044b\u0442\u043d\u044b\u0439", 4), ("\u0421\u043f\u0435\u0446\u0438\u0430\u043b\u0438\u0441\u0442 1", 5), ("\u0421\u043f\u0435\u0446\u0438\u0430\u043b\u0438\u0441\u0442 2", 6))
CRIT = {"20+": (20, 2), "19+": (19, 2), "+4": (20, 3), "+8": (20, 4)}
E = lambda s: s.replace("\u0451", "\u0435").lower().strip()


def number(s):
    m = re.search(r"\d+(?:[.,]\d+)?", s)
    return float(m.group().replace(",", ".")) if m else 0


def table(width):
    rows = [[c.strip() for c in x.strip("|").split("|")] for x in DOC if x.startswith("|") and "---" not in x]
    return [r for r in rows if (len(r) == width if width == 8 else len(r) > 8) and not r[0].startswith("\u041d\u0430\u0437\u0432\u0430\u043d\u0438\u0435")]


def named(entries, name):
    name = E(name).replace("\u04451", "\u00d71")
    return next((e for e in entries.values() if e.get("shop") == SHOP and E(e["name"]) == name), None)


def group_levels(cell):
    """((group name, level), ...) of "Light blades Pupil / Thrown Teaching (2)"."""
    out = []
    for part in cell.split(" / "):
        part = re.sub(r" \(\d\)$", "", part.strip())
        word, n = next((w, n) for w, n in LEVEL if part.endswith(w))
        out.append((E(part[:-len(word)]), n))
    return out


def level_of(e, gid):
    arms = {a["kind"]: a["level"] for a in GROUPS[gid].get("arms", ())}
    return arms.get(e["id"], arms.get(e.get("wkind") or e["id"]))


def group_named(name, among):
    """The group of the document: its whole name, or its first word ("Hammers" of "Hammers and picks")."""
    return next((g for g in among if E(GROUPS[g]["name"]) == name or E(GROUPS[g]["name"]).startswith(name + " ")), "")


KNOWN = {("rn_unarmed", "weight")}         # the fist weighs nothing in the bag (Q667)


@S.case("weapons", "33 lines of the weapons as the owner wrote them", (33, []))
def _():
    wrong, rows = [], table(14)
    for c in rows:
        c = c + [""] * (14 - len(c))
        e = named(WEAPONS, c[0])
        if e is None:
            wrong.append((c[0], "is not in the catalog"))
            continue
        want = {"access": int(number(c[1])) or None, "price": number(c[2]) if c[2] != "-" else None, "hardness": int(number(c[12])), "hp": int(number(c[13]))}
        got = {"access": e.get("access_class"), "price": e.get("price_sp"), "hardness": e.get("durability", 0), "hp": e.get("hp", 0)}
        if e["kind"] == "ammo":                          # the line of the arrows has no other numbers
            want.update(hardness=0, hp=1)
        else:
            two = lambda k: "/".join(x for x in (e.get(k, ""), e.get(k + "2", "")) if x)
            want.update(small=c[3], medium=c[4], crit=CRIT[c[5]], range=int(number(c[6])), type=c[8], hands=2 if c[11] == "2H" else 1,
                        weight=0 if c[7] == "-" else 1 if c[7] == "L" else int(c[7]) * 10, finesse="+" in c[10], ranged=c[10] in ("R", "R+"))
            got.update(small=two("damage_small"), medium=two("damage_medium"), crit=(e["crit_range"], e["crit_mult"]), range=e.get("range_ft", 0),
                       type=e["dmg_type"], hands=e["hands"], weight=e.get("weight_l", 0), finesse=bool(e.get("finesse")), ranged=e.get("attack_kind") == "ranged")
            want["levels"] = [n for _g, n in group_levels(c[9])]
            got["levels"] = [level_of(e, group_named(g, e["groups"])) if group_named(g, e["groups"]) else (g, "is not among", e["groups"]) for g, _n in group_levels(c[9])]
        wrong += [(c[0], k, want[k], got[k]) for k in want if want[k] != got[k] and (e["id"], k) not in KNOWN]
    return len(rows), wrong


@S.case("armor", "16 lines of the armor and the shields; at most 1 damage at a time", (16, []))
def _():
    wrong, rows = [], table(8)
    for c in rows:
        name, weight = re.match(r"(.*) \((\w+)\)$", c[0]).groups()
        e = named(ARMOR, name)
        if e is None:
            wrong.append((c[0], "is not in the catalog"))
            continue
        ac, touch, dex = (int(x) for x in c[3].split("/"))
        pen, slow = [int(number(x)) for x in c[4].split(",")] if "," in c[4] else (0, 0)
        mana, fail = [int(number(x)) for x in c[5].split(",")] if "," in c[5] else (0, 0)
        want = {"access_class": int(c[1]), "price": str(int(number(c[2]))), "ac_bonus": ac, "touch_bonus": touch, "max_dex": dex, "skill_penalty": pen, "speed_penalty_ft": slow,
                "spell_penalty_mana": mana, "spell_failure_pct": fail, "hardness": int(c[6]), "hp": int(c[7]), "weight": 1 if weight == "L" else int(weight) * 10, "durable": True}
        wrong += [(name, k, want[k], e.get(k)) for k in want if want[k] != e.get(k)]
    return len(rows), wrong


@S.case("words", "every paragraph of the document stands word for word in an entry, a group or the rules of the shop", [])
def _():
    text = json.dumps([list(x.values()) for x in (WEAPONS, ARMOR, ITEMS, GROUPS)], ensure_ascii=False, default=dict)
    whole = E(text.replace('\\"', '"'))
    out = []
    for x in DOC:
        if len(x) < 40 or x.startswith("|"):
            continue
        tail = x.split(": ", 1)[-1]
        if E(tail) not in whole and E(x) not in whole:
            out.append(x)
    return [x[:60] for x in out if not any(E(x).startswith(k) for k in RULES)]


# said by the buttons, the hover and the document of the rules, not by an entry
RULES = ("\u0442\u043e\u0432\u0430\u0440\u044b \u0438\u0437 \u043e\u0431\u0449\u0435\u0433\u043e", "\u0431\u0435\u0437 \u043f\u0440\u043e\u0432\u0435\u0440\u043a\u0438", "\u043f\u0440\u0438 \u0441\u043e\u0437\u0434\u0430\u043d\u0438\u0438", "\u043f\u0440\u043e\u0434\u0430\u0442\u044c", "\u0440\u0435\u043c\u043e\u043d\u0442",
         "\u043f\u0440\u0435\u0434\u043c\u0435\u0442\u044b \u043e\u0442\u043c\u0435\u0447\u0435\u043d\u044b", "\u0440\u0430\u0437\u0432\u0438\u0442\u0438\u0435 \u043c\u0430\u0433\u0430\u0437\u0438\u043d\u0430")


# ------------------------------------------------------------------ a hero
def hero(levels, things=(), rules="ranniag", **fields):
    """A hero of the rule set with groups at levels and the things in the hands ("w0", "w1")."""
    s = Session(tempfile.mkdtemp(dir=TMP), os.path.join(TMP, "user"))
    s.new("Actor")
    ch = s.character
    nodes = []
    for gid, n in levels.items():
        node = mst.node_from_entry(GROUPS[gid])
        nodes.append(replace(node, weapon=replace(node.weapon, grades=n)))
    items = tuple(replace(convert.entry_to_item("weapons", WEAPONS[k], "w%d" % i), in_hands=True, carried=True) for i, k in enumerate(things))
    s.character = replace(ch, mechanics=replace(ch.mechanics, mid=rules), weapons=tuple(n for n in ch.weapons if n.gid not in levels) + tuple(nodes),
                          items=ch.items + items, balance_bonus=60, balance_current=60, coins=20, **fields)
    r = s.dispatch("set_character_name", name="Actor")
    assert r.ok, r.message
    return s


def row(s, iid="w0", gid=None):
    with rd.using(s.character):
        return next(r for r in ar.rows(s) if r["kind"] == "attack" and r["weapon"] == iid and gid in (None, r["group"]))


@S.case("prices", "a thing with a shop costs 150 % without the check; a brand has one price; the money after both buttons",
        (14, 21, 6, -1, None))
def _():
    s = hero({})
    p = ui_data.take_params(s, "weapons", "rn_longsword")
    from wp.app import gear_data as gd
    e = p["entry"]
    price = gd.money_price("weapons", e)
    first = s.dispatch("catalog_buy", **p)
    left = s.character.coins
    s.undo()
    s.dispatch("catalog_buy", unchecked=True, **p)
    assert first.ok
    return price, gd.unchecked_price("weapons", e), left, s.character.coins, gd.unchecked_price("weapons", WEAPONS["gacha_crossbow"])


@S.case("food", "food of the shop goes into the line Food, 0.25 and 0.05", (2, 19.7))
def _():
    s = hero({})
    for eid in ("rn_ration", "rn_food_day"):
        assert s.dispatch("catalog_buy", **ui_data.take_params(s, "items", eid)).ok
    return s.character.food_count, s.character.coins


@S.case("novice", "a shortbow: -4 without a level, -2 at Novice with 20 ft, 0 at Pupil with the range of the table", ((-4, 60), (-2, 20), (0, 60)))
def _():
    out = []
    for n in (0, 1, 2):
        r = row(hero({"rn_bows": n}, ("rn_shortbow",)))
        out.append((sum(x[1] for x in r["hit_lines"] if x[0] == "qualification"), r["range_ft"]))
    return tuple(out)


hits = lambda r, label: sum(x[1] for x in r["hit_lines"] if x[0] == label)


@S.case("weak", "Str 8 with a longbow: -1 to hit and -1 to the damage; Str 14: nothing", ((-1, -1), (0, 0)))
def _():
    out = []
    for n in (8, 14):
        s = hero({"rn_bows": 6}, ("rn_longbow",))
        base = row(s)
        assert s.dispatch("edit_ability", name="str", base=n).ok
        r = row(s)
        out.append((r["to_hit"] - base["to_hit"], r["damage"] - base["damage"]))
    return tuple(out)


@S.case("range", "Distant shooting: the light crossbow 60 ft at Amateur, the heavy one 80, before it the table", ((20, 60), (20, 80)))
def _():
    return tuple(tuple(row(hero({"rn_crossbows": n}, (k,)))["range_ft"] for n in (2, 3)) for k in ("rn_light_crossbow", "rn_heavy_crossbow"))


@S.case("thrown", "a dagger with the group Thrown is thrown, with Light blades it is not", ("thrown", "melee"))
def _():
    return tuple(row(hero({g: 4}, ("rn_dagger",)))["type"] for g in ("rn_thrown", "rn_light_blades"))



def after(s, where, aid, iid="w0"):
    r = s.dispatch("after_attack", where=where, aid=aid, iid=iid)
    assert r.ok, (r.reason, r.params)
    return r.info


@S.case("full-draw", "Full draw at Experienced: the first attack of the combat is 1d8 maximal, the second is thrown; at Amateur never",
        (True, False, False))
def _():
    out = []
    for level in (4, 3):
        s = hero({"rn_crossbows": level}, ("rn_light_crossbow",))
        s.dispatch("start_combat")
        for _n in range(2 if level == 4 else 1):
            assert s.dispatch("use_attack", rid=row(s)["id"]).ok
            m = st.last(tr, s)
            out.append(st.damage(tr, s, m)[0].startswith("/r 8 "))
            s.dispatch("reload_weapon", iid="w0")
    return tuple(out)


@S.case("hold", "Hold at gunpoint: a reaction each, +2 to the next attack, adds up over the rounds (two reactions = +4), gone after it", (2, 4, 0))
def _():
    s = hero({"rn_crossbows": 2}, ("rn_light_crossbow",))
    s.dispatch("start_combat")
    base, out = row(s)["to_hit"], []
    for _n in range(2):
        s.character = replace(s.character, reactions_current=None)          # the reaction of the next round
        r = s.dispatch("use_maneuver", mid="rn_crossbows.hold", record=row(s)["id"])
        assert r.ok, (r.reason, r.params)
        out.append(row(s)["to_hit"] - base)
    assert s.dispatch("use_attack", rid=row(s)["id"]).ok
    s.dispatch("reload_weapon", iid="w0")
    return tuple(out) + (sum(n for _l, n, who in row(s)["hit_lines"] if "\u0414\u0435\u0440\u0436\u0430\u0442\u044c \u043d\u0430 \u043f\u0440\u0438\u0446\u0435\u043b\u0435" in who),)


@S.case("scythe", "the scythe: -1 to its attacks at each failed check, broken at the fourth", ([-1, -2, -3], True))
def _():
    s = hero({"rn_hammers": 6}, ("rn_scythe",))
    s.dispatch("start_combat")
    base, out = row(s)["to_hit"], []
    for _n in range(3):
        after(s, "rn_hammers.brittle", "fail")
        out.append(row(s)["to_hit"] - base)
    after(s, "rn_hammers.brittle", "fail")
    return out, itm.hp_current(s.character.item("w0")) == 0


@S.case("harpoon", "the maneuver of the harpoon failed: -1 HP of the harpoon; the axe missed: one vulnerability each time", (True, 1, 2))
def _():
    s = hero({"rn_polearms": 4}, ("rn_harpoon",))
    have = s.character.item("w0").hp
    after(s, "rn_polearms.snag", "fail")
    left = itm.hp_current(s.character.item("w0"))
    s = hero({"rn_axes": 4}, ("rn_battle_axe",))
    out = []
    for _n in range(2):
        after(s, "rn_axes.swing", "miss")
        out.append(next(max(1, x.stacks) for x in s.character.statuses if x.active and x.source == "catalog:vulnerability"))
    return (left == have - 1,) + tuple(out)


@S.case("parry", "a longsword (hardness 10, +3 in a parry): 12 damage = no notch in a parry, one without; 26 = two in a parry", (0, 1, 2))
def _():
    out = []
    for damage, parry in ((12, True), (12, False), (26, True)):
        s = hero({}, ("rn_longsword",))
        s.character = replace(s.character, items=tuple(replace(i, hp=9) if i.iid == "w0" else i for i in s.character.items))
        out.append(s.dispatch("hit_item", iid="w0", damage=damage, parry=parry).info.get("notches"))
    return tuple(out)


@S.case("masterwork", "a spear hits critically from 20, a masterwork one from 19", (20, 19))
def _():
    out = []
    for mw in (False, True):
        s = hero({"rn_spears": 1}, ("rn_spear",))
        s.character = replace(s.character, items=tuple(replace(i, masterwork=mw) if i.iid == "w0" else i for i in s.character.items))
        out.append(row(s)["crit_range"])
    return tuple(out)


@S.case("staff", "the staff: two hands and two ends with Staves, a one-handed club 1d6 with Hammers", ((2, "1d8"), (1, "1d6")))
def _():
    out = []
    for gid in ("rn_staves", "rn_hammers"):
        s = hero({gid: 4}, ("rn_staff",))
        with rd.using(s.character):
            c = wpr.card(s.character, s.character.item("w0"), gid)
        out.append((c.hands, row(s, gid=gid)["dice"]))
    return tuple(out)


@S.case("greatsword", "the whole body: bludgeoning too from Specialist 2", (("S",), ("B", "S")))
def _():
    return tuple(tuple(sorted(x for x in "BPS" if x in str(wpr_types(n)))) for n in (5, 6))


def wpr_types(n):
    s = hero({"rn_heavy_blades": n}, ("rn_greatsword",))
    with rd.using(s.character):
        return wpr.card(s.character, s.character.item("w0"), "rn_heavy_blades").dmg_type


@S.case("pressing", "Pressing: the second attack at -4, not -5", -4)
def _():
    m = next(x for x in GROUPS["rn_heavy_blades"]["granted_maneuvers"] if x["id"] == "pressing")
    return m["special"]["iterative_step"]


@S.case("other-shops", "goods of the other shops are used with the new groups; their own entries stay as they were", [])
def _():
    want = {"gacha_crossbow": ("rn_crossbows", 3), "nikola_ritual_dagger": ("rn_light_blades", 4), "me_knuckles": ("contact", 3), "longbow": ("rn_bows", 3),
            "composite_longbow": ("rn_bows", 4), "siege_bow": ("rn_bows", 4), "dagger": ("rn_light_blades", 2)}
    out = []
    for eid, (gid, n) in want.items():
        s = hero({gid: n}, (eid,))
        ch = s.character
        if gid not in mst.groups(ch, ch.item("w0")) or mst.unskilled(ch, gid, ch.item("w0")) or mst.needed(ch, gid, ch.item("w0")) != n:
            out.append((eid, mst.groups(ch, ch.item("w0"))))
    return out


@S.case("brand", "a brand stays active with a thing of the common shop beside it; a thing of another brand puts it off", ("active", "active", "foreign"))
def _():
    s, out = hero({}), []
    assert s.dispatch("catalog_add", **ui_data.take_params(s, "mechanics", "ranniag")).ok       # its effects: the line of the brand
    for eid in ("gacha_crossbow", "rn_longsword", "nikola_ritual_dagger"):
        assert s.dispatch("catalog_add", **ui_data.take_params(s, "weapons", eid)).ok
        ch = s.character
        out.append(og.state(ch, ch.organisations[0]))
    return tuple(out)


@S.case("only-ranniag", "the new groups and goods are seen in Ranniag only; the common dagger gives its place to the new one", (12 - 1, True, True, True))
def _():
    from wp.app import module_view as mv
    names = {}
    for mid in ("ranniag", "classic", "godbound"):
        s = hero({}, rules=mid)
        names[mid] = {e["id"] for e in mv.rows(s, "weapons")} if hasattr(mv, "rows") else {e["id"] for e in cv.listed(s, "weapons")}
    return (len(OWN), "rn_dagger" in names["ranniag"] and "dagger" not in names["ranniag"], "rn_dagger" not in names["classic"] | names["godbound"],
            "dagger" in names["classic"])


if __name__ == "__main__":
    sys.exit(S.run())
