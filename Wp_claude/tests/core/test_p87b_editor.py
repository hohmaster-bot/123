"""Package 87B B-1.14, the correction of the owner: a ready character has no gifts, the editor mode changes everything of
the list for nothing, up and down. Every value goes through the form of the sheet editor or of a record, as the window does.
Run: python Wp_claude/tests/core/test_p87b_editor.py"""
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.abspath(os.path.join(HERE, "..", "..", "..")))
from _runner import Suite  # noqa: E402

from wp.app import forms  # noqa: E402
from wp.app import mastery_data as md  # noqa: E402
from wp.app import ui_data  # noqa: E402
from wp.app.session import Session  # noqa: E402
from wp.model import experience as xp  # noqa: E402
from wp.model import items as itm  # noqa: E402
from wp.model import mastery as mst  # noqa: E402

S = Suite("test_p87b_editor")
TMP = tempfile.mkdtemp(prefix="wp_p87be_")
FIST = "unarmed_combat"


def hero(tag):
    s = Session(os.path.join(TMP, tag, "c"), os.path.join(TMP, tag, "u"))
    s.new_player("Editor")
    s.set_editor_mode(True)
    return s


def put(s, form, oid="", **raws):
    out = forms.apply(s, form, {k.replace("__", ":"): v for k, v in raws.items()}, oid)
    assert out and all(r.ok for r in out), [(r.reason, r.params) for r in out]


def sheet(field, up, down, get):
    """(after "up", after "down", the training did not change) of one field of the sheet editor."""
    s = hero(field.replace(":", "_"))
    before = s.character.training
    put(s, "sheet", **{field.replace(":", "__"): up})
    a = get(s.character)
    put(s, "sheet", **{field.replace(":", "__"): down})
    return a, get(s.character), field == "training" or s.character.training == before


for _field, _up, _down, _get, _want in (
        ("ability:str:base", "14", "9", lambda c: c.ability("str").base, (14, 9)),
        ("hp_bonus", "6", "1", lambda c: c.hp_bonus, (6, 1)),
        ("base_slots", "9", "2", lambda c: c.base_slots, (9, 2)),
        ("reactions", "4", "1", lambda c: c.reactions, (4, 1)),
        ("armor_grade", "heavy", "none", lambda c: c.armor_grade, ("heavy", "none")),
        ("shield_grade", "tower", "none", lambda c: c.shield_grade, ("tower", "none")),
        ("professionalism", "3", "1", lambda c: c.professionalism, (3, 1)),
        ("training", "700", "20", lambda c: c.training, (700, 20)),
        ("coins", "50", "3", lambda c: c.coins, (50, 3)),
        ("course:ot", "2", "0", lambda c: c.attention_courses.get("ot", 0), (2, 0)),
        ("languages", "Elvish, Orcish", "Orcish", lambda c: [x.name for x in c.languages], (["Elvish", "Orcish"], ["Orcish"])),
        ("native_languages", "Elvish", "", lambda c: [(x.name, x.native) for x in c.languages],
         ([("Elvish", True)], [("Elvish", False)])),
        ("seeds", "One, Two", "Two", lambda c: [x.name for x in c.seeds], (["One", "Two"], ["Two"])),
        ("sprouted_seeds", "One", "", lambda c: [(x.name, x.sprouted) for x in c.seeds], ([("One", True)], [("One", False)]))):
    S.case(_field, "the sheet editor: up and down for nothing", _want + (True,))(
        lambda f=_field, u=_up, d=_down, g=_get: sheet(f, u, d, g))


@S.case("experience", "added and taken away", (120, 70))
def _():
    s = hero("xp")
    put(s, "sheet", xp_add="120")
    a = xp.total(s.character)
    put(s, "sheet", xp_add="-50")
    return a, xp.total(s.character)


@S.case("skill", "ranks and the tier of a skill by hand", (("advanced", 4), ("normal", 1), 0))
def _():
    s = hero("skill")
    name = s.character.skills[0].name          # every hero has the skills of the rules
    get = lambda: next((x.tier, x.ranks) for x in s.character.skills if x.name == name)      # noqa: E731
    was = s.character.training
    put(s, "skills", name, tier="advanced", ranks="4")
    a = get()
    put(s, "skills", name, tier="normal", ranks="1")
    return a, get(), s.character.training - was


