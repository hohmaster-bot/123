"""Package 88 part C: the class Rejndzher (Godbound): the free choices of the professionalism, the modes, the favoured enemy (switch and
add-on), the wild empathy, the combat style, the terrain, the mana and the caster level.
Run: python Wp_claude/tests/model/test_p88r.py"""
import os
import sys
import tempfile
from dataclasses import replace

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402

from wp.app import template_data as td  # noqa: E402
from wp.app import ui_data  # noqa: E402
from wp.app.session import Session  # noqa: E402
from wp.catalog import store  # noqa: E402
from wp.core import bonuses as bo  # noqa: E402
from wp.model import classes as klass  # noqa: E402
from wp.model import derived_view as dv  # noqa: E402
from wp.model import grades  # noqa: E402
from wp.model import mastery as mst  # noqa: E402
from wp.model import races  # noqa: E402
from wp.model import strike as stk  # noqa: E402

S = Suite("test_p88r")
TMP = tempfile.mkdtemp(prefix="wp_p88r_")
KIT = {e["id"]: e for e in store.load_shipped("class_abilities").entries if e.get("class") == "reindzher"}
UNDEAD, FEY = KIT["reind_foe"]["choice_options"][11], KIT["reind_foe"]["choice_options"][4]
N = [0]


def hero(level=1, prof=0, *more, fight=False):
    N[0] += 1
    s = Session(os.path.join(TMP, str(N[0]), "characters"), os.path.join(TMP, str(N[0]), "settings"))
    s.new("Actor")
    do(s, "catalog_add", **ui_data.take_params(s, "mechanics", "godbound"))
    s.set_editor_mode(True)
    ch = replace(s.character, level=level, professionalism=prof, hp_rolls=(20,) * level, hp_current=20 * level, balance_bonus=20, balance_current=20,
                 base_speed=30)
    wanted = ["reind_prof%d" % n for n in range(1, prof + 1)] + (["reind_focus"] if prof else []) + list(more)
    for aid in wanted:
        ch = races.take_ability(ch, "", KIT[aid], source="class:reindzher")
    s.character = ch
    if fight:
        do(s, "start_combat")
    return s


def do(s, name, **params):
    r = s.dispatch(name, **params)
    assert r.ok, (name, r.reason, r.params)
    return r


def choose(s, tid, key, value):
    return s.dispatch("choose_template", **td.choice_params(s, s.character, tid, key, value))


def groups(s, tid="reind_prof1", key="group"):
    return [r for r in td.asks(s) if r["tid"] == tid and r["key"] == key][0]["options"]


def pool(s, pid):
    return next((p.current for p in s.character.pools if p.pid == pid), None)


def number(s, target, **kw):
    return dv.total(s.character, target, **kw)


def easy(s):
    return next(g[0] for g in groups(s) if not g[0].startswith("basic"))


@S.case("gift", "a group at three professionalisms: Skilled 4, Specialist 2 = 6, Expert 1 = 8, a fourth: Expert 2 = 9 and no more, a fifth: 9",
        (4, 6, 8, 9, 9))
def _():
    s = hero(1, 5)
    gid, out = easy(s), []
    for n in range(1, 6):
        assert choose(s, "reind_prof%d" % n, "group", gid).ok
        out.append(mst.own_level(s.character, gid))
    return tuple(out)


@S.case("hard", "the list of the gift holds no group of difficulty 3 and more", True)
def _():
    s = hero(1, 1)
    from wp.app import mastery_data as md
    rows = groups(s)
    return len(rows) > 3 and all(int((md.entry(s, g[0]) or {}).get("difficulty") or 1) <= 2 for g in rows)


@S.case("gear", "armor twice = medium, a shield once = light; taken away = nothing; a bought light armor counts under it", (
    "medium", "light", "none", "medium"))
def _():
    s = hero(1, 3)
    for n, what in ((1, "armor"), (2, "armor"), (3, "shield")):
        assert choose(s, "reind_prof%d" % n, "gear", what).ok
    a, b = grades.armor(s.character), grades.shield(s.character)
    assert choose(s, "reind_prof3", "gear", "").ok
    c = grades.shield(s.character)
    assert choose(s, "reind_prof2", "gear", "").ok
    s.character = replace(s.character, armor_grade="light")
    return a, b, c, grades.armor(s.character)


@S.case("skills", "stealth of the list becomes advanced; the points are only noted; a skill that is not on the list is refused",
        ("advanced", True, "template_no_ask"))
