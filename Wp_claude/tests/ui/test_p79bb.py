"""Package 79b part B: an own style / weapon group made through the window brings maneuvers (from their level), stances and
resources; "add a maneuver to the group" on the Training tab; a shared weapon carries its group with the maneuvers.
Run: python Wp_claude/tests/ui/test_p79bb.py"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402

import _p74_kit as kit  # noqa: E402

from wp.app import attack_rows as ar  # noqa: E402
from wp.app import sharing  # noqa: E402
from wp.model import derived_view as dv  # noqa: E402
from wp.ui.create_dialog import open_view  # noqa: E402

from test_p70a import page  # noqa: E402
from test_p79ba import hero, item, make  # noqa: E402

S = Suite("test_p79bb")


def style(w, name="Own style", level=5, take=True):
    """The player's way: "Create... > Style": a maneuver from a level, a stance with +1 AC, a resource."""
    def boxes(d):
        form = d.boxes["@maneuvers"].add()
        form.name.setText("Lunge")
        form.level.setCurrentIndex(form.level.findData(level))
        form.fields.to_hit.setValue(2)
        form.accept()
        stance = d.boxes["@stances"].add()
        stance.name.setText("Guard")
        dlg = stance.effects.open()
        dlg.set_form(target="ac", value="1")
        assert dlg.act("add").ok, dlg.message.text()
        dlg.accept()
        stance.accept()
    d = make(w, "style", {"name": name}, take=take, boxes=boxes,
             rows=(("pools", {"name": "Spark", "max": "3"}),))
    return d.new_id


def weapon(w, s, gid, name="Own blade"):
    make(w, "weapon", {"name": name, "damage_medium": "1d8", "hands": "1"}, rows=(("groups", {"group": gid}),))
    iid = item(s, name).iid
    assert s.dispatch("equip_hands", iid=iid).ok
    return iid


def rows_of(s, iid):
    """The attack rows of the maneuvers."""
    return [r for r in ar.rows(s) if r.get("maneuver") or str(r.get("id", "")).startswith("maneuver")]


def maneuver(s):
    from wp.model import maneuver_view as mv
    return next(v for v in mv.maneuver_view(s.character) if v.name == "Lunge")


@S.case("taken", "the style on the sheet brings its maneuver, stance and resource, each from the group", True)
def _():
    s, w = hero("g-taken")
    gid = style(w)
    ch = s.character
    node = next(e for e in ch.weapons if e.gid == gid)
    m = ch.maneuvers[0]
    f = next(x for x in ch.feats if x.is_stance)
    p = next(x for x in ch.pools if x.name == "Spark")
    return (node.style and m.name == "Lunge" and m.required_group == gid and m.required_level == 5
            and m.required_tags == (gid,) and f.title == "Guard" and f.source == "group:" + gid
            and p.source.startswith("group:%s:" % gid) and p.current == 3)


@S.case("level", "below the level the maneuver is unavailable (\"Needs: Specialist 1\"), from it on +2 to hit",
        (("group_level_5",), False, True, 2))
def _():
    s, w = hero("g-level")
    gid = style(w)
    iid = weapon(w, s, gid)
    low = maneuver(s)
    s.set_editor_mode(True)                                   # the sheet editor sets the grades without paying
    assert s.dispatch("set_mastery", wid=gid, grades=5).ok
    high = maneuver(s)
    plain = next(e for e in high.weapons if e.item == iid).to_hit
    from wp.model import attack_view as av
    record = next((r for r in s.character.attacks if r.item == iid), None)
    from wp.model import records as rec
    record = record or rec.default_record(s.character, next(i for i in s.character.items if i.iid == iid))
    return (low.reasons, low.available, high.available, plain - av.attack(s.character, record).to_hit)


@S.case("edit", "the style edited in its form: the sheet follows (two maneuvers); the reason in words",
        (2, "\u041d\u0443\u0436\u0435\u043d \u0443\u0440\u043e\u0432\u0435\u043d\u044c: \u0421\u043f\u0435\u0446\u0438\u0430\u043b\u0438\u0441\u0442 1"))
