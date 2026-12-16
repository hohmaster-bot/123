"""Package 62 (owner 2026-12-14) in the window (offscreen; without PySide6 the window part is SKIPPED), Klementin in
Russian, dark theme:
- the stats line of the identity block reads "Sil 11, Lov 10, Vyn 11, Int 14, Mud 10, Khar 11" (normal colour);
- HP "Poluchit' uron": the type list has the 12 ability entries; "Uron kharakteristike: Sila" 1 -> "Sil 10" red
  (stat_bad), its hover names "uron 1", HP unchanged, the message and the journal line say it;
- an item +4 Int (put on the sheet through the session: the catalog part is the walkthrough's) -> "Int 18" green;
- the tab "Kharakteristiki": one row per ability, base + race + bonuses - damage - drain = the shown value; the drain
  button (Vyn 1, "ten'") shows its mark in the line and in the tab; the Injuries tab section "Istoshchenie
  kharakteristik" has the row and "Snyat' istoshchenie..." gives the point back.
Screenshots (dark): identity_stats_dark.png, identity_stats_red_dark.png, identity_stats_green_dark.png,
tab_abilities_dark.png, injuries_drain_dark.png.
Run: python Wp_claude/tests/ui/test_p62.py"""
import os
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
sys.path.insert(0, os.path.join(HERE, "..", "characters"))
sys.path.insert(0, os.path.join(HERE, "..", "..", ".."))
from _runner import Suite  # noqa: E402

S = Suite("test_p62")
TMP = tempfile.mkdtemp(prefix="wp_p62_")
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
FONTS = os.path.join(os.environ.get("WINDIR", "C:\\Windows"), "Fonts")
if os.path.isdir(FONTS):
    os.environ.setdefault("QT_QPA_FONTDIR", FONTS)
try:
    from PySide6.QtWidgets import QApplication
    QT = True
except ImportError:
    QT = False

LINE = u"\u0421\u0438\u043b 11, \u041b\u043e\u0432 10, \u0412\u044b\u043d 11, \u0418\u043d\u0442 14, \u041c\u0443\u0434 10, \u0425\u0430\u0440 11"

