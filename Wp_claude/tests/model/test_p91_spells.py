"""Package 91 point 1: the damage and the healing of the spells. The numbers of the catalog stand in the sentence they come
from (tests/data/spell_damage.json, written by tools/make_spell_damage.py from notes read by hand); every text with dice has
a throw or a reason; the throws of a cast. Run: python Wp_claude/tests/model/test_p91_spells.py"""
import json
import os
import re
import sys
from dataclasses import replace
from types import SimpleNamespace

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402
import class_kit as ck  # noqa: E402
import test_p87b_row as row  # noqa: E402

from wp.app import spell_throws as spt  # noqa: E402
from wp.app import strikes as st  # noqa: E402
from wp.app import throw_rows as tw  # noqa: E402
from wp.catalog import store  # noqa: E402
from wp.core.pain import PainEntry  # noqa: E402
from wp.model.class_types import WHATS  # noqa: E402
from wp.model import throws as thr  # noqa: E402
from wp.storage import entry_fill  # noqa: E402

S = Suite("test_p91_spells")
READ = json.load(open(os.path.join(HERE, "..", "data", "spell_damage.json"), encoding="utf-8"))
ENTRIES = {e["id"]: e for e in store.load_shipped("spells").entries}
DICE = re.compile(r"\d+d\d+")
# the English words a type of damage has in the texts
TYPES = {"lightning": "electric|lightning", "sound": "sonic|sound", "positive": "positive|channel|holy", "piercing": "pierc",
         "slashing": "slash", "bludgeoning": "bludg|falling|crush"}
# read by hand: the count is a formula of the level, the table of another spell of the same family, or a word for the dice
COUNTED = {"glyph_of_warding_greater", "magic_missile", "burning_arc", "shared_suffering", "fiery_runes", "sense_vitals",
           "animus_mine_greater", "halfling_vengeance", "psi_bite_of_the_wolf"}
FAMILY = re.compile("^(cure|inflict)_|^holy_ice_weapon$|^life_current$")


def raw(eid):
    return store._plain(ENTRIES[eid])


def spell(ch, eid):
    return row.taken(ch, "spells", raw(eid))


HERO = row.hero("volshebnik")


def throws(eid, level, parts=None):
    entry = raw(eid) if parts is None else {"damage": parts}
    return [spt.dice(g) for g in spt.groups(replace(HERO, level=level), entry)]


@S.case("all", "every spell and power whose text has dice has a throw in the catalog or a reason in the file of the notes", ([], []))
def _():
    texts = {i for i, e in ENTRIES.items() if DICE.search(str(e.get("description", "")))}
    silent = sorted(i for i in texts if not ENTRIES[i].get("damage") and not READ.get(i, {}).get("why_none"))
    return silent, sorted(i for i, x in READ.items() if bool(x.get("parts")) != bool(ENTRIES[i].get("damage")))


@S.case("dice", "the dice, the most dice and the type of every part stand in its sentence", ([], [], []))
def _():
    dice, cap, types = [], [], []
    for i, x in READ.items():
        text = " ".join(x["sentences"]).lower()
        for p in x.get("parts") or ():
            count, die = str(p.get("dice_count", "0")), p.get("die_size", 6)
            more, most, dtype = p.get("dice_per", 0), p.get("dice_cap", 0), p.get("damage_type", "")
            if (count != "0" or more) and i not in COUNTED:
                there = {n or "1" for n in re.findall(r"(\d*)d%d\b" % die, text)}
                if str(count if count != "0" else more) not in there:
                    dice.append(i)
            if most and i not in COUNTED and "%dd%d" % (most, die) not in text:
                cap.append(i)
            if dtype and not FAMILY.search(i) and not re.search(TYPES.get(dtype, dtype + "|fire|flame|heat|frost|chill|ice"), text):
                types.append(i)
    return dice, cap, types


@S.case("same", "the catalog says what the notes say, with words the program knows (Magic Missile: its missiles are one throw, 5d4+5, as "
        "before)", (["magic_missile"], [], []))
def _():
    other = [i for i, x in READ.items() if x.get("parts") and [dict(p) for p in raw(i)["damage"]] != x["parts"]
             and (i == "magic_missile" or any(throws(i, n) != throws(i, n, x["parts"]) for n in range(1, 21)))]
    parts = [p for e in ENTRIES.values() for p in e.get("damage") or ()]
    return (other, sorted({p.get("case", "") for p in parts} - set(spt.CASES)), sorted({p.get("what", "") for p in parts} - set(WHATS)))


