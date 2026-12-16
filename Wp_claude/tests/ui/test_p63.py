"""Package 63 (owner answers 2026-12-14) in the window (offscreen; without PySide6 the window part is SKIPPED),
Klementin in Russian, dark theme:
- P3 (Q446 changed): the short rest dialog: pain once (the box stops at 1), the heal many times; ability damage on Str
  and Dex: picking Str greys Dex with the hover "uzhe vzyato v etom otdykhe"; shot rest_dialog_once_dark.png;
- P4 (Q444 changed): "Dolgij otdykh" with Utomlyon (12 rounds) on: the status ends, the message names it;
- P5 (Q449): Sources of the melee attack (every part 0): the table shows the zero parts and the formula line; the
  hover names the zero parts ("... 0 = 0"); shot sources_zero_dark.png;
- P6 (Q426): HP below 0: the combat tab line shows "Nizhe 0 KhP:" with the three states; choosing "pri smerti" sets
  dying; the statuses window "active now" lists it (source "Sostoyanie"); shots combat_negative_dark.png,
  status_window_state_dark.png. At HP 0+ the control is hidden.
Run: python Wp_claude/tests/ui/test_p63.py"""
import os
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
sys.path.insert(0, os.path.join(HERE, "..", "characters"))
sys.path.insert(0, os.path.join(HERE, "..", "..", ".."))
from _runner import Suite  # noqa: E402

