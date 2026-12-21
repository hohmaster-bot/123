"""Package 75 A (owner 2026-12-21: "the design is a thing of its own ... every character has its own; the things are never
copied"): the design profiles without a window (wp/settings/designs.py, wp/app/designs.py). Numbers by hand.
Run: python Wp_claude/tests/storage/test_pkg75a.py"""
import json
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402

from wp.app.session import Session  # noqa: E402
from wp.settings import designs  # noqa: E402
from wp.settings import store as st  # noqa: E402

S = Suite("test_pkg75a")
CELL = {"kind": "command", "id": "undo", "name": "x"}
SPELL = {"kind": "spell", "id": "shield", "name": "Shield"}


def fresh(*names):
    d = tempfile.mkdtemp(prefix="wp_p75_")
    s = Session(os.path.join(d, "c"), os.path.join(d, "u"))
    os.makedirs(s.characters_dir)
    os.makedirs(s.user_dir)
    for n in names:
        s.new(n)
    return s


def look(s, font=None, cells=None, layout=None):
    if font:
        assert s.settings("settings_set", key="font_size", value=font).ok
    fields = {k: v for k, v in (("quick_cells", cells), ("quick_layout", layout)) if v is not None}
    if fields:
        assert s.settings("profile_set", mode="classic", pid=s.profile("classic")["id"], **fields).ok


def shown(s):
    p = s.profile("classic")
    return s.setting("font_size"), p["quick_cells"], tuple(c.get("id", "") for c in p.get("quick_layout", ()))


def _two():
    s = fresh("A", "B")
    look(s, 20, 6, [SPELL])
    s.open("A")
    look(s, 15, 12, [CELL])
    out = [shown(s)]
    s.open("B")
    out.append(shown(s))
    again = Session(s.characters_dir, s.user_dir)          # the program was closed and opened again
    again.open("A")
    out.append(shown(again))
    again.open("B")
    return tuple(out + [shown(again)])


S.case("a-own", "two characters keep their own sizes and cells, also after a restart",
       ((15, 12, ("undo",)), (20, 6, ("shield",)), (15, 12, ("undo",)), (20, 6, ("shield",))))(_two)


def _load():
    s = fresh("A", "B")
    look(s, 20, 6, [SPELL])
    s.settings("settings_set", key="pool_order", value=["b_pool"])
    s.settings("settings_set", key="resource_size", value={"hp": [240, 30], "balance": [240, 9]})
    s.open("A")
    look(s, 15, 12, [CELL])
    ch, log = s.character, len(s.character.log)
    r = s.settings("design_load", character="B")
    out = r.ok, shown(s), tuple(s.setting("resource_size")["hp"]), tuple(s.setting("pool_order")), s.character == ch, \
        len(s.character.log) - log
    s.open("B")
    return out + (shown(s),)


S.case("a-load", "loading the profile of B: its sizes (font 20, 6 cells, the HP flask 30 px), not its cells, not its pool order, "
       "nothing of the character; B stays", (True, (20, 6, ("undo",)), (240, 30), (), True, 0, (20, 6, ("shield",))))(_load)


def _old_file():
    """A settings file of the versions before: one profile, no designs; two character files."""
    s = fresh("A", "B")
    look(s, 17, 10, [CELL])
    path = os.path.join(s.user_dir, st.FILE)
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    for k in ("designs", "design", "owners", "owner"):
        data.pop(k)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f)
    s = Session(s.characters_dir, s.user_dir)
    s.open("A")
    first = shown(s)
    look(s, 12, 4)
    s.open("B")
    return first, shown(s), len(s.designs_view()["designs"])


S.case("a-migrate", "the one layout of the old file becomes the profile of each character, its own copy: A 17 -> 12, B stays 17",
       ((17, 10, ("undo",)), (17, 10, ("undo",)), 2))(_old_file)


def _commands():
    s = fresh("A", "B")
    look(s, 20)
    out = [s.settings("design_copy", name="Big").info["id"]]
    out.append(s.settings("design_delete", did="b").reason)
    s.open("A")
    out += [s.settings("design_choose", did="big").ok, s.setting("font_size")]
    look(s, 21)
    s.open("B")
    out += [s.setting("font_size"), s.settings("design_delete", did="big").reason, s.settings("design_delete", did="a").ok,
            s.settings("design_rename", did="big", name="Huge").ok]
    return tuple(out + [tuple(d[1] for d in s.designs_view()["designs"])])


S.case("a-commands", "copy, choose, rename, delete; a used profile is not deleted; a change goes to the chosen one only",
       ("big", "design_used", True, 20, 20, "design_used", True, True, ("B", "Huge")))(_commands)


def _shared():
    """A and B use one profile: a change is seen by both; loading into B gives B its own copy, A keeps the shared one."""
    s = fresh("A", "B", "C")
    look(s, 30)
    s.open("B")
    s.settings("design_choose", did="a")
    look(s, 18)
    s.open("A")
    out = [s.setting("font_size")]
    s.open("B")
    s.settings("design_load", character="C")
    out.append(s.setting("font_size"))
    s.open("A")
    return tuple(out + [s.setting("font_size")])


S.case("a-shared", "a shared profile: 18 for both; B loads C's -> 30, A stays 18", (18, 30, 18))(_shared)


def _files():
    s = fresh("A")
    look(s, 22, 5, [CELL])
    s.new("A2", character=s.character)                     # "Save as": the same character under another name
    out = [shown(s)]
    s.rename("A", "Z")
    s.open("Z")
    out.append(shown(s))
    s.delete("A2")
    s.new("N")                                             # a new one: the shipped look (package 76), no cells
    return tuple(out + [shown(s), tuple(sorted(s.app.owners))])


S.case("a-files", "Save as takes the look and the cells, a rename keeps them, a new character starts with the shipped look (Q516)",
       ((22, 5, ("undo",)), (22, 5, ("undo",)), (13, 8, ()), ("N", "Z")))(_files)


def _broken():
    data = {"kind": st.KIND, "format": st.FORMAT, "designs": [{"id": "a", "name": "A"}, 5, {"id": 3}],
            "owners": {"A": {"design": "a"}, "B": {"design": "gone"}, "C": 1}, "design": "x", "owner": "B"}
    app = st.from_data(data)
    app = designs.enter(app, "A", ("A", "B"))
    return tuple(d["id"] for d in app.designs), app.owner, st.get(app, "font_size"), tuple(sorted(app.owners))


S.case("a-broken", "a damaged file: broken records dropped, the characters open with a whole profile",
       (("a", "b"), "A", 13, ("A", "B")))(_broken)

if __name__ == "__main__":
    sys.exit(S.run())