def _():
    from wp.model import template as tpl
    s = hero(1, 2)
    assert choose(s, "reind_prof1", "skills", "stealth").ok
    ok = choose(s, "reind_prof2", "skills", "points").ok
    return dict(tpl.skill_tiers(s.character)).get("stealth"), ok, s.dispatch("choose_template", tid="reind_prof2", key="skills", value="diplomacy").reason


@S.case("modes", "one mode at a time, X = 2: clash gives 2 charges, another mode takes them away, again = 2 anew; the end of a combat leaves it", (
    ["reind_mode_clash"], 2, None, 2, ["reind_mode_clash"]))
def _():
    s = hero(1, 2)

    def on():
        return [x.sid for x in s.character.statuses if x.active]
    do(s, "use_active", fid="reind_focus", aid="clash")
    a, b = on(), pool(s, "reind_charges")
    do(s, "use_active", fid="reind_focus", aid="hold")
    c = pool(s, "reind_charges")
    do(s, "use_active", fid="reind_focus", aid="clash")
    d = pool(s, "reind_charges")
    do(s, "start_combat")
    do(s, "end_combat")
    return a, b, c, d, on()


@S.case("restart", "the same mode pressed again starts anew: 1 charge spent, 2 again", (1, 2))
def _():
    s = hero(1, 2)
    do(s, "use_active", fid="reind_focus", aid="clash")
    do(s, "spend_pool", pid="reind_charges", n=1)
    a = pool(s, "reind_charges")
    do(s, "use_active", fid="reind_focus", aid="clash")
    return a, pool(s, "reind_charges")


@S.case("foe", "the enemy on: attack, damage, will, CMD, bluff, a knowledge +2 (level 5: +4), its name; off at the end of the combat; once a combat + charges",
        ([2, 2, 2, 2, 2, 2], [4, 4, 4, 4, 4, 4], True, [0] * 6, 4, 4))
def _():
    def six(s):
        ch = s.character
        return [number(s, bo.ATTACK), number(s, bo.DAMAGE), number(s, bo.SAVE), number(s, bo.CMD), number(s, bo.SKILL, skill="bluff"), number(s, bo.SKILL, skill="know_war")]
    out = []
    for level in (1, 5):
        s = hero(level, 2, "reind_foe")
        do(s, "set_ability_choice", fid="reind_foe", value=UNDEAD)
        do(s, "use_active", fid="reind_focus", aid="clash")
        do(s, "start_combat")
        base = six(s)
        do(s, "use_active", fid="reind_foe", aid="foe")
        out.append([a - b for a, b in zip(six(s), base)])
    charges = pool(s, "reind_charges") - 2
    named = all(UNDEAD in x.name for x in s.character.statuses if x.sid.startswith("reind_foe"))
    do(s, "use_active", fid="reind_foe", aid="foe")
    do(s, "use_active", fid="reind_foe", aid="foe")
    twice = pool(s, "reind_charges") - 2
    do(s, "end_combat")
    do(s, "start_combat")
    return out[0], out[1], named, [a - b for a, b in zip(six(s), base)], charges, twice


@S.case("two", "two enemies at level 5 (+4 and +2): both on = +4; the add-on of the second with the first on = 0, alone = +2, both add-ons = +4", (4, 0, 2, 4))
def _():
    s = hero(5, 0, "reind_foe", "reind_second_foe")
    do(s, "set_ability_choice", fid="reind_foe", value=UNDEAD)
    do(s, "set_ability_choice", fid="reind_second_foe", value=FEY)
    do(s, "start_combat")
    base = number(s, bo.ATTACK)

    def add(*sids):
        got = stk.chosen(s.character, s.character, stk.Target(), sids)
        return sum(stk.number(x, "hit") for x in got)
    alone, both = add("reind_second_foe_add"), add("reind_foe_add", "reind_second_foe_add")
    do(s, "use_active", fid="reind_foe", aid="foe")
    covered = add("reind_second_foe_add")
    do(s, "use_active", fid="reind_second_foe", aid="foe")
    return number(s, bo.ATTACK) - base, covered, alone, both


@S.case("own", "a narrow kind written by the player, hand bonus 1: +3", (True, 3))
def _():
    s = hero(1, 0, "reind_foe", fight=True)
    ok = s.dispatch("set_ability_choice", fid="reind_foe", value="Cult").ok
    base = number(s, bo.ATTACK)
    do(s, "gain_pool", pid="reind_foe_narrow", amount=1)
    do(s, "use_active", fid="reind_foe", aid="foe")
    return ok, number(s, bo.ATTACK) - base


