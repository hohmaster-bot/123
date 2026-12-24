"""Package 73 through the WINDOW: the damage window (UI/DESIGN_SYSTEM.md 10.3, RULES/resources.md "A hit from parts").
Expected values by hand from the package text. Screenshots damage_simple_ / damage_complex_<dark|light>.png.
Run: python Wp_claude/tests/ui/test_p73.py"""
import os
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
sys.path.insert(0, os.path.join(HERE, "..", "characters"))
from _runner import Suite  # noqa: E402

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
FONTS = os.path.join(os.environ.get("WINDIR", "C:\\Windows"), "Fonts")
if os.path.isdir(FONTS):
    os.environ.setdefault("QT_QPA_FONTDIR", FONTS)
try:
    from PySide6.QtCore import Qt
    from PySide6.QtTest import QTest
    from PySide6.QtWidgets import QApplication
except ImportError:
    print("test_p73: SKIPPED (PySide6 is not installed: pip install PySide6); TOTAL 0")
    sys.exit(0)

import make_clementine as mk  # noqa: E402

from wp.app.session import Session  # noqa: E402
from wp.core.effects import Effect  # noqa: E402
from wp.model.character import Feat  # noqa: E402
from wp.ui.window import MainWindow  # noqa: E402

S = Suite("test_p73")
QAPP = QApplication.instance() or QApplication([])
TMP = tempfile.mkdtemp(prefix="wp_p73_")
SHOTS = os.path.join(HERE, "..", "ui_shots")
FIRE, BLUNT, STR, DRAIN = (u"\u043e\u0433\u043e\u043d\u044c", u"\u0434\u0440\u043e\u0431\u044f\u0449\u0438\u0439",
                           u"\u0421\u0438\u043b\u0430", u"\u0438\u0441\u0442\u043e\u0449\u0435\u043d\u0438\u0435")


def settle(n=4):
    for _ in range(n):
        QAPP.processEvents()


def hero(tag, balance=20, theme="dark", effects=()):
    """Klementin with HP 20 (over the maximum), no mana (it would absorb the hit) and the given balance."""
    s = Session(os.path.join(TMP, tag, "characters"), os.path.join(TMP, tag, "settings"))
    w = MainWindow(s, quiet=True, system_dark=True)
    w.set_setting("language", "ru")
    w.set_setting("hints_off", True)
    os.makedirs(s.characters_dir, exist_ok=True)
    shutil.copy(mk.PATH, os.path.join(s.characters_dir, "clementine.json"))
    w.files.open_name("clementine")
    w.choose_theme(theme)
    w.resize(1440, 900)
    w.show()
    s.dispatch("edit_sheet", hp_current=20, balance_current=balance)
    s.dispatch("set_value", resource="mana", value=0)
    if effects:
        s.dispatch("add_entry", collection="feats", record=Feat("guard", "Guard", effects=tuple(effects)))
    settle()
    return s, w


def state(s):
    c = s.character
    return c.hp_current, c.balance_current, c.trauma, pain(s), c.abilities["str"].permanent


def pain(s):
    return s.view("resources")["pain"]


def key(widget, k=Qt.Key_Return, mod=Qt.NoModifier):
    QTest.keyClick(widget, k, mod)
    settle()


def fill_owner(dlg):
    """2 | ogon' | drobyashchee; 1 | -; 3 | Sila | istoshchenie, typed like a player does."""
    for i, (n, words) in enumerate(((2, (FIRE, BLUNT)), (1, ()), (3, (STR, DRAIN)))):
        number, boxes, _how = dlg.rows[i]
        QTest.keyClicks(number, str(n))
        for box, word in zip(boxes, words):
            box.setCurrentText(word)
    settle()


