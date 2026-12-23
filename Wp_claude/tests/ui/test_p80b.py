"""Package 80 part 0b.3 through the window: opening a character of a newer version asks "open a copy / cancel"; the copy
is named <name> (old version) and the newer file keeps every byte.
Run: python Wp_claude/tests/ui/test_p80b.py"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402

import _p74_kit as kit  # noqa: E402

from wp.model.character import Character  # noqa: E402
from wp.storage import character_io as cio  # noqa: E402

S = Suite("test_p80b")


def with_later(tag):
    s, w, _panel = kit.hero(tag)
    data = json.loads(cio.dumps(Character(name="Far", level=4)))
    data["app"] = "2099.01.01"
    path = os.path.join(s.characters_dir, "Far.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f)
    with open(path, "rb") as f:
        return s, w, path, f.read()


def raw(path):
    with open(path, "rb") as f:
        return f.read()


@S.case("cancel", "the question of the newer file: cancel = the open character stays, nothing is written", (
        False, True, True, ["Far"]))
def _():
    s, w, path, before = with_later("cancel")
    mine = s.name
    w.answer = False
    opened = w.files.open_name("Far")
    asked = w.messages[-1] == w.tr("reason.newer_file")
    return opened, asked, s.name == mine and raw(path) == before, [n for n in s.list_characters() if n.startswith("Far")]


@S.case("copy", "open a copy: <name> (old version) is the open character; the newer file is not touched", (
        True, "Far (\u0441\u0442\u0430\u0440\u0430\u044f \u0432\u0435\u0440\u0441\u0438\u044f)", 4, True))
def _():
    s, w, path, before = with_later("copy")
    w.answer = True
    opened = w.files.open_name("Far")
    return opened, s.name, s.character.level, raw(path) == before


@S.case("start-once", "the start of the program: the last character is the demo of a newer version and the player cancels: "
        "asked once, a new demo is made beside it", (1, True))
def _():
    from wp.ui import app as program
    from wp.ui import demo
    base = demo.load()["name"]
    s, w, path, before = with_later("start")
    newer = os.path.join(s.characters_dir, base + ".json")
    os.replace(path, newer)
    w.set_setting("last_character", base)
    asked = []
    w.ask_copy = lambda text: asked.append(text) or False
    program.start_character(w)
    return len(asked), raw(newer) == before and s.name != base


if __name__ == "__main__":
    sys.exit(S.run())