@S.case("levels", "by hand at level 1, 5, 10: Fireball 1d6 a level up to 10; Acid Splash 1d3; Cure Light Wounds 1d8 + level up to 5, "
        "the undead the same; Scorching Ray 4d6 a ray, 1 / 1 / 2 rays (one more at 7)",
        ([["1d6"], ["5d6"], ["10d6"]], ["1d3"], [["1d8+1", "1d8+1"], ["1d8+5", "1d8+5"], ["1d8+5", "1d8+5"]], [1, 1, 2]))
def _():
    ray = [spt.times(spt.groups(replace(row.hero("volshebnik"), level=n), raw("scorching_ray"))[0]) for n in (1, 5, 10)]
    return [throws("fireball", n) for n in (1, 5, 10)], throws("acid_splash", 7), [throws("cure_light_wounds", n) for n in (1, 5, 10)], ray


@S.case("text", "a healing says so, takes no pain; the damage of the same spell takes it; the case stands in the text",
        ("/r 1d8+3 \\ Cure Light Wounds: \u043b\u0435\u0447\u0435\u043d\u0438\u0435 (\u0436\u0438\u0432\u044b\u0435)", True, True, True))
def _():
    ch = spell(replace(row.hero("volshebnik"), level=3), "cure_light_wounds")
    ch = replace(ch, pain=(PainEntry(9),), spells=tuple(replace(s, save="") for s in ch.spells))
    spid = ch.spells[-1].spid
    s = SimpleNamespace(character=ch, strike_ticks={}, setting={"roll_format": "rolls", "roll_damage_way": "apart"}.get)
    heal, harm = st.spell(row.tr, ch, spid), st.spell(row.tr, ch, spid, case=1)
    text = st.damage(row.tr, s, heal)[0]
    return text, harm.hits[0].row["damage"] < 3, "\u043d\u0435\u0436\u0438\u0442\u044c" in st.damage(row.tr, s, harm)[0], \
        "\u043d\u0435\u0436\u0438\u0442\u044c" in spt.full_all(row.tr, ch, ch.spells[-1])


@S.case("old", "a spell a hero took before package 91 learns its throws, a damage of his own stays", (True, "9"))
def _():
    from wp.commands.spell_cmds import damage_component
    ch = spell(spell(row.hero("volshebnik"), "cure_light_wounds"), "acid_splash")
    own = damage_component({"dice_count": "9", "die_size": 4})
    ch = replace(ch, spells=(replace(ch.spells[-2], damage=()), replace(ch.spells[-1], damage=(own,))))
    got = entry_fill.fill(ch, "2026.12.25.5")
    got = got[0] if isinstance(got, tuple) else got
    return got.spells[0].damage == tuple(damage_component(p) for p in raw("cure_light_wounds")["damage"]), got.spells[1].damage[0].dice_count


@S.case("things", "a grenade of Ranniag: 1d6 cold; holy water 1d6 to the undead; the powder heals 1d8+2 without pain; an old thing learns it",
        (["1d6"], ["1d6"], [("1d8", 2, "heal")], True))
def _():
    from wp.catalog.convert import item_from_entry
    items = {e["id"]: e for e in store.load_shipped("items").entries}
    ch = replace(HERO, pain=(PainEntry(9),))

    def thing(eid):
        return item_from_entry(items[eid], "t_" + eid)

    def dice(eid):
        return [x["dice"] for x in tw.of_thing(row.tr, ch, thing(eid))]
    powder = [(x["dice"], x["damage"], "heal" if x["word"] else "") for x in tw.of_thing(row.tr, ch, thing("gacha_visaria"))]
    old = entry_fill.fill(replace(HERO, items=(replace(thing("slow_grenade"), throws=()),)), "2026.12.25.5")
    return dice("slow_grenade"), dice("fist_holy_water"), powder, bool(old.items[0].throws)


@S.case("wizard", "level 3 (circle 2), overload 2: the thrown one hits the wall 2 x 2 = 4d6; the way through the prison 2d6 acid, "
        "Fortitude 10 + 3 + 2", (("4d6", 0, "bludgeoning"), ("2d6", 0, "acid"), 15))
def _():
    ch = ck.pack(ck.hero(stats={"int": 16}), "volshebnik_1").state
    ch = replace(ck.taken(ch, "volsh_school_abjuration_2", "volsh_school_conjuration_2"), level=3, overload=2)
    a, b = (next(x for f in ch.feats if f.fid == fid for x in f.actives if x.aid == aid) for fid, aid in (
        ("volsh_school_abjuration_2", "wall"), ("volsh_school_conjuration_2", "prison")))
    return thr.of_active(ch, a)[0], thr.of_active(ch, b)[0], thr.save_of(ch, b)[1]


if __name__ == "__main__":
    sys.exit(S.run())
