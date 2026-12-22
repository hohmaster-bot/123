"""Package 76 A, B (owner: "a combination or just one key that always triggers what the player needs"; warn, never block): the
key table and the pages of Lite without a window (wp/settings/keys.py, wp/settings/lite.py, wp/app/key_table.py).
Run: python Wp_claude/tests/storage/test_pkg76a.py"""
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402

from wp.app import key_table as kt  # noqa: E402
from wp.app import lite_data as ld  # noqa: E402
from wp.app.session import Session  # noqa: E402

S = Suite("test_pkg76a")


def fresh(*names):
    d = tempfile.mkdtemp(prefix="wp_p76_")
    s = Session(os.path.join(d, "c"), os.path.join(d, "u"))
    os.makedirs(s.characters_dir)
    os.makedirs(s.user_dir)
    for n in names or ("A",):
        s.new(n)
    return s


def ids(s):
    return [p["id"] for p in ld.pages(s)]


@S.case("defaults", "F2, F3, F4 = the three pages; Ctrl+Shift+1 ... 0 = the first ten cells of row 1, the second row has no keys",
        (["F2", "F3", "F4"], ["Ctrl+Shift+%d" % (n % 10) for n in range(1, 11)], ""))
def _():
    s = fresh()
    return ([kt.key_of(s, "page:" + p) for p in ids(s)], [kt.key_of(s, "cell:1:%d" % n) for n in range(1, 11)],
            kt.key_of(s, "cell:2:1"))


@S.case("set-reset", "a key is kept only when it differs from the default; \"\" = no key; reset gives the default back; the keys are the "
        "program's: another character has the same", ("F7", {"page:skills": "F7", "fold": ""}, "F7", "F3", {}))
def _():
    s = fresh("A", "B")
    s.settings("key_set", action="page:skills", key="F7")
    s.settings("key_set", action="fold", key="")
    s.settings("key_set", action="page:doll", key="F4")
    now, own = kt.key_of(s, "page:skills"), dict(s.app.values["hotkeys"])
    s.open("A")
    other = kt.key_of(s, "page:skills")
    s.settings("key_reset", action="page:skills")
    back = kt.key_of(s, "page:skills")
    s.settings("keys_reset")
    return now, own, other, back, dict(s.app.values.get("hotkeys", {}))


@S.case("double", "the doll on F2 as well: allowed; both rows name the other one, the page Boj (above in the table) works; Alt+Ctrl+H is "
        "the same key as Ctrl+Alt+H; F2 of the full window is no conflict", (True, ("page:combat", True), ("page:doll", False),
                                                                              ("fold", True), None, ["page:combat", "menu:attacks"]))
def _():
    s = fresh()
    ok = s.settings("key_set", action="page:doll", key="F2").ok
    first, second = kt.double(s, "page:doll"), kt.double(s, "page:combat")
    s.settings("key_set", action="page:skills", key="Alt+Ctrl+H")
    return (ok, first, second, kt.double(s, "page:skills"), kt.double(s, "sheet"),
            [a for a, k in kt.wanted(s, True, False).items() if k == "F2"])


@S.case("bad", "an unknown action and a key that is no key are refused", ("not_allowed", "bad_hotkey"))
def _():
    s = fresh()
    return s.settings("key_set", action="dance", key="F5").reason, s.settings("key_set", action="fold", key="Ctrl+").reason


@S.case("pages", "a page added, renamed, moved to the front, removed; its key goes with it; the last page stays",
        ("page_1", ["page_1", "combat", "skills", "doll"], "Magic", {}, "last_page"))
def _():
    s = fresh()
    pid = s.settings("lite_page_add", name="Spells").info["id"]
    s.settings("lite_page_rename", pid=pid, name=" Magic ")
    s.settings("lite_page_move", pid=pid, step=-9)
    order, name = ids(s), ld.pages(s)[0]["name"]
    s.settings("key_set", action="page:" + pid, key="F5")
    for p in order[:3] + ["spells"]:          # package 80: the shipped page of the spells is the fourth one
        s.settings("lite_page_remove", pid=p)
    return pid, order, name, dict(s.app.values.get("hotkeys", {})), s.settings("lite_page_remove", pid="doll").reason


@S.case("key-of-another", "the key of a removed page stays while the design of another character still has that page", ("F9", ""))
def _():
    s = fresh("A", "B")
    pids = []
    for name in ("A", "B"):
        s.open(name)
        s.settings("design_copy", did=s.app.design, name="own " + name)
        s.settings("design_choose", did=next(d["id"] for d in s.app.designs if d["name"] == "own " + name))
        pids.append(s.settings("lite_page_add", name="X").info["id"])
    s.settings("key_set", action="page:page_1", key="F9")
    assert pids == ["page_1", "page_1"]
    s.settings("lite_page_remove", pid="page_1")
    kept = kt.key_of(s, "page:page_1")
    s.open("A")
    s.settings("lite_page_remove", pid="page_1")
    return kept, kt.key_of(s, "page:page_1")


@S.case("panels", "the panels of a page: each once, in the order given; an unknown one is refused; a panel taken off forgets its place, "
        "the place of the quick panel is one for all pages", (("doll", "attacks", "quick"), "not_allowed", ["quick", "skills/doll"]))
def _():
    s = fresh()
    s.settings("lite_panels", pid="skills", panels=["doll", "attacks", "doll", "quick"])
    got = ld.pages(s)[1]["panels"]
    bad = s.settings("lite_panels", pid="skills", panels=["mirror"]).reason
    for plate in ("skills/doll", "skills/attacks", "quick"):
        s.settings("lite_place", plate=plate, rect=[10, 10, 300, 0])
    s.settings("lite_panels", pid="skills", panels=["doll"])
    return tuple(got), bad, sorted(s.profile("lite")["plates"])


sys.exit(S.run())
