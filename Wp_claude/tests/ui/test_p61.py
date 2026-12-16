"""Package 61 answer 9 in the window (offscreen; without PySide6 the window part is SKIPPED). The owner's rule
documents are data (wp/app/data/rule_links.json: tab -> title -> url), shown as buttons; a click opens the address
in the browser (here the opener is replaced, nothing is opened).
- the data: 3 links (injuries "Pravila travm" 1l4K..., combat 13IL..., inventory 1iAI...); a broken entry (no title,
  an address that is not http / https, not a dict) is skipped; a broken file gives no links (never a raise).
- the window (Klementin, Russian): the Injuries tab has the button "Pravila travm", the combat tab and the Inventory
  tab have their buttons; the hover names the address; a click opens exactly that address. Screenshot (dark):
  rule_links_injuries_dark.png.
Run: python Wp_claude/tests/ui/test_p61.py"""
import json
import os
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
sys.path.insert(0, os.path.join(HERE, "..", "characters"))
sys.path.insert(0, os.path.join(HERE, "..", "..", ".."))
from _runner import Suite  # noqa: E402

from wp.app import rule_links as rl  # noqa: E402

S = Suite("test_p61")
TMP = tempfile.mkdtemp(prefix="wp_p61_")
INJ = "https://docs.google.com/document/d/1l4KyVopdcucCTNUmnr8mIlofrqEBbxVwr96YC7L32Rc"
COMBAT = "https://docs.google.com/document/d/13IL-AgN3BXbVmu9Q2hTuVMk_ZNSY4KP5vp5E6tUqFN8"
INV = "https://docs.google.com/document/d/1iAII8E58KHt60JxRPFJuRODnD54aF6-ulrpxFRlkfh0"
TRAVM = "\u041f\u0440\u0430\u0432\u0438\u043b\u0430 \u0442\u0440\u0430\u0432\u043c"     # "Pravila travm"


def _file(data, raw=False):
    p = os.path.join(TMP, "links_%d.json" % len(os.listdir(TMP)))
    with open(p, "w", encoding="utf-8") as f:
        f.write(data if raw else json.dumps(data))
    return p


S.case("data", "the shipped list: injuries, combat, inventory with the owner's addresses",
       [("injuries", TRAVM, INJ), ("combat", COMBAT), ("inventory", INV)])(
    lambda: [(x.tab, x.title, x.url) if x.tab == "injuries" else (x.tab, x.url) for x in rl.load()])
S.case("skip-bad", "a broken entry is skipped: no title, ftp address, not a dict; the good one stays", ["ok"])(
    lambda: [x.title for x in rl.load(_file({"links": [
        {"tab": "rest", "url": "https://a.b"}, {"tab": "rest", "title": "x", "url": "ftp://a.b"}, "text",
        {"tab": "rest", "title": "ok", "url": "http://a.b"}]}))])
S.case("bad-file", "a broken file or a missing one gives no links, never a raise", ((), (), ()))(
    lambda: (rl.load(_file("{not json", raw=True)), rl.load(_file({"links": "x"})), rl.load(os.path.join(TMP, "no"))))

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
FONTS = os.path.join(os.environ.get("WINDIR", "C:\\Windows"), "Fonts")
if os.path.isdir(FONTS):
    os.environ.setdefault("QT_QPA_FONTDIR", FONTS)
try:
    from PySide6.QtWidgets import QApplication
    QT = True
except ImportError:
    QT = False

if QT:
    import make_clementine as mk  # noqa: E402

    from wp.app.session import Session  # noqa: E402
    from wp.ui import rule_links_ui as rlu  # noqa: E402
    from wp.ui.window import MainWindow  # noqa: E402

    QAPP = QApplication.instance() or QApplication([])
    SHOTS = os.path.join(HERE, "..", "ui_shots")
    OPENED = []
    rlu.open_url = OPENED.append           # nothing is opened in the tests

    def klementin(tag):
        s = Session(os.path.join(TMP, tag, "characters"), os.path.join(TMP, tag, "settings"))
        w = MainWindow(s, quiet=True, system_dark=True)
        w.set_setting("language", "ru")
        os.makedirs(s.characters_dir, exist_ok=True)
        shutil.copy(mk.PATH, os.path.join(s.characters_dir, "clementine.json"))
        w.files.open_name("clementine")
        w.resize(1280, 800)
        w.choose_theme("dark")
        w.show()
        QAPP.processEvents()
        return s, w

    def _buttons(b, page):
        return [(x.text(), x.property(rlu.URL), x.property(rlu.URL) in x.toolTip()) for x in page.rule_buttons]

    def _window():
        s, w = klementin("window")
        b, fight = w.blocks["tabs"], w.blocks["combat"]
        links = [a for a in fight.open_rare().values() if a.property(rlu.URL)]     # package 70: in the menu "Other"
        combat = [(x.text(), x.property(rlu.URL), x.property(rlu.URL) in x.toolTip()) for x in links]
        out = {"combat": combat}
        for tab in ("injuries", "inventory"):
            page = b.tab_page(tab)
            b.show_tab(tab)
            QAPP.processEvents()
            out[tab] = _buttons(b, page)
        page = b.tab_page("injuries")
        b.show_tab("injuries")
        QAPP.processEvents()
        del OPENED[:]
        page.rule_buttons[0].click()
        links[0].trigger()
        b.resize(560, 520)
        QAPP.processEvents()
        os.makedirs(SHOTS, exist_ok=True)
        pic = b.grab().save(os.path.join(SHOTS, "rule_links_injuries_dark.png"), "PNG")
        w.close()
        return (out["injuries"], [u for _t, u, _h in out["combat"]], [u for _t, u, _h in out["inventory"]],
                all(h for v in out.values() for _t, _u, h in v), list(OPENED), bool(pic))

    S.case("window", "Injuries: the button Pravila travm; combat and Inventory: their addresses; hovers name them; "
           "a click opens exactly the address", ([(TRAVM, INJ, True)], [COMBAT], [INV], True, [INJ, COMBAT], True))(
        _window)

if __name__ == "__main__":
    code = S.run()
    shutil.rmtree(TMP, ignore_errors=True)
    if not QT:
        print("test_p61: the window part SKIPPED (PySide6 is not installed)")
    sys.exit(code)
