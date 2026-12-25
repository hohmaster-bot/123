"""Package 50 P5 in the window (offscreen; without PySide6 the suite is SKIPPED, exit 0): the small fixes found by
the player walkthrough (Wp_claude/tests/GAPS_50.md):
- GP10 a click on the Komfort number opens nothing and raises nothing (comfort has no Sources number);
- GP11 the editor Add of the Drives tab works on an empty table;
- GP12 a taken training is listed in the Training tab even when it is locked, and its Remove is enabled;
- GP16 changing a chosen rule set: the catalog Add is grey outside the editor mode with the reason;
- GP61 / GP63 the sheet form size and the Skills tab show Russian texts; GP64 the Sources rows show no "source.";
- GP60 / GP68 the refusal texts: rule_refused in Russian, an injury at OT 0 says "malo OT".
Expected texts are the locale texts (wp/i18n/ru.json), typed here by hand.
Run: python Wp_claude/tests/ui/test_p50.py"""
import os
import shutil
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
    print("test_p50: SKIPPED (PySide6 is not installed: pip install PySide6); TOTAL 0")
    sys.exit(0)

from wp.app import ui_data  # noqa: E402
from wp.app.session import Session  # noqa: E402
from wp.i18n import i18n  # noqa: E402
from wp.model import factory  # noqa: E402
from wp.ui import tab_logic as tl  # noqa: E402
from wp.ui.window import MainWindow  # noqa: E402

S = Suite("test_p50")
QAPP = QApplication.instance() or QApplication([])
TMP = tempfile.mkdtemp(prefix="wp_p50_")


def started(tag, editor=False):
    s = Session(os.path.join(TMP, tag, "characters"), os.path.join(TMP, tag, "settings"))
    w = MainWindow(s, quiet=True, system_dark=True)
    w.set_setting("language", "ru")
    from dataclasses import replace
    s.new("Hero", replace(factory.new_character(), training=2000))
    w.character_changed()
    if editor:
        w.actions["editor"].trigger()
    QAPP.processEvents()
    return s, w


def _comfort():
    s, w = started("comfort")
    try:
        d = w.blocks["resources"].open_sources("comfort")
        gone = w.blocks["resources"].open_sources("pool:no_such_pool")     # a number without Sources: nothing
        return (d.number if d is not None else None), gone, "ok"
    except Exception as e:  # noqa: BLE001
        return "raised", None, type(e).__name__


# package 59 (GP28): comfort has the Sources number comfort_max now: the click opens it and raises nothing
S.case("comfort-click", "GP10 / package 59: a click on the Komfort number opens its Sources; a number without Sources opens nothing",
       ("comfort_max", None, "ok"))(_comfort)


def _drive():
    s, w = started("drive", editor=True)
    w.blocks["tabs"].select("drives")
    QAPP.processEvents()
    page = w.blocks["tabs"].pages["drives"]
    on = page.buttons["add_drive"].isEnabled()
    page.buttons["add_drive"].click()
    QAPP.processEvents()
    return on, len(s.character.drives)


# no drives yet: the editor Add is enabled; one press -> 1 drive
S.case("drive-add-empty", "GP11: the editor Add of an empty Drives tab is enabled and adds a drive", (True, 1))(_drive)


def _training():
    s, w = started("training", editor=True)
    s.dispatch("catalog_add", **ui_data.take_params(s, "trainings", "ragmal_mana"))   # locked: needs magic_body
    w.blocks["tabs"].select("training")
    QAPP.processEvents()
    page = w.blocks["tabs"].pages["training"]
    ids = [r[0] for r in page.cat_rows]
    page.catalog.setCurrentCell(ids.index("ragmal_mana") if "ragmal_mana" in ids else 0, 0)
    b = page.buttons["remove_taken"]
    on = b.isEnabled()
    b.click()
    QAPP.processEvents()
    return "ragmal_mana" in ids, on, len(s.character.trainings)


