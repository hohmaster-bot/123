"""Package 66, part D: the three small changes of the existing window (owner answers 2, 6 and 8 of 2026-12-15): the
editor is called "Sheet editor...", the owner's rule links have their own top menu beside Settings (the old buttons of
the tabs keep working), the always disabled button "Experience log" is gone. The layout spec names the same menus.
Run: python Wp_claude/tests/ui/test_p66d.py"""
import json
import os
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
for p in (os.path.join(HERE, "..", "core"), os.path.join(HERE, "..", "..", "tools"), ROOT):
    sys.path.insert(0, p)
from _runner import Suite  # noqa: E402

try:
    import PySide6  # noqa: F401
except ImportError:
    print("SKIP test_p66d: PySide6 is not installed")
    sys.exit(0)
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
from PySide6.QtWidgets import QAbstractButton, QApplication  # noqa: E402

QAPP = QApplication.instance() or QApplication([])
import demo_characters as demo  # noqa: E402
from wp.app.session import Session  # noqa: E402
from wp.ui import layout_spec as ls, rule_links_ui as rlu  # noqa: E402
from wp.ui.window import MainWindow  # noqa: E402

S = Suite("test_p66d")
TMP = tempfile.mkdtemp(prefix="wp_p66d_")
EDITOR = "\u0420\u0435\u0434\u0430\u043a\u0442\u043e\u0440 \u043b\u0438\u0441\u0442\u0430..."
RULES = "\u041f\u0440\u0430\u0432\u0438\u043b\u0430"
with open(os.path.join(ROOT, "wp", "app", "data", "rule_links.json"), encoding="utf-8") as f:
    DATA = json.load(f)["links"]

SES = Session(os.path.join(TMP, "c"), os.path.join(TMP, "s"))
WIN = MainWindow(SES, quiet=True, system_dark=True)
WIN.set_setting("language", "ru")
SES.character = dict(demo.CASES)["clementine"]()
WIN.refresh_all()
WIN.retranslate()


@S.case("editor-name", "package 66 D (Q459): the menu item of the editor is called the sheet editor", EDITOR)
def _():
    return WIN.actions["sheet_editor"].text()


@S.case("rules-menu", "package 66 D (Q465): the top menu Rules stands right after Settings and holds every link of "
        "rule_links.json in the file order", (RULES, True, True, [x["title"] for x in DATA]))
def _():
    bar = WIN.menuBar().actions()
    at = bar.index(WIN.menus["rules"].menuAction())
    return (bar[at].text(), bar[at - 1] is WIN.actions["top.settings"],
            WIN.menus["rules"].actions()[0] is WIN.actions["rules_brands"],             # package 102, B9: before the links
            [a.text().replace("&&", "&") for a in WIN.menus["rules"].actions()[2:]])


@S.case("rules-open", "package 66 D (Q465): an item opens its own document in the browser", [x["url"] for x in DATA])
def _():
    got, was = [], rlu.open_url
    rlu.open_url = got.append
    try:
        for a in WIN.menus["rules"].actions()[2:]:
            a.trigger()
    finally:
        rlu.open_url = was
    return got


@S.case("rules-buttons", "package 66 D: the old rule buttons of the tabs stay", True)
def _():
    urls = {x["url"] for x in DATA}
    WIN.blocks["tabs"].select("injuries")
    return sum(1 for b in WIN.findChildren(QAbstractButton) if b.property(rlu.URL) in urls) > 0


@S.case("no-log-button", "package 66 D (Q463): the always disabled button of the experience log is gone", (False, False))
def _():
    with open(os.path.join(ROOT, "wp", "i18n", "ru.json"), encoding="utf-8") as fh:
        texts = json.load(fh)
    return any(hasattr(b, "log_button") for b in WIN.blocks.values()), "xp.log" in texts


@S.case("spec-menus", "package 66 A8: the layout spec names the same top menus in the same order as the window", True)
def _():
    return [WIN.tr(k) for k in ls.SPEC["menu"]] == [a.text() for a in WIN.menuBar().actions() if a.isVisible()]


if __name__ == "__main__":
    code = S.run()
    shutil.rmtree(TMP, ignore_errors=True)
    sys.exit(code)
