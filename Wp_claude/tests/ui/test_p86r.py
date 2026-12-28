"""Package 86 R through the WINDOW: "Where rolls go", the mark "Roll20" (main window and Lite), the throw from the one
place of copying, the messages, "Check". The browser is a fake of the test (the real ones: tests/app/test_p86_roll20.py).
Run: python Wp_claude/tests/ui/test_p86r.py"""
import collections
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402
import old_rolls  # noqa: E402,F401  the exact lines of the old look

import _p74_kit as kit  # noqa: E402

from wp.roll20 import browsers as br  # noqa: E402
from wp.roll20 import client as cl  # noqa: E402
from wp.roll20 import worker as wk  # noqa: E402
from wp.ui import roll_copy as rc  # noqa: E402

from _p75_kit import lite, settle  # noqa: E402
from test_p79be import Box, strong  # noqa: E402

S = Suite("test_p86r")


class Fake:
    """The thread of the browser: what it was given, and the state the test says."""

    def __init__(self, browser):
        self.bid, self.jobs, self.results, self.state, self.stopped = browser.bid, [], collections.deque(), cl.CLOSED, False

    def put(self, job, lines=(), tag=None):
        self.jobs.append((job, tuple(lines), tag))

    def stop(self, wait_s=0):
        self.stopped = True


def window(tag, target="roll20"):
    s, w = strong(tag)
    w.roll20.found = [br.Browser("edge", "Edge", "e.exe", "chromium"), br.Browser("firefox", "Firefox", "f.exe", "firefox")]
    w.roll20.made = []
    w.roll20.make = lambda b: (w.roll20.made.append(Fake(b)), w.roll20.made[-1])[1]
    if target:
        w.set_setting("roll_target", target)
        kit.settle()
    return s, w


def answer(w, job, tag, kind, facts=None):
    w.roll20.worker.results.append((job, tag, cl.Result(kind, facts or {})))
    w.roll20.tick()


@S.case("default", "as before: the choice is Copy; no thread, no mark, a copy says Copied",
        ("copy", False, True, 0, "\u0421\u043a\u043e\u043f\u0438\u0440\u043e\u0432\u0430\u043d\u043e: X"))
def _():
    s, w = window("r-default", "")
    rc.put(w, "/r 1d20+1", "X")
    return (s.setting("roll_target"), w.roll20.on(), w.roll20.worker is None and w.roll20.corner.isHidden(),
            len(w.roll20.made), w.messages[-1])


@S.case("throw", "one press = one throw of the copied lines; the clipboard is filled; the message says what was thrown",
        ([("throw", ("/r 1d20+3 \\ Saw", "/r 1d8 \\ Saw"), "Saw 1d20+3")], "/r 1d20+3 \\ Saw\n/r 1d8 \\ Saw",
         "\u0411\u0440\u043e\u0448\u0435\u043d\u043e \u0432 Roll20: Saw 1d20+3"))
def _():
    s, w = window("r-throw")
    rc.put(w, "/r 1d20+3 \\ Saw\n/r 1d8 \\ Saw", "Saw 1d20+3")
    jobs = list(w.roll20.worker.jobs)
    answer(w, wk.THROW, "Saw 1d20+3", cl.OK)
    return jobs, w.clipboard.text, w.messages[-1]


@S.case("places", "a save and a skill go through the same place", [("throw", 1), ("throw", 1)])
def _():
    s, w = window("r-places")
    rc.copy_check(w, "fort", "Fort")
    skill = "skill:" + s.view("skills")[0]["id"] if isinstance(s.view("skills"), list) else "ref"
    rc.copy_check(w, skill, "Skill")
    return [(job, len(lines)) for job, lines, _tag in w.roll20.worker.jobs]


@S.case("not-possible", "closed, no game, no chat: Copied, open the game; unsure: look at the chat",
        ("\u0421\u043a\u043e\u043f\u0438\u0440\u043e\u0432\u0430\u043d\u043e. Roll20: \u043e\u0442\u043a\u0440\u043e\u0439\u0442\u0435 \u0438\u0433\u0440\u0443", True, True, True))
