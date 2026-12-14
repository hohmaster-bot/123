"""Package 64 (owner answers 2026-12-15) in the window (offscreen; without PySide6 the window part is SKIPPED),
Klementin in Russian, dark theme:
- P1 (Q453 changed): HP dropping below 0 asks at once in the window: the question \u00abKhP nizhe 0. Prodolzhaete
  srazhat'sya (pri smerti) ili teryaete soznanie?\u00bb with \u00abPri smerti\u00bb (the default button) / \u00abBez soznaniya\u00bb; the
  answer \u00abBez soznaniya\u00bb -> resting, a tick -> -1 HP; no answer (quiet, closed) -> dying with the warning; shot
  negative_ask_dark.png (the question box itself);
- P2 (Q448): the Journal tab lists every line in Russian (the command's name and its values by name): no command id,
  no Latin word outside the spell names; the text filter finds a Russian word; shot journal_ru_dark.png.
Run: python Wp_claude/tests/ui/test_p64.py"""
import os
import re
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
sys.path.insert(0, os.path.join(HERE, "..", "characters"))
sys.path.insert(0, os.path.join(HERE, "..", "..", ".."))
from _runner import Suite  # noqa: E402

S = Suite("test_p64")
TMP = tempfile.mkdtemp(prefix="wp_p64_")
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
    from wp.commands import REGISTRY  # noqa: E402
    from wp.ui.window import MainWindow  # noqa: E402

    QAPP = QApplication.instance() or QApplication([])
    SHOTS = os.path.join(HERE, "..", "ui_shots")
    os.makedirs(SHOTS, exist_ok=True)
    LATIN = re.compile(r"[A-Za-z][A-Za-z']+")
    ROMAN = re.compile(r"^[IVX]+$")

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

    # ------------------------------------------------------------------ P1: the question at the drop
    def _asked():
        s, w = klementin("ask")
        w.blocks["tabs"].select("combat")
        pump()
        w.answer_choice = "resting"
        n = len(w.messages)
        s.dispatch("take_damage", amount=14)          # Klementin: mana 8 first, then HP 4 - 6 = -2
        pump()
        text, choices = w.negative_choices()
        asked = text in w.messages[n:]
        first = s.character.hp_current, s.character.negative_state
        s.dispatch("tick")                            # resting: -1 HP per tick
        return asked, first, s.character.hp_current, [label for _k, label in choices]

    S.case("ask-resting", "Q453: HP -2 -> the question is asked at once; 'Bez soznaniya' -> resting; a tick -> -3; "
           "the buttons 'Pri smerti' / 'Bez soznaniya'",
           (True, (-2, "resting"), -3, ["\u041f\u0440\u0438 \u0441\u043c\u0435\u0440\u0442\u0438", "\u0411\u0435\u0437 \u0441\u043e\u0437\u043d\u0430\u043d\u0438\u044f"]))(_asked)

    def _quiet():
        s, w = klementin("quiet")
        r = s.dispatch("take_damage", amount=14)      # the quiet window gives no answer: dying with the warning
        pump()
        warned = [x for x in r.info.get("warnings", ()) if isinstance(x, tuple) and x[0] == "negative_state_default"]
        s.dispatch("tick")                            # dying: -2 HP per tick
        return s.character.negative_state, len(warned), s.character.hp_current

    S.case("quiet-dying", "Q453: no answer (quiet) -> dying with the warning; a tick -> -4", ("dying", 1, -4))(_quiet)

    def _box():
        s, w = klementin("box")
        text, choices = w.negative_choices()
        box = w.choice_box(text, choices, "dying")
        box.show()
        pump()
        default = box.keys.get(box.defaultButton(), "")
        ok = shot(box, "negative_ask_dark.png")
        box.close()
        return box.text() == text, default, sorted(box.keys.values()), ok

    S.case("ask-box", "the question box: the owner's text, the default button 'Pri smerti', two answers; shot saved",
           (True, "dying", ["dying", "resting"], True))(_box)

    # ------------------------------------------------------------------ P2: the Journal tab in Russian
    def _journal():
        s, w = klementin("journal")
        w.answer_choice = "resting"
        for cmd, params in (("start_combat", {}), ("cast_spell", {"spid": "sleep"}),
                            ("take_damage", {"amount": 3, "dtype": "fire"}), ("tick", {}),
                            ("take_damage", {"amount": 30}), ("end_combat", {}),
                            ("journal_note", {"text": "\u0412\u0441\u0442\u0440\u0435\u0442\u0438\u043b\u0438 \u0433\u0435\u0440\u0446\u043e\u0433\u0430"})):
            s.dispatch(cmd, **params)
        w.blocks["tabs"].select("journal")
        pump()
        j = w.blocks["combat"].tab_page("journal")
        rows = [j.list.item(i).text() for i in range(j.list.count())]
        spells = set(x for sp in s.character.spells for x in LATIN.findall(sp.name))
        latin = [r for r in rows if [x for x in LATIN.findall(r) if x not in spells and not ROMAN.match(x)]]
        ids = [r for r in rows if any(" %s " % c in " %s " % r or "%s (" % c in r for c in REGISTRY)]
        w.expand_block("combat")                      # the tab on the whole window (the lines are long)
        ok = shot(w, "journal_ru_dark.png")
        j.text.setText("\u0443\u0440\u043e\u043d")
        pump()
        found = j.list.count()
        return len(rows) >= 50, latin, ids, found >= 2, ok

    S.case("journal-ru", "Q448: the Journal tab of Klementin (50+ lines): no Latin word outside the spell names, no "
           "command id; the filter 'uron' finds the damage lines; shot saved", (True, [], [], True, True))(_journal)
else:
    S.case("skipped", "PySide6 is not installed: the window part is SKIPPED", True)(lambda: True)

if __name__ == "__main__":
    code = S.run()
    shutil.rmtree(TMP, ignore_errors=True)
    sys.exit(code)