def _():
    s, w = hero("g-edit")
    gid = style(w)
    d = open_view(w, "style", oid=gid)
    form = d.boxes["@maneuvers"].add()
    form.name.setText("Sweep")
    form.accept()
    assert d.save(), d.message.text()
    low = maneuver(s)
    return (len(s.character.maneuvers), w.tr("maneuver.reason." + low.reasons[-1]))


@S.case("stance", "the stance of the style works like a stance feat: +1 AC only while chosen", (0, 1))
def _():
    s, w = hero("g-stance")
    style(w)
    plain = hero("g-stance-plain")[0]
    idle = dv.ac(s.character)
    fid = next(x.fid for x in s.character.feats if x.is_stance)
    assert s.dispatch("set_active_stance", fid=fid).ok
    return (idle - dv.ac(plain.character), dv.ac(s.character) - idle)


@S.case("protected", "what the group brings is removed with the group only; the favorite mark is the player's",
        ("from_group", "from_group", "from_group", True, True))
def _():
    s, w = hero("g-protect")
    style(w)
    mid = s.character.maneuvers[0].mid
    fid = next(x.fid for x in s.character.feats if x.is_stance)
    a = s.dispatch("remove_maneuver", mid=mid).reason
    b = s.dispatch("edit_maneuver", mid=mid, to_hit=9).reason
    c = s.dispatch("remove_feat", fid=fid).reason
    ok = s.dispatch("edit_maneuver", mid=mid, favorite=True).ok
    s.dispatch("edit_maneuver", mid=mid, notes="x")
    return (a, b, c, ok, s.character.maneuvers[0].favorite)


@S.case("removed", "the group taken off: maneuver, stance, resource and the chosen stance go; undo brings them back",
        ((0, 0, 0, None), (1, 1, 1)))
def _():
    s, w = hero("g-remove")
    gid = style(w)
    fid = next(x.fid for x in s.character.feats if x.is_stance)
    assert s.dispatch("set_active_stance", fid=fid).ok
    s.set_editor_mode(True)                                   # taking a group off is sheet editing
    assert s.dispatch("remove_mastery", wid=gid).ok
    ch = s.character
    gone = (len(ch.maneuvers), len([x for x in ch.feats if x.is_stance]), len(ch.pools), ch.active_stance)
    s.undo()
    ch = s.character
    return (gone, (len(ch.maneuvers), len([x for x in ch.feats if x.is_stance]), len(ch.pools)))


@S.case("training-row", "Training tab: \"Maneuver to the group...\" on a shipped group: the catalog entry and the sheet",
        (True, "Trip strike", "group:contact", 5))       # 4 of Godbound (package 87D) and the new one
def _():
    s, w = hero("g-row")                                      # a new character has the group "Contact"
    panel = page(w, "training").mastery
    form = panel.add_maneuver("contact")
    form.name.setText("Trip strike")
    form.accept()
    m = s.character.maneuvers[0]
    from wp.app import create as cr
    entry = cr._entry(s, "weapon_groups", "contact")
    return ("contact" in panel.add_buttons, m.name, m.source, len(entry["granted_maneuvers"]))


@S.case("share", "a code of an own weapon carries its group with the maneuvers; another player takes it and has them",
        (True, ["Lunge"], True))
def _():
    s, w = hero("g-share")
    gid = style(w, take=False)
    make(w, "weapon", {"name": "Shared blade", "damage_medium": "1d8", "hands": "1"}, rows=(("groups", {"group": gid}),))
    code = sharing.item_code(s, item(s, "Shared blade").iid)
    other, ow = hero("g-share-other")
    result = sharing.import_code(other, code)
    from wp.app import create as cr
    got = cr._entry(other, "weapon_groups", gid)
    names = [m["name"] for m in (got or {}).get("granted_maneuvers", ())]
    assert cr.take(other, "weapon_groups", gid).ok              # the style that came with the weapon, taken
    return (result.ok, names, any(m.name == "Lunge" for m in other.character.maneuvers))


if __name__ == "__main__":
    sys.exit(S.run())