def _():
    s, w = window("r-not")
    texts = []
    for kind in (cl.SHUT, cl.NO_TAB, cl.NO_CHAT, cl.UNSURE):
        rc.put(w, "/r 1d20", "X")
        answer(w, wk.THROW, "X", kind)
        texts.append(w.messages[-1])
    return texts[0], texts[1] == texts[0], texts[2] == texts[0], "\u0447\u0430\u0442" in texts[3]


@S.case("mark", "grey closed, yellow open the game, green ready, with the word in the hover; a press opens",
        ([("closed", True), ("no_game", True), ("ready", True)], [("open", (), None)]))
def _():
    s, w = window("r-mark")
    out = []
    words = {"closed": "\u0437\u0430\u043a\u0440\u044b\u0442", "no_game": "\u043e\u0442\u043a\u0440\u043e\u0439\u0442\u0435", "ready": "\u0433\u043e\u0442\u043e\u0432"}
    for state in (cl.CLOSED, cl.NO_GAME, cl.READY):
        w.roll20.worker.state = state
        w.roll20.tick()
        b = w.roll20.corner
        out.append((b.property("state"), words[state] in b.toolTip() and not b.isHidden()))
    w.roll20.corner.click()
    return out, w.roll20.worker.jobs


@S.case("lite", "Lite has the mark too, and a roll in Lite is thrown and said there",
        (False, "ready", 1, True))
def _():
    s, w, mode = lite("r-lite")
    w.clipboard = Box()
    w.roll20.found = [br.Browser("edge", "Edge", "e.exe", "chromium")]
    w.roll20.make = Fake
    w.set_setting("roll_target", "roll20")
    settle()
    b = mode.lite.bar.roll
    w.roll20.worker.state = cl.READY
    w.roll20.tick()
    rc.put(w, "/r 1d20", "X")
    n = len(w.roll20.worker.jobs)
    answer(w, wk.THROW, "X", cl.OK)
    said = mode.lite.bar.message.text()
    out = (b.isHidden(), b.property("state"), n, "Roll20: X" in said)
    mode.leave()
    return out


@S.case("settings", "Settings, Rolls: the part of Roll20 shows only when chosen; the browser list; another browser = "
        "another thread; back to Copy stops it", (False, True, ["Edge", "Firefox"], ["edge", "firefox"], True, True, True))
def _():
    s, w = window("r-set", "")
    w.resize(1366, 768)
    from wp.ui import page_window
    page_window.open_page(w, "settings")
    kit.settle()
    box = w.page_windows["settings"].page.rolls
    before = not box.roll20.isHidden()
    box.target.setCurrentIndex(box.target.findData("roll20"))
    box.target.activated.emit(box.target.currentIndex())
    kit.settle()
    names = [box.browser.itemText(i).split(":")[0] for i in range(box.browser.count())
             if box.browser.model().item(i).isEnabled()]           # package 87A: all five are listed, the others grey
    shown = not box.roll20.isHidden()
    box.browser.setCurrentIndex(box.browser.findData("firefox"))
    box.browser.activated.emit(box.browser.currentIndex())
    kit.settle()
    bids = [f.bid for f in w.roll20.made]
    first_stopped = w.roll20.made[0].stopped
    w.set_setting("roll_target", "copy")
    kit.settle()
    return before, shown, names, bids, first_stopped, w.roll20.made[-1].stopped, box.roll20.isHidden()


@S.case("check", "Check throws one line and says the facts in words", ([("check", ("WipeFinder [[1d20 ]]",), None)], True, True))
def _():
    s, w = window("r-check")
    w.roll20.check()
    jobs = list(w.roll20.worker.jobs)
    answer(w, wk.CHECK, None, cl.OK, {"field": 1, "button": 1, "messages": 4, "after": 5})
    ok = "4" in w.roll20.facts and "5" in w.roll20.facts
    answer(w, wk.CHECK, None, cl.NO_TAB)
    return jobs, ok, "app.roll20.net/editor" in w.roll20.facts


if __name__ == "__main__":
    sys.exit(S.run())