# ------------------------------------------------------------------ the simple form
def _simple():
    s, w = hero("simple", balance=0)
    base, undo0, log0 = state(s), s.can_undo(), len(s.character.log)
    w.blocks["combat"].buttons["take_damage"].click()          # the button of the actions panel
    dlg = w.blocks["resources"].dialog
    dlg.show()
    settle()
    QTest.keyClicks(dlg.amount, "2")
    key(dlg.amount)
    one = state(s)
    QTest.keyClicks(dlg.amount, "8")
    seen = dlg.total.text()
    key(dlg.amount)
    two = state(s)
    open_ = dlg.isVisible(), dlg.amount.text()
    lines = [(e.command, e.params["rows"]) for e in s.character.log[log0:]]
    key(dlg.amount)                                            # an empty field: no hit
    same = state(s) == two
    key(dlg, Qt.Key_Escape)
    closed = not dlg.isVisible()
    s.undo()
    back = state(s)
    w.close()
    return ([b - a for a, b in zip(base, one)], [b - a for a, b in zip(one, two)], open_, lines, same, closed, back == one,
            u"\u0425\u041f \u22128" in seen)


S.case("simple", "'2' Enter, '8' Enter with balance 0: two hits: HP -2, OT +2, pain +1, then HP -8, OT +8, pain +1; the window "
       "stays open with an empty field; Enter on it does nothing; Esc closes; one undo takes back only the second; the "
       "result is shown before", ([-2, 0, 2, 1, 0], [-8, 0, 8, 1, 0], (True, ""), [("take_hit", ((2,),)), ("take_hit", ((8,),))],
                                  True, True, True, True))(_simple)


# ------------------------------------------------------------------ the complex form
def _complex():
    s, w = hero("complex")
    before, log0 = state(s), len(s.character.log)
    w.blocks["resources"].rows["hp"].button_widgets["take_damage"].click()      # the button under the HP flask
    dlg = w.blocks["resources"].dialog
    dlg.show()
    settle()
    key(dlg.amount, mod=Qt.ControlModifier)                    # Ctrl+Enter
    fill_owner(dlg)
    seen = dlg.total.text()
    dlg.apply_button.click()
    settle()
    after, lines = state(s), len(s.character.log) - log0
    s.undo()
    settle()
    undone = state(s) == before
    said = w.messages[-1] if w.messages else ""
    w.close()
    return (dlg.complex, [b - a for a, b in zip(before, after)], lines, undone,
            [x in seen for x in (u"\u0425\u041f \u22123 (20 \u2192 17)", u"\u042d\u043d\u0435\u0440\u0433\u0438\u044f \u221212 (20 \u2192 8)")],
            all(not n.text() for n, _t, _h in dlg.rows), said)


S.case("complex", "the owner's example typed in the window: HP -3, balance -12, no OT, no pain, Str drain 3; the same numbers "
       "shown before; one line of the journal, one undo takes it all back; the form is empty again",
       (True, [-3, -12, 0, 0, 3], 1, True, [True, True], True,
        u"\u041f\u043e\u043b\u0443\u0447\u0435\u043d \u0443\u0440\u043e\u043d: 2 (\u043e\u0433\u043e\u043d\u044c, \u0434\u0440\u043e\u0431\u044f\u0449\u0438\u0439) + 1 + 3 (\u0421\u0438\u043b\u0430, \u0438\u0441\u0442\u043e\u0449\u0435\u043d\u0438\u0435); \u0425\u041f \u22123; \u044d\u043d\u0435\u0440\u0433\u0438\u044f \u221212"))(
    _complex)


def _dry():
    """The dry run = the hit, with an overflow: balance 5, 12 needed -> 7 into OT, one pain."""
    s, w = hero("dry", balance=5)
    before = state(s)
    dlg = w.blocks["resources"].press("hp", "take_damage")
    dlg.set_complex(True)
    fill_owner(dlg)
    o = dict(dlg.preview().totals)
    still = state(s) == before
    dlg.apply()
    after = state(s)
    w.close()
    n = [b - a for a, b in zip(before, after)]
    return still, n, o["hp"], o["balance"], o["ot"], o["pain"]


S.case("dry-run", "the dry run changes nothing and says what the hit does: HP 20 -> 17, balance -12 (5 -> 0), OT +7, pain +1 once",
       (True, [-3, -5, 7, 1, 3], u"\u0425\u041f \u22123 (20 \u2192 17)", u"\u042d\u043d\u0435\u0440\u0433\u0438\u044f \u221212 (5 \u2192 0)",
        u"\u041f\u0435\u0440\u0435\u043b\u0438\u0432 \u0432 \u041e\u0422: +7", u"\u0411\u043e\u043b\u044c +1"))(_dry)


