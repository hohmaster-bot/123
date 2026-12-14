"""Package 62 PART 3 (fixes of the walkthrough and the button sweep) in the window (offscreen; without PySide6 the window part is SKIPPED), Klementin in
Russian, dark theme:
- Rest tab "Korotkiy otdykh" (rest.md "Short rest"): the BP options are bought in a dialog (until package 62 only the
  free gains ran); damage 11 (Ragmal: mana 8 first) -> HP 1/4, Str damage 2, BP 1/1: the free gains +1 BP (overcap 2) and 2 + level = 3 HP, then
  "uron kharakteristike: Sila" 1 BP (package 63: one point once per rest) -> BP 1, Str damage 1, HP 4; nothing to
  restore -> the status bar says so;
- Settings / theme editor: the shipped themes by their Russian names (no "Dark", "Light", "Grey-blue");
- "Vybor sposobnostey...": the skill choice lists skill names, not ids (no "perception");
- Catalog "Kopirovat' kod" on one character, "Vstavit' kod..." on another: the entry arrives (gear.md item codes).
Run: python Wp_claude/tests/ui/test_p62b.py"""
import os
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
sys.path.insert(0, os.path.join(HERE, "..", "characters"))
sys.path.insert(0, os.path.join(HERE, "..", "..", ".."))
from _runner import Suite  # noqa: E402

S = Suite("test_p62b")
TMP = tempfile.mkdtemp(prefix="wp_p62b_")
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

    def _rest():
        s, w = klementin("rest")
        s.dispatch("take_damage", amount=11)          # Ragmal: mana 8 first, then HP 4 - 3 = 1
        s.dispatch("edit_ability", name="str", damage=2)
        w.blocks["tabs"].select("rest")
        pump()
        page = w.blocks["combat"].pages["rest"]
        dlg = page.press("short")
        has = sorted(dlg.stats) if dlg is not None and hasattr(dlg, "stats") else None
        if dlg is not None and hasattr(dlg, "stats"):
            dlg.stats["str"].setValue(2)          # package 63 (Q446 changed): one point once: the box stops at 1
            dlg.accept()
            pump()
        ch = s.character
        got = (has, ch.abilities["str"].damage, ch.bp_current, ch.hp_current, ch.log[-1].command)
        s2, w2 = klementin("rest2")
        w2.blocks["tabs"].select("rest")
        pump()
        n = len(w2.messages)
        w2.blocks["combat"].pages["rest"].press("short")
        pump()
        nothing = w2.tr("rest_dialog.nothing")
        return got + (nothing in w2.messages[n:], w2.statusBar().currentMessage() == nothing)

    S.case("rest-options", "rest.md: Str damage 2, HP 1/4, BP 1/1 -> the dialog offers Sila; package 63: one point "
           "once per rest: damage 1, BP 1 + 1 - 1 = 1, HP 1 + 3 = 4; journal short_rest; nothing to restore -> the "
           "message and the status bar", (["str"], 1, 1, 4, "short_rest", True, True))(_rest)

    def _themes():
        s, w = klementin("themes")
        from wp.ui.page_window import open_page
        open_page(w, "settings")
        pump()
        box = w.page_windows["settings"].page.w["theme"]
        names = [box.itemText(i) for i in range(box.count())]
        from wp.ui.theme_editor import open_editor
        ed = open_editor(w)
        enames = [ed.theme.itemText(i) for i in range(ed.theme.count())] if ed is not None else []
        tr = w.tr
        want = [tr("theme.dark"), tr("theme.light"), tr("theme.grey_blue")]
        return (all(x in names for x in want), all(x in enames for x in want),
                any(x in names + enames for x in ("Dark", "Light", "Grey-blue")))

    S.case("theme-names", "the Settings theme list and the theme editor list name the shipped themes in Russian",
           (True, True, False))(_themes)

    def _choices():
        s, w = klementin("choices")
        from wp.ui.dialogs import open_choices
        dlg = open_choices(w)
        from PySide6.QtWidgets import QComboBox
        items = [c.itemText(i) for c in dlg.findChildren(QComboBox) for i in range(c.count())]
        return (any(x in items for x in ("perception", "search", "magic_art")),
                w.tr("skill.perception") in items)

    S.case("choice-skills", "the ability choice window: the skills by their Russian names (no ids)",
           (False, True))(_choices)

    def _code():
        s, w = klementin("code1")
        s2, w2 = klementin("code2")
        w.actions["top.catalog"].trigger()
        pump()
        cat = w.page_windows["catalogs"].page
        from wp.app import ui_data
        cat.show_packs(False)
        cat.types.setCurrentIndex(ui_data.catalog_kinds().index("items") + 1)
        cat.search.setText("")
        pump()
        idx = next(i for i, r in enumerate(cat.rows) if r is not None and r.kind == "items")
        name = ui_data.catalog_entry(s, "items", cat.rows[idx].id)["name"]
        cat.select(idx)
        pump()
        code = cat.act("copy_code")
        w2.actions["top.catalog"].trigger()
        pump()
        cat2 = w2.page_windows["catalogs"].page
        from wp.catalog import store as cs
        n0 = len(cs.merged(s2.catalog("items")))
        w2.answer_text = code
        r = cat2.act("paste_code")
        names = [e["name"] for e, _layer in cs.merged(s2.catalog("items"))]
        w2.answer_text = "broken"
        bad = cat2.act("paste_code")
        return (bool(code), r is not None and r.ok, name in names and len(names) == n0 + 1,
                bad is not None and not bad.ok)

    S.case("entry-code", "gear.md item codes: Kopirovat' kod -> Vstavit' kod on another character: the entry arrives as "
           "a user entry; a broken code is refused", (True, True, True, True))(_code)

if __name__ == "__main__":
    code = S.run()
    shutil.rmtree(TMP, ignore_errors=True)
    if not QT:
        print("test_p62b: the window part SKIPPED (PySide6 is not installed)")
    sys.exit(code)
