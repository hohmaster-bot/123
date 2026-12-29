"""Package 83 A7 (owner 2026-12-23): a settings file of a newer version holds values this version does not know. Every
window opens; the unknown thing says "unknown (newer version?)", is not pressable, stays in the file and can be removed.
One unknown value in each place: a quick panel cell, a wheel item, a wheel source, a Lite page panel, a key action.
Run: python Wp_claude/tests/ui/test_p83a.py"""
import io
import json
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
FONTS = os.path.join(os.environ.get("WINDIR", "C:\\Windows"), "Fonts")
if os.path.isdir(FONTS):
    os.environ.setdefault("QT_QPA_FONTDIR", FONTS)
try:
    from PySide6.QtWidgets import QApplication
except ImportError:
    print("test_p83a: SKIPPED (PySide6 is not installed: pip install PySide6); TOTAL 0")
    sys.exit(0)

from wp.app import key_table as kt  # noqa: E402
from wp.app import quick_cells as qc  # noqa: E402
from wp.app import radial_data as rm  # noqa: E402
from wp.app.session import Session  # noqa: E402
from wp.i18n import i18n  # noqa: E402
from wp.model.character import Character  # noqa: E402
from wp.settings import store as st  # noqa: E402
from wp.ui import lite_mode, radial_window  # noqa: E402
from wp.ui.lite_pages import open_pages  # noqa: E402
from wp.ui.page_window import open_page  # noqa: E402
from wp.ui.window import MainWindow  # noqa: E402

S = Suite("test_p83a")
QAPP = QApplication.instance() or QApplication([])
TMP = tempfile.mkdtemp(prefix="wp_p83a_")
UNKNOWN = i18n.t("quick.unknown", "ru")
NEW_CELL = {"kind": "hologram", "id": "x1", "name": "H", "extra": "keep"}


def settle(n=4):
    for _ in range(n):
        QAPP.processEvents()


def newer_file(folder):
    """A settings file with one unknown value in every place, as a newer program would write it."""
    os.makedirs(folder, exist_ok=True)
    plain = json.loads(st.dumps(st.AppSettings()))
    classic, lite = plain["profiles"]["classic"][0], plain["profiles"]["lite"][0]
    classic["quick_layout"] = [NEW_CELL]
    classic["radial_menus"] = [
        {"id": "m_list", "name": "List", "source": "list", "items": [NEW_CELL]},
        {"id": "m_new", "name": "New", "source": "constellations", "items": [], "future": 7}]
    lite["pages"] = [{"id": "p1", "name": "P", "panels": ["life", "teleport"]}]
    plain["values"].update({"hotkeys": {"warp:drive": "Ctrl+Alt+F9"}, "log_kinds": ["teleport"], "language": "ru",
                            "hints_off": True})
    plain["owner"] = ""
    with io.open(os.path.join(folder, "app_settings.json"), "w", encoding="utf-8") as f:
        json.dump(plain, f)


def window():
    for old in QAPP.topLevelWidgets():
        old.close()
    user = os.path.join(TMP, "settings")
    newer_file(user)
    s = Session(os.path.join(TMP, "characters"), user)
    w = MainWindow(s, quiet=True, system_dark=True)
    s.new("Hero", Character(name="Hero"))
    s.save()
    w.files.open_name("Hero")
    w.resize(1440, 900)
    w.show()
    settle()
    return s, w


SES, WIN = window()


def _panel_cell():
    cell = qc.full(SES)[0]
    state = qc.state(SES, WIN.tr, "ru", cell)
    return cell["kind"], state.name, state.dim, state.unknown


S.case("panel", "A7: an unknown cell of the quick panel is kept and shown as unknown, not pressable",
       ("hologram", UNKNOWN, True, True))(_panel_cell)


def _settings_quick():
    shown = open_page(WIN, "settings")
    shown.page.open_section("quick")
    settle()
    from wp.ui.radial_box import RadialBox
    rb = shown.findChild(RadialBox)
    rb.select("m_list")
    settle()
    first = rb.items.item(0).text()
    rb.select("m_new")
    settle()
    return first, rb.source_note.text(), rb.source.currentIndex()


S.case("settings-wheel", "A7: Settings > quick access opens; the unknown item and source read as unknown",
       (UNKNOWN, UNKNOWN, -1))(_settings_quick)


def _wheel():
    m = lite_mode.of(WIN)
    menu = radial_window.open_menu(WIN, "m_list")
    state = menu.states[0]
    menu.point(menu.centre + type(menu.centre)(0, -(menu.ring.inner + 20)))
    menu.moved = True
    menu.lit_index = 0
    menu.release()
    settle()
    return state.name, menu.done, rm.has_items(SES, rm.menu(SES, "m_new"))


S.case("wheel", "A7: the wheel shows it, a release does nothing harmful; an unknown source takes no key",
       (UNKNOWN, True, False))(_wheel)


def _keys():
    got = kt.unknown(SES)
    shown = open_page(WIN, "settings")
    shown.page.open_section("keys")
    settle()
    from wp.ui.keys_box import KeysBox
    box = shown.findChild(KeysBox)
    text = box.unknown["warp:drive"].text()
    box.unknown["warp:drive"].click()
    settle()
    return got, "warp:drive" in text, kt.unknown(SES)


S.case("keys", "A7: a key action of a newer version is listed and can be removed",
       ((("warp:drive", "Ctrl+Alt+F9"),), True, ()))(_keys)


def _lite():
    m = lite_mode.of(WIN)
    m.start()
    m.enter()
    settle()
    shown = tuple(k for k in m.lite.shown() if k != "bar")
    dialog = open_pages(WIN, "p1")
    settle()
    names = [dialog.panels.item(i).text() for i in range(dialog.panels.count())]
    WIN.session_settings("lite_panels", pid="p1", panels=["teleport", "life"])      # moving keeps it
    order = list(lite_mode.of(WIN).lite.page()["panels"])
    m.leave()
    settle()
    return shown, names[1], order


S.case("lite", "A7: Lite leaves the unknown panel out of the screen, the page editor names it, moving keeps it",
       (("life",), UNKNOWN, ["teleport", "life"]))(_lite)


def _kept():
    WIN.set_setting("sources_show_all", True)          # any change writes the file
    settle()
    with io.open(os.path.join(TMP, "settings", "app_settings.json"), encoding="utf-8") as f:
        plain = json.load(f)
    classic = plain["profiles"]["classic"][0]
    menus = {x["id"]: x for x in classic["radial_menus"]}
    return (classic["quick_layout"][0], menus["m_list"]["items"][0], menus["m_new"]["source"], menus["m_new"]["future"],
            plain["values"]["log_kinds"])


S.case("kept", "A7: after a save every unknown value is still in the file, with its extra fields",
       (NEW_CELL, NEW_CELL, "constellations", 7, ["teleport"]))(_kept)


def _removed():
    WIN.session_settings("menu_items", mid="m_list", items=[])
    WIN.session_settings("menu_delete", mid="m_new")
    settle()
    return [x["id"] for x in rm.menus(SES)], rm.menu(SES, "m_list")["items"]


S.case("removable", "A7: the unknown item and the menu of the unknown source can be removed; package 96: the four new wheels are there too",
       (["m_list", "skills", "creature_1", "creature_2", "creature_3"], []))(_removed)

if __name__ == "__main__":
    sys.exit(S.run())