def _gear():
    s, w = hero("gear", effects=(Effect("dr", 4), Effect("resist:fire", 6), Effect("resist:cold", 9)))
    dlg = w.blocks["resources"].press("hp", "take_damage")
    hint = not dlg.typed_hint.isHidden()
    dlg.set_complex(True)
    dlg.gear.click()
    none = not dlg.gear_none.isHidden()
    dlg.set_row(0, 10, "fire", "bludgeoning")
    keys, row = sorted(dlg.checks), dlg.rows[0][2].text()
    dlg.checks["resist:fire"].click()
    row2 = dlg.rows[0][2].text()
    tip = dlg.checks["dr"].toolTip()
    dlg.apply()
    hp = s.character.hp_current - 20
    ticked = all(b.isChecked() for b in dlg.checks.values())
    dlg.set_row(0, 10, "fire", "bludgeoning")
    dlg.apply()
    second = s.character.hp_current - 20 - hp
    w.close()
    return hint, none, keys, u"4: " in row and u" 6" in row, u"6: \u0421\u0423 4" in row2, "Guard: 4" in tip, hp, ticked, second


S.case("gear", "DR 4, fire 6, cold 9 on 10 fire + bludgeoning: the gear offers DR and fire only; fire 6 works -> 4; without its "
       "tick DR 4 works -> 6; the next hit has every reduction again -> 4", (True, True, ["dr", "resist:fire"], True, True, True,
                                                                             -6, True, -4))(_gear)


def _errors():
    s, w = hero("errors")
    dlg = w.blocks["resources"].press("hp", "take_damage")
    dlg.set_complex(True)
    dlg.set_row(0, 2, "drain")
    out = [(dlg.total.text(), dlg.apply_button.isEnabled())]
    dlg.set_row(0, 2)
    dlg.rows[0][1][0].setCurrentText("qqq")
    out.append((dlg.total.text(), dlg.apply_button.isEnabled()))
    dlg.set_row(0, 2, "str")
    out.append(dlg.apply_button.isEnabled())
    before = state(s)
    dlg.set_row(0, 2, "drain")
    dlg.apply()
    same = state(s) == before
    w.close()
    return out[0][1], out[1][1], out[2], out[0][0] != out[1][0], same


S.case("errors", "a kind without a stat and an unknown word are said in words and do not hit; a stat alone is its damage",
       (False, False, True, True, True))(_errors)


def _carry():
    """The number typed in the simple form goes along; both forms end with the same button."""
    s, w = hero("carry")
    dlg = w.blocks["resources"].press("hp", "take_damage")
    dlg.amount.setText("7")
    dlg.form_button.click()
    got = dlg.rows[0][0].text()
    for _ in range(20):
        dlg.more.click()
    rows = len(dlg.rows), dlg.more.isEnabled()
    dlg.form_button.click()
    w.close()
    return got, rows, dlg.complex


S.case("carry", "7 typed, then 'Slozhnyy': the first row has 7; up to 12 rows; 'Prostoy' goes back", ("7", (12, False), False))(_carry)


def _shots():
    cut = []
    for theme in ("dark", "light"):
        s, w = hero("shot_" + theme, balance=9, theme=theme, effects=(Effect("dr", 1), Effect("resist:fire", 5)))
        dlg = w.blocks["resources"].press("hp", "take_damage")
        dlg.show()
        dlg.amount.setText("8")
        settle()
        dlg.grab().save(os.path.join(SHOTS, "damage_simple_%s.png" % theme), "PNG")
        dlg.set_complex(True)
        dlg.gear.click()
        fill = ((8, "fire", "bludgeoning"), (1,), (3, "str", "drain"))
        for i, (n, *tags) in enumerate(fill):
            dlg.set_row(i, n, *tags)
        settle()
        dlg.grab().save(os.path.join(SHOTS, "damage_complex_%s.png" % theme), "PNG")
        cut.append(dlg.width() <= 900 and dlg.height() <= 800 and dlg.layout().totalHeightForWidth(dlg.width()) <= dlg.height())
        w.close()
    return cut


S.case("shots", "both forms in the dark and the light theme; the window grows with its lines (nothing on top of anything)", [True, True])(_shots)

if __name__ == "__main__":
    code = S.run()
    shutil.rmtree(TMP, ignore_errors=True)
    sys.exit(code)