@S.case("empathy", "level 3, Cha 14 (+2), professionalism 1: 1d20+6, a magic beast 1d20+2", ("1d20+6", "1d20+2"))
def _():
    from wp.app import roll_text as rt
    s = hero(3, 1, "reind_empathy")
    ch = s.character
    s.character = replace(ch, abilities=dict(ch.abilities, cha=replace(ch.abilities["cha"], base=14)))
    f = s.character.feats[-1]
    return tuple(rt.number_check(lambda k, **kw: k, s.character, f, a).split(" ")[1] for a in f.actives)


@S.case("style", "mastery: 3 steps to one group and 1 to another = 3 and 1; a second copy: +4 there", ((3, 1), (7, 1)))
def _():
    s = hero(5, 0, "reind_style_mastery")
    rows = [g[0] for g in groups(s, "reind_style_mastery", "step1")][:2]
    for n in (1, 2, 3):
        assert choose(s, "reind_style_mastery", "step%d" % n, rows[0]).ok
    assert choose(s, "reind_style_mastery", "step4", rows[1]).ok
    one = tuple(mst.own_level(s.character, g) for g in rows)
    s.character = races.take_ability(s.character, "", dict(KIT["reind_style_mastery"], id="reind_style_mastery_2"), source="class:reindzher")
    for n in range(1, 5):
        assert choose(s, "reind_style_mastery_2", "step%d" % n, rows[0]).ok
    return one, tuple(mst.own_level(s.character, g) for g in rows)


@S.case("land", "on the terrain: initiative, search, stealth +2; pressed again: nothing", ([2, 2, 2], [0, 0, 0]))
def _():
    s = hero(3, 0, "reind_land")

    def three():
        return [number(s, bo.INITIATIVE), number(s, bo.SKILL, skill="search"), number(s, bo.SKILL, skill="stealth")]
    base, out = three(), []
    for _n in range(2):
        do(s, "use_active", fid="reind_land", aid="land")
        out.append([a - b for a, b in zip(three(), base)])
    return out[0], out[1]


@S.case("bp", "once a day +1 BP, the second press is refused, the long rest gives it back", (1, False, True))
def _():
    s = hero(3, 0, "reind_tireless")
    s.character = replace(s.character, bp_current=0)
    do(s, "use_active", fid="reind_tireless", aid="bp")
    got, second = s.character.bp_current, s.dispatch("use_active", fid="reind_tireless", aid="bp").ok
    do(s, "long_rest")
    return got, second, s.character.feats[-1].usage.charges_current == 1


@S.case("mana", "levels 3..6 with the spells ability (package 93): mana 0 1 2 3 whatever the Wisdom, circle 0 1 1 1, caster level 1 1 2 3", (
    [0, 1, 2, 3], [0, 1, 1, 1], [1, 1, 2, 3]))
def _():
    out = [], [], []
    for level in (3, 4, 5, 6):
        s = hero(level, 0, "reind_spells")
        do(s, "set_class", class_id="reindzher", catalog={"reindzher": ui_data.catalog_entry(s, "classes", "reindzher")})
        ch = s.character
        s.character = ch = replace(ch, level=level, abilities=dict(ch.abilities, wis=replace(ch.abilities["wis"], base=18)))
        out[0].append(dv.mana_pool(ch).max)
        out[1].append(klass.max_circle(ch) or 0)
        out[2].append(klass.caster_level(ch))
    return out


@S.case("remove", "a professionalism taken away takes its choices with it", (1, 0))
def _():
    s = hero(1, 1)
    gid = easy(s)
    choose(s, "reind_prof1", "group", gid)
    a = len(s.character.templates)
    do(s, "remove_taken", collection="feats", oid="reind_prof1")
    return a, len(s.character.templates)


@S.case("file", "saved and opened: the same hero with his choices, modes and enemies", True)
def _():
    from wp.storage import character_io as cio
    s = hero(5, 2, "reind_foe", "reind_second_foe", "reind_empathy", "reind_style_mastery")
    choose(s, "reind_prof1", "group", easy(s))
    do(s, "use_active", fid="reind_focus", aid="clash")
    p = os.path.join(TMP, "x.json")
    cio.save(s.character, p)
    return cio.load(p) == s.character


if __name__ == "__main__":
    sys.exit(S.run())