# the taken (locked) training is listed, Remove is enabled, one press removes it: 0 left
S.case("training-taken-listed", "GP12: a taken locked training is listed; Remove works", (True, True, 0))(_training)


def _mechanics():
    s, w = started("mech", editor=True)
    s.dispatch("catalog_add", **ui_data.take_params(s, "mechanics", "godbound"))
    in_editor = ui_data.catalog_offer(s, "mechanics", "classic")["add"]
    w.actions["editor"].trigger()
    QAPP.processEvents()
    out = ui_data.catalog_offer(s, "mechanics", "classic")["add"]
    return in_editor, getattr(out, "reason", out)


# a chosen rule set: in the editor mode Add is open (None); outside it the reason editor_mode_needed
S.case("mechanics-grey", "GP16: switching a chosen rule set is grey outside the editor mode with the reason",
       (None, "editor_mode_needed"))(_mechanics)


def _texts():
    s, w = started("texts", editor=True)
    tr = w.tr
    w.actions["sheet_editor"].trigger()
    QAPP.processEvents()
    box = w.form_dialog.widgets["size"]
    sizes = [box.itemText(i) for i in range(box.count())]
    from wp.ui.sources_dialog import SourcesDialog
    row = SourcesDialog.row_name
    return (sizes, tl.skill_name(tr, "acrobatics"), tl.skill_name(tr, "craft_3:" + u"\u043a\u0443\u043b\u0438\u043d\u0430\u0440\u0438\u044f"),
            tl.label(tr, "tier.normal", "normal"), row(_Fake(s), tr, "source.Abc"),
            row(_Fake(s), tr, "source.training:ragmal_mana"))


class _Fake(object):
    def __init__(self, s):
        self.session = s


# ru.json: choice.size.*, skill.acrobatics, skill.craft_3, tier.normal; the trainings catalog: ragmal_mana's name
S.case("ru-texts", "GP61 / GP63 / GP64: size, skill, family skill, tier, a Sources effect row, a training row",
       ([u"\u043c\u0430\u043b\u0435\u043d\u044c\u043a\u0438\u0439", u"\u0441\u0440\u0435\u0434\u043d\u0438\u0439",
         u"\u0431\u043e\u043b\u044c\u0448\u043e\u0439", u"\u043e\u0433\u0440\u043e\u043c\u043d\u044b\u0439"],
        u"\u0410\u043a\u0440\u043e\u0431\u0430\u0442\u0438\u043a\u0430",
        u"\u0420\u0435\u043c\u0435\u0441\u043b\u043e (\u0445) III: \u043a\u0443\u043b\u0438\u043d\u0430\u0440\u0438\u044f",
        u"\u041e\u0431\u044b\u0447\u043d\u044b\u0439", "Abc",
        u"\u0422\u0440\u0435\u043d\u0438\u0440\u043e\u0432\u043a\u0430 \u043c\u0430\u043d\u044b"))(_texts)


def _refusals():
    s, w = started("refusals")
    r = s.dispatch("add_injury", severity="light")              # OT 0, a light injury needs 2
    return (r.ok, r.reason, i18n.text_for(r, "ru"), i18n.t("reason.rule_refused", "ru"))


S.case("refusal-texts", "GP68 / GP60: an injury at OT 0 says 'Ne khvataet OT: nuzhno 2, est' 0' (package 58); rule_refused in Russian",
       (False, "not_enough_ot", u"\u041d\u0435 \u0445\u0432\u0430\u0442\u0430\u0435\u0442 \u041e\u0422: \u043d\u0443\u0436\u043d\u043e 2, \u0435\u0441\u0442\u044c 0",
        u"\u043f\u0440\u0430\u0432\u0438\u043b\u0430 \u044d\u0442\u043e\u0433\u043e \u043d\u0435 "
        u"\u043f\u043e\u0437\u0432\u043e\u043b\u044f\u044e\u0442"))(_refusals)

if __name__ == "__main__":
    try:
        code = S.run()
    finally:
        shutil.rmtree(TMP, ignore_errors=True)
    sys.exit(code)