S = Suite("test_p63")
TMP = tempfile.mkdtemp(prefix="wp_p63_")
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
    from wp.core import effects as ef  # noqa: E402
    from wp.ui.window import MainWindow  # noqa: E402

    QAPP = QApplication.instance() or QApplication([])
    SHOTS = os.path.join(HERE, "..", "ui_shots")
    os.makedirs(SHOTS, exist_ok=True)

    def pump():
        for _ in range(3):
            QAPP.processEvents()

    def klementin(tag):
        s = Session(os.path.join(TMP, tag, "characters"), os.path.join(TMP, tag, "settings"))
        w = MainWindow(s, quiet=True, system_dark=True)
        w.set_setting("language", "ru")
        os.makedirs(s.characters_dir, exist_ok=True)
        shutil.copy(mk.PATH, os.path.join(s.characters_dir, "clementine.json"))
        w.files.open_name("clementine")
        w.resize(1500, 950)
        w.choose_theme("dark")
        w.show()
        pump()
        return s, w

    def shot(widget, name):
        pump()
        return bool(widget.grab().save(os.path.join(SHOTS, name), "PNG"))

    # ------------------------------------------------------------------ P3: the short rest dialog
    def _rest():
        s, w = klementin("rest")
        s.dispatch("edit_sheet", hp_bonus=20)         # HP max 24: the heal is still offered after the free one
        s.dispatch("take_damage", amount=25)          # Ragmal: mana 8 first, then HP 24 - 17 = 7
        s.dispatch("edit_ability", name="str", damage=1)
        s.dispatch("edit_ability", name="dex", damage=1)
        __import__("wp.ui.page_window", fromlist=["x"]).open_page(w, "rest")
        pump()
        page = w.page_windows["rest"].page
        dlg = page.press("short")
        dlg.show()
        before = dlg.taken()
        dlg.stats["str"].setValue(1)
        pump()
        taken = dlg.taken()
        tip = dlg.stats["dex"].toolTip()
        tops = {o: b.maximum() for o, b in dlg.counts.items()}
        ok = shot(dlg, "rest_dialog_once_dark.png")
        dlg.accept()
        pump()
        ch = s.character
        return (before, taken, tip == w.tr("rest_dialog.taken"), tops.get("heal", 0) > 1,
                all(v == 1 for o, v in tops.items() if o != "heal"), ch.abilities["str"].damage,
                ch.abilities["dex"].damage, ok)

    S.case("rest-once", "rest.md (Q446 changed): Str picked -> Dex greyed with the hover; the heal box > 1, the other "
           "boxes 0..1; after OK Str damage 0, Dex 1; the shot saved",
           ((), ("dex",), True, True, True, 0, 1, True))(_rest)

    # ------------------------------------------------------------------ P4: the long rest message
    def _long():
        s, w = klementin("long")
        s.dispatch("add_status", status=ef.Status("Utomlyon", duration=ef.TICKS, full_ticks=12), ticks=12, active=True)
        __import__("wp.ui.page_window", fromlist=["x"]).open_page(w, "rest")
        pump()
        n = len(w.messages)
        w.page_windows["rest"].page.press("long")
        pump()
        st = next(x for x in s.character.statuses if x.name == "Utomlyon")
        text = w.tr("rest_dialog.long_ended", names="Utomlyon")
        return st.active, text in w.messages[n:], w.statusBar().currentMessage() == text

    S.case("long-rest", "rest.md (Q444 changed): Utomlyon 12 rounds ends at the long rest; the message names it",
           (False, True, True))(_long)

    # ------------------------------------------------------------------ P5: the zero parts in Sources
    def _zero():
        s, w = klementin("zero")
        from wp.ui.sources_dialog import open_sources
        dlg = open_sources(w, "attack_melee")
        dlg.resize(700, 420)
        dlg.show()
        pump()
        rows = dlg.table.rowCount()
        extra = dlg.extra.text()
        from wp.app import number_tips as nt
        tip = nt.tip(w.tr, s, "attack_melee")
        ok = shot(dlg, "sources_zero_dark.png")
        lead = w.tr("sources.zero_formula", formula="").strip()
        return (rows >= 3, lead in extra, " 0 = 0" in tip, w.tr("tip.no_sources", total=0) not in tip, ok)

    S.case("sources-zero", "Q449: melee attack of Klementin (all parts 0): the table lists the zero parts, the formula "
           "line; the hover '... 0 = 0' (no 'istochnikov net'); the shot saved", (True, True, True, True, True))(_zero)

    # ------------------------------------------------------------------ P6: the state below 0 HP
    def _negative():
        s, w = klementin("neg")
        pump()
        row = w.blocks["combat"].defense_row
        hidden_at_full = not row.negative.isVisibleTo(w)
        s.dispatch("take_damage", amount=14)          # mana 8 first, then HP 4 - 6 = -2
        pump()
        items = [row.negative.itemData(i) for i in range(row.negative.count())]
        shown = row.negative.isVisibleTo(w)
        row.choose_negative("dying")
        pump()
        state = s.character.negative_state
        ok1 = shot(w.blocks["combat"], "combat_negative_dark.png")
        w.actions["statuses"].trigger()
        pump()
        pw = w.page_windows["statuses"]
        page = pw.page
        page.set_source("active")
        pump()
        names = [page.table.item(i, 0).text() for i in range(page.table.rowCount())]
        places = [page.table.item(i, 4).text() for i in range(page.table.rowCount())]
        pw.resize(1000, 520)
        ok2 = shot(pw, "status_window_state_dark.png")
        return (hidden_at_full, s.character.hp_current < 0, shown, items, state,
                w.tr("defense_row.state.dying") in names, w.tr("status_window.place.state") in places, ok1, ok2)

    S.case("negative-state", "resources.md (Q426): hidden at HP 4; HP -2 -> the control with dying / resting / "
           "stabilized (package 64, Q453 changed: the drop set dying, no 'none' item); dying chosen -> negative_state "
           "dying; statuses window 'active now' shows the state (source Sostoyanie); shots saved",
           (True, True, True, ["dying", "resting", "stabilized"], "dying", True, True, True, True))(_negative)
else:
    S.case("skipped", "PySide6 is not installed: the window part is SKIPPED", True)(lambda: True)

if __name__ == "__main__":
    code = S.run()
    shutil.rmtree(TMP, ignore_errors=True)
    sys.exit(code)