if QT:
    import make_clementine as mk  # noqa: E402

    from wp.app.session import Session  # noqa: E402
    from wp.core.effects import Effect  # noqa: E402
    from wp.model.character import Item  # noqa: E402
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

    def line(w):
        idb = w.blocks["identity"]
        return idb.stats_text(), {a: cell.value.objectName() for a, cell in idb.stats.items()}

    def _take(w, choice, n, note=""):
        dlg = w.blocks["resources"].press("hp", "take_damage")
        dlg.choose(choice)
        dlg.amount.setValue(n)
        if note:
            dlg.note.setText(note)
        dlg.accept()
        pump()
        return dlg

    def _line_and_damage():
        s, w = klementin("dmg")
        out = [line(w)[0]]
        w.blocks["identity"].grab().save(os.path.join(SHOTS, "identity_stats_dark.png"), "PNG")
        hp = s.character.hp_current
        dlg = _take(w, "ability_damage:str", 1)
        labels = [dlg.kind.itemText(i) for i in range(dlg.kind.count())]
        txt, names = line(w)
        tip = w.blocks["identity"].stats["str"].toolTip()
        out += [txt.split(",")[0], names["str"], u"\u0443\u0440\u043e\u043d 1" in tip, s.character.hp_current == hp,
                sum(1 for x in labels if x.startswith((u"\u0423\u0440\u043e\u043d \u0445\u0430\u0440\u0430\u043a\u0442\u0435\u0440\u0438\u0441\u0442\u0438\u043a\u0435: ", u"\u0418\u0441\u0442\u043e\u0449\u0435\u043d\u0438\u0435: "))),
                w.messages[-1].replace(chr(0x2212), "-")]
        w.blocks["identity"].grab().save(os.path.join(SHOTS, "identity_stats_red_dark.png"), "PNG")
        b = w.blocks["tabs"]
        b.show_tab("journal")
        pump()
        page = b.tab_page("journal")
        out.append(u"\u0423\u0440\u043e\u043d \u0421\u0438\u043b\u0435 1" in page.list.item(page.list.count() - 1).text()
                   or u"\u0423\u0440\u043e\u043d \u0421\u0438\u043b\u0435 1" in page.list.item(0).text())
        w.close()
        return tuple(out)

    S.case("line-damage", "the owner's line; Str damage 1 through 'Poluchit' uron': 'Sil 10' red, hover 'uron 1', HP "
           "unchanged, 12 ability entries, the message (balance -2), the journal line",
           (LINE, u"\u0421\u0438\u043b 10", "stat_bad", True, True, 12, u"\u0423\u0440\u043e\u043d \u0421\u0438\u043b\u0435 1: \u0421\u0438\u043b\u0430 10/11, \u0431\u0430\u043b\u0430\u043d\u0441 -2", True))(
        _line_and_damage)

    def _green():
        s, w = klementin("green")
        crown = Item("venets", u"\u0412\u0435\u043d\u0435\u0446", slot="head", equipped=True, effects_off=(Effect("stat:int", 4, "enhancement"),))
        r = s.dispatch("add_entry", collection="items", record=crown)
        pump()
        txt, names = line(w)
        tip = w.blocks["identity"].stats["int"].toolTip()
        w.blocks["identity"].grab().save(os.path.join(SHOTS, "identity_stats_green_dark.png"), "PNG")
        w.close()
        return r.ok, txt.split(", ")[3], names["int"], u"\u0412\u0435\u043d\u0435\u0446" in tip and "18" in tip

    S.case("green", "an item +4 Int: 'Int 18' green, the hover names the item", (True, u"\u0418\u043d\u0442 18", "stat_good", True))(
        _green)

    def _tab_and_drain():
        s, w = klementin("tab")
        _take(w, "ability_damage:str", 1)
        b = w.blocks["tabs"]
        b.show_tab("abilities")
        pump()
        page = b.tab_page("abilities")
        dlg = page.act("drain")
        dlg.choose("con")
        dlg.amount.setValue(1)
        dlg.note.setText(u"\u0442\u0435\u043d\u044c")
        dlg.accept()
        pump()
        t = s.view("sheet")["ability_table"]
        adds = all(r["base"] + r["race"] + r["bonuses"] - r["damage"] - r["drain"] == r["current"] for r in t.values())
        rows = [page.labels[a].text() for a in ("str", "con", "int")]
        marks = (page.marks["str"], page.marks["con"])
        tip = page.labels["con"].toolTip()
        b.resize(700, 560)
        pump()
        b.grab().save(os.path.join(SHOTS, "tab_abilities_dark.png"), "PNG")
        b.show_tab("injuries")
        pump()
        inj = b.tab_page("injuries")
        drain_row = [inj.drains.item(0, c).text() for c in (0, 1, 3)] if inj.drains.rowCount() else []
        b.grab().save(os.path.join(SHOTS, "injuries_drain_dark.png"), "PNG")
        dlg = inj.remove_drain()
        dlg.accept()
        pump()
        after = (line(w)[0].split(", ")[2], inj.drains.rowCount(), s.character.abilities["con"].permanent)
        w.close()
        return adds, rows, marks, u"\u0438\u0441\u0442\u043e\u0449\u0435\u043d\u0438\u0435 \u22121" in tip, drain_row, after

    S.case("tab-drain", "the tab rows add up; 'Sila: 10 (0)', 'Vynoslivost': 10 (0)' after the drain; both red; the "
           "hover names the drain; the Injuries row (Vynoslivost', 1, ten'); 'Snyat' istoshchenie' 1 -> Vyn 11, no row",
           (True, [u"\u0421\u0438\u043b\u0430: 10 (0)", u"\u0412\u044b\u043d\u043e\u0441\u043b\u0438\u0432\u043e\u0441\u0442\u044c: 10 (0)", u"\u0418\u043d\u0442\u0435\u043b\u043b\u0435\u043a\u0442: 14 (+2)"], ("stat_bad", "stat_bad"), True,
            [u"\u0412\u044b\u043d\u043e\u0441\u043b\u0438\u0432\u043e\u0441\u0442\u044c", "1", u"\u0442\u0435\u043d\u044c"], (u"\u0412\u044b\u043d 11", 0, 0)))(_tab_and_drain)

if __name__ == "__main__":
    code = S.run()
    shutil.rmtree(TMP, ignore_errors=True)
    if not QT:
        print("test_p62: the window part SKIPPED (PySide6 is not installed)")
    sys.exit(code)
