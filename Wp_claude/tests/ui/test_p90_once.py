"""Package 90: what stood still under the random mouse. A thing is counted / read ONCE for one opening, not again for every line:
the catalog of the statuses for the list of a quick cell (it was read 237 times), the rows of the attacks for the wheel (10 times).
Run: python Wp_claude/tests/ui/test_p90_once.py"""
import io
import json
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "core"))
sys.path.insert(0, os.path.join(HERE, "..", "live"))
import _p74_kit as kit  # noqa: E402
from _runner import Suite  # noqa: E402
import p90_heroes  # noqa: E402
from test_p79be import strong  # noqa: E402

from wp.app import attack_rows as ar  # noqa: E402
from wp.catalog import store as cs  # noqa: E402
from wp.ui.quick_chooser import QuickChooser  # noqa: E402

S = Suite("test_p90_once")


def world(tag, hid):
    s, w = strong(tag)
    s.new("H", p90_heroes.build(hid))
    w.character_changed()
    kit.settle()
    return s, w


@S.case("list", "the list of a quick cell opened twice reads no catalog file twice", True)
def _():
    s, w = world("list", "witch")
    read, real = [], cs.load
    cs._SHIPPED.clear()
    cs.load = lambda path: read.append(path) or real(path)
    try:
        for _i in range(2):
            QuickChooser(w, s, w.tr).close()
    finally:
        cs.load = real
    return len(read) > 0 and len(read) == len(set(read))


@S.case("rows", "the rows of the attacks: asked five times, counted once; a row handed out may be changed without harm", (1, True))
def _():
    s, _w = world("rows", "renegade")
    done, real = [], ar.attack_rows
    ar.attack_rows = lambda ch, *a: done.append(1) or real(ch, *a)
    from wp.model import cache
    cache.clear()
    try:
        got = [ar.rows(s) for _i in range(5)]
        got[0][0]["name"] = "spoiled"
        clean = ar.rows(s)[0]["name"] != "spoiled"
    finally:
        ar.attack_rows = real
        cache.clear()
    return len(done), clean


@S.case("demo", "the demo hero: the window is drawn at the end, not after each step; it shows the hero, and listens again", (True, True, True))
def _():
    s, w = world("demo", "witch")
    b = w.blocks["tabs"]
    done, real = [], b.refresh
    b.refresh = lambda *a: done.append(1) or real(*a)
    w.files.new_demo()
    few, awake = len(done) <= 3, not w.asleep
    n = len(done)
    s.dispatch("set_character_name", name="Zed")
    return few, awake, len(done) > n and "Zed" in w.windowTitle()


@S.case("look", "the look file is read once for many numbers", True)
def _():
    from wp.theme import qss
    first = qss.load_shell()
    return qss.load_shell() is first


@S.case("changed file", "a catalog file that changed is read again", (1, 2))
def _():
    was = cs.SHIPPED_DIR
    with tempfile.TemporaryDirectory() as d:
        cs.SHIPPED_DIR = d

        def put(*ids):
            with io.open(os.path.join(d, "feats.json"), "w", encoding="utf-8") as f:
                json.dump({"kind": "feats", "format": 1, "entries": [{"id": i, "name": i} for i in ids]}, f)
            return len(cs.load_shipped("feats").entries)
        try:
            return put("a"), put("a", "b")
        finally:
            cs.SHIPPED_DIR = was


if __name__ == "__main__":
    sys.exit(S.run())