@S.case("mastery", "the list \"Level\": 6, then 2", (6, 2, True))
def _():
    s = hero("mastery")
    was, out = s.character.training, []
    for want in (6, 2):
        _level, below = md.own_level(s, FIST)
        assert s.dispatch("set_mastery", grades=want - below, **md.node_params(s, FIST)).ok
        out.append(mst.level(s.character, FIST))
    return out[0], out[1], s.character.training == was


@S.case("spell", "a spell added, its upgrades written and taken away, the spell removed", ([("Faster", 1, 0)], [], 0, True))
def _():
    s = hero("spell")
    was = s.character.training
    eid = ui_data.catalog_rows(s, "spells")[0][0]
    assert s.dispatch("catalog_add", **ui_data.take_params(s, "spells", eid)).ok
    spid = s.character.spells[0].spid
    get = lambda: [(u.name, u.slots, u.metamagic) for u in s.character.spells[0].upgrades]      # noqa: E731
    put(s, "spells", spid, upgrades=[{"_id": "", "name": "Faster", "slots": "1", "metamagic": "0"}])
    a = get()
    put(s, "spells", spid, upgrades=[])
    b = get()
    assert s.dispatch("remove_taken", collection="spells", oid=spid).ok
    return a, b, len(s.character.spells), s.character.training == was


@S.case("qualification", "the bought level of a thing by hand", (2, 0))
def _():
    s = hero("qual")
    assert s.dispatch("catalog_add", **ui_data.take_params(s, "weapons", "dagger")).ok
    iid = s.character.items[-1].iid
    put(s, "items", iid, qualification_n="3", qualification_bought="2")
    a = itm.qualification_level(s.character.item(iid))
    put(s, "items", iid, qualification_bought="0")
    return a, itm.qualification_level(s.character.item(iid))


@S.case("trainings", "a training added, its units by hand up and down, removed", (1, 5, 2, 0, True))
def _():
    s = hero("tr")
    was = s.character.training
    tid = next(t[0] for t in s.view("trainings") if not ui_data.catalog_entry(s, "trainings", t[0]).get("purchase"))
    assert s.dispatch("catalog_add", **ui_data.take_params(s, "trainings", tid)).ok
    get = lambda: sum(t.units for t in s.character.trainings)      # noqa: E731
    out = [get()]
    for n in ("5", "2"):
        put(s, "trainings", tid, units=n)
        out.append(get())
    assert s.dispatch("remove_taken", collection="trainings", oid=tid).ok
    return tuple(out) + (get(), s.character.training == was)


@S.case("abilities", "a feat, an ability of a race and of a class, a maneuver, a thing: added and removed for nothing",
        (0, 0, 0, 0, True))
def _():
    s = hero("abil")
    was = (s.character.training, s.character.coins, len(s.character.feats), len(s.character.items))
    for kind, eid in (("feats", ""), ("race_abilities", ""), ("class_abilities", "otst_sonic")):
        eid = eid or ui_data.catalog_rows(s, kind)[0][0]
        assert s.dispatch("catalog_add", **ui_data.take_params(s, kind, eid)).ok, kind
        assert s.dispatch("remove_taken", collection="feats", oid=s.character.feats[-1].fid).ok
    assert s.dispatch("catalog_add", **ui_data.take_params(s, "weapons", "dagger")).ok
    assert s.dispatch("remove_taken", collection="items", oid=s.character.items[-1].iid).ok
    n = len(s.character.maneuvers)
    assert s.dispatch("add_maneuver", name="Mine").ok
    assert s.dispatch("remove_maneuver", mid=s.character.maneuvers[-1].mid).ok
    ch = s.character
    return (ch.training - was[0], ch.coins - was[1], len(ch.feats) - was[2], len(ch.items) - was[3], len(ch.maneuvers) == n)


if __name__ == "__main__":
    sys.exit(S.run())
