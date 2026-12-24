"""Package 84 part 0.9 (RULES/weapons.md "A group follows its catalog"): one chain without taking the knife off. The
group gets a technique, its level changes, its name changes, it goes and comes back; the knife changes its group and
back; the level of the group changes. After each step the attack list, the maneuver list, the outer circle of the wheel
and the quick panel say the same. Run: python Wp_claude/tests/model/test_p84f.py"""
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, ROOT)

from _runner import Suite  # noqa: E402

from wp.app import attack_rows as ar  # noqa: E402
from wp.app import quick_cells as qc  # noqa: E402
from wp.app import radial_ways as rw  # noqa: E402
from wp.app import ui_data  # noqa: E402
from wp.app.session import Session  # noqa: E402
from wp.i18n import i18n  # noqa: E402
from wp.model.character import Item  # noqa: E402

S = Suite("test_p84f")
TMP = tempfile.mkdtemp(prefix="wp_p84f_")
KNIFE = Item("dg", "Knife", kind="weapon", groups=("contact",), hands=1, damage_medium="1d4", carried=True,
             in_hands=True, wkind="stiletto", source="catalog:stiletto")
GID = "contact"
SWEEP = "contact.sweep"


def tr(key, **kw):
    return i18n.t(key, "en", **kw)


def hero(tag):
    s = Session(os.path.join(TMP, tag, "characters"), os.path.join(TMP, tag, "settings"))
    s.new("Actor")
    s.set_editor_mode(True)
    assert s.dispatch("add_entry", collection="items", record=KNIFE).ok
    r = s.dispatch("add_attack", iid="dg", group=GID, grip="one")
    assert r.ok, r.reason
    r = s.dispatch("set_mastery", wid=GID, grades=0, entry=ui_data.catalog_entry(s, "weapon_groups", GID))
    assert r.ok, r.reason
    return s


def technique(s, name="Sweep", level=0):
    rows = [{"id": "sweep", "name": name, "level": level}] if name else []
    r = s.catalog_command("weapon_groups", "catalog_edit_entry", eid=GID, granted_maneuvers=rows)
    assert r.ok, r.reason


def seen(s):
    """(the group of the knife's attack, the technique's name in the list or None, is it open, its name in the wheel,
    its quick cell is gone)."""
    rows = ar.rows(s)
    knife = next(x for x in rows if x["kind"] == "attack" and x["weapon"] == "dg")
    got = next((x for x in rows if x["kind"] == "maneuver" and x["id"] == SWEEP), None)
    ways = rw.of(s, tr, {"kind": "attack", "id": knife["id"], "name": ""})
    wheel = next((w.name for w in ways if SWEEP in w.do), None)
    cell = qc.state(s, tr, "en", {"kind": "maneuver", "id": SWEEP, "name": "Sweep"})
    return (knife["group"], got and got["name"], bool(got and got["available"]), wheel, cell.gone)


@S.case("chain", "added: everywhere; level 4: listed, closed; renamed; removed; back; other group and back", (
        ("contact", "Sweep", True, "Sweep", False),
        ("contact", "Sweep", False),
        ("Sweeper", "Sweeper", False),
        (None, None, True),
        ("contact", "Sweep", True, "Sweep", False),
        ("knives", None),
        ("contact", "Sweep", True, "Sweep", False),
        "contact"))
def _():
    s = hero("chain")
    technique(s)
    out = [seen(s)]
    technique(s, level=4)
    out.append(seen(s)[:3])
    technique(s, "Sweeper")
    got = seen(s)
    out.append((got[1], got[3], got[4]))
    technique(s, "")
    got = seen(s)
    out.append((got[1], got[3], got[4]))
    technique(s)
    out.append(seen(s))
    assert s.dispatch("edit_entry", collection="items", oid="dg", groups=("knives",)).ok
    got = seen(s)
    out.append((got[0], got[3]))
    assert s.dispatch("edit_entry", collection="items", oid="dg", groups=("contact",)).ok
    out.append(seen(s))
    out.append(s.character.attacks[0].group)        # nothing in the file was lost
    return tuple(out)


@S.case("undo", "undo of an earlier step does not bring the old group definition back", ("Sweeper", "Sweeper"))
def _():
    s = hero("undo")
    technique(s)
    assert s.dispatch("edit_entry", collection="items", oid="dg", name="Blade").ok
    technique(s, "Sweeper")
    a = seen(s)[1]
    assert s.undo().ok
    return a, seen(s)[1]


def lines_of(s, name):
    """The follow lines of the file as it was saved."""
    from wp.app import files
    ch = files.load(s.characters_dir, name, s._sub())
    return sum(1 for e in ch.log if e.command == "follow_groups")


@S.case("closed", "changed while the character was closed: read on open with one journal line; a group never touched "
        "by the player is not read", ("Sweeper", 1, False))
def _():
    s = hero("closed")
    technique(s)
    s.save()
    name = s.name
    s.close()
    technique(s, "Sweeper")
    before = lines_of(s, name)
    s.open(name)
    lines = sum(1 for e in s.character.log if e.command == "follow_groups") - before
    changed = seen(s)[1], lines
    s.save()
    s.open(name)
    return changed + (s.dirty_since is not None,)


if __name__ == "__main__":
    sys.exit(S.run())
