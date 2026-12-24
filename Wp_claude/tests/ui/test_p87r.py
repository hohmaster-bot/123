"""Package 87A part R: settings of before a field was made. Each field in turn is taken out of the settings file, of the
Lite profile, of the main window's profile and of the design profile; then the main window, "Settings" and Lite open.
What is missing gets its shipped value in ONE place (wp/settings/store.py whole).
Run: python Wp_claude/tests/ui/test_p87r.py"""
import copy
import io
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402

from _p75_kit import lite, settle  # noqa: E402

from test_p79be import strong  # noqa: E402
from test_p86r import Fake  # noqa: E402

from wp.roll20 import browsers as br  # noqa: E402
from wp.ui.roll_box import RollBox  # noqa: E402
from wp.app.session import Session  # noqa: E402
from wp.settings import store as st  # noqa: E402
from wp.ui import lite_mode  # noqa: E402
from wp.ui.page_window import open_page  # noqa: E402
from wp.ui.window import MainWindow  # noqa: E402

S = Suite("test_p87r")
PART, PARTS = "--part", 6
NOT_HERE = "\u043d\u0435 \u043d\u0430\u0439\u0434\u0435\u043d"
BETTER = "\u043b\u0443\u0447\u0448\u0435 Opera"


def full_file():
    """The settings file of a player who changed a bit of everything -> (session, its folders, the data)."""
    s, w, _m = lite("r-fields", enter=False)
    for command, params in (("menu_add", {"name": "Own"}), ("menu_outer_scroll", {"on": True}),
                            ("menu_outer_off", {"key": "aimed", "name": "x"}),
                            ("lite_page_add", {"name": "Mine"}), ("lite_place", {"plate": "bar", "rect": (5, 5, 90, 30)}),
                            ("design_copy", {"name": "Copy"})):
        assert w.session_settings(command, **params).ok, command
    w.set_setting("ui_scale", 1.0)
    w.close()
    path = os.path.join(s.user_dir, st.FILE)
    with io.open(path, encoding="utf-8") as f:
        return s, path, json.load(f)


def without(data):
    """((where, field), the data without it) for every field of the file and of its profiles."""
    spots = [("file", ()), ("values", ("values",)), ("lite", ("profiles", "lite", 0)),
             ("classic", ("profiles", "classic", 0)), ("page", ("profiles", "lite", 0, "pages", 0)),
             ("menu", ("profiles", "classic", 0, "radial_menus", 0))]
    for i, d in enumerate(data["designs"]):
        spots.append(("design", ("designs", i)))
        if d.get("content"):
            spots += [("content", ("designs", i, "content")), ("content.lite", ("designs", i, "content", "lite"))]
    spots.append(("owner", ("owners", data["owner"])))
    for where, way in spots:
        rec = data
        for k in way:
            rec = rec[k]
        for field in list(rec):
            if (where, field) in (("file", "kind"), ("file", "format")):        # then it is no settings file at all
                continue
            new = copy.deepcopy(data)
            at = new
            for k in way:
                at = at[k]
            del at[field]
            yield (where, field), new


@S.case("every-field", "each field taken out in turn: the main window, the settings and Lite open; more than 40 fields",
        ([], True))
def _():
    """In parts, each in a process of its own (a window a field: one after another it takes minutes)."""
    runs = [subprocess.Popen([sys.executable, os.path.abspath(__file__), PART, str(i)], stdout=subprocess.PIPE)
            for i in range(PARTS)]
    got = [json.loads(r.communicate()[0].decode("ascii").strip().splitlines()[-1]) for r in runs]
    return [b for bad, _n in got for b in bad], sum(n for _bad, n in got) > 40


def part(i):
    s0, path, data = full_file()
    bad, n = [], 0
    for what, new in list(without(data))[i::PARTS]:
        n += 1
        with io.open(path, "w", encoding="utf-8") as f:
            json.dump(new, f)
        w = None
        try:
            s = Session(s0.characters_dir, s0.user_dir)
            w = MainWindow(s, quiet=True, system_dark=True)
            w.files.open_name("clementine")
            w.show()
            open_page(w, "settings")
            lite_mode.of(w).lite
            w.actions["lite"].trigger()
            settle(1)
            if w.messages and any("Error" in m for m in w.messages):
                bad.append((what, w.messages[-1]))
        except Exception as e:          # noqa: BLE001 - whatever falls is the finding
            bad.append((what, "%s: %s" % (type(e).__name__, e)))
        if w is not None:
            w.close()
            w.deleteLater()
            settle(1)
    return bad, n


@S.case("one-place", "a lite profile without a scale: the reader of the profile gives 100", (100, 100))
def _():
    app = st.AppSettings()
    prof = {k: v for k, v in app.profiles["lite"][0].items() if k != "scale"}
    old = st.replace(app, profiles=st.freeze({"classic": app.profiles["classic"], "lite": [prof]}))
    return st.profile(old, "lite")["scale"], st.profile(app, "lite")["scale"]


@S.case("browsers", "always all five, Firefox last; what is not there is grey and says so; a file in an unusual folder is kept, "
        "Opera's launcher leads to the browser beside it, another program is refused",
        (["opera", "opera_gx", "chrome", "edge", "firefox"], [False, False, False, True, True], True,
         ("chrome", "X:/odd/chrome.exe"), "opera", None, ["chrome", "edge", "firefox"]))
def _():
    s, w = strong("r-browsers")
    have = [br.Browser("edge", "Edge", "e.exe", "chromium"), br.Browser("firefox", "Firefox", "f.exe", "firefox")]
    real_find, real_of = br.find, br.of_file
    br.find = lambda own=None: ([br.Browser("chrome", "Chrome", own["chrome"], "chromium")] if own else []) + have
    there = lambda p: True                                       # noqa: E731
    got = real_of("X:/odd/chrome.exe", there)
    try:
        w.roll20.make = Fake
        w.set_setting("roll_target", "roll20")
        w.roll20.look_again()
        box = open_page(w, "settings").page.findChild(RollBox)
        box.refresh(s)
        rows = [box.browser.itemData(i) for i in range(box.browser.count())]
        on = [box.browser.model().item(i).isEnabled() for i in range(box.browser.count())]
        said = NOT_HERE in box.browser.itemText(2) and BETTER in box.browser.itemText(4)
        br.of_file = lambda p: (got[0], p)
        w.answer_path = "X:/odd/chrome.exe"
        box.point.click()
        after = [b.bid for b in w.roll20.browsers()]
    finally:
        br.find, br.of_file = real_find, real_of
        w.roll20.stop()
    return (rows, on, said, (got[0], got[1].replace(os.sep, "/")), real_of("X:/Opera/launcher.exe", there)[0],
            real_of("X:/word.exe", there), after)


@S.case("yes-whole", "the question before there is a window: every button is wider than its words", True)
def _():
    from wp.ui import app
    box = app.question_box("T", "Q?")
    return all(b.minimumWidth() > b.fontMetrics().horizontalAdvance(b.text()) + 20 for b in box.buttons())


if __name__ == "__main__":
    if PART in sys.argv:
        print(json.dumps(part(int(sys.argv[-1]))))
        sys.exit(0)
    sys.exit(S.run())
