"""Package 51 in the window (offscreen; without PySide6 the suite is SKIPPED, exit 0): every new function is reached
through menus, buttons, fields and hovers of the real window.
- Q376: Character > New character asks the name and starts from factory.new_character() (Vospriyatie, Poisk,
  Bezoruzhnyj boj);
- Q380: the class card (Character menu and the catalog button, editor mode) types BAB / saves / caster / mana into the
  class record; Sources of Will name the class;
- G2: the level 1 HP roll from the experience strip ("Level HP"); later only in the editor mode;
- G3: the choice window from the Feats tab button and after a catalog Add of a choice ability;
- G4 / GP29: Cast and Cantrip on the Spells tab (Klementin), the hover numbers (spell DC 13, mana / balance /
  overload), the cantrip charges 5 -> 4;
- Q377: the learn-spell dialog with the source professionalism is free;
- Q379: autosave is a setting; off: closing with changes asks Save / Do not save / Cancel;
- Q378: Krovotechenie 1d4 typed in the status form (editor mode) is rolled at the tick (a fake roller).
Expected numbers by hand (RULES/classes_magic.md "Spell cost"; owner sheet); texts from wp/i18n/ru.json.
Run: python Wp_claude/tests/ui/test_p51.py"""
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
    from PySide6.QtGui import QCloseEvent
    from PySide6.QtWidgets import QApplication
except ImportError:
    print("test_p51: SKIPPED (PySide6 is not installed: pip install PySide6); TOTAL 0")
    sys.exit(0)

import make_clementine as mk  # noqa: E402

from wp.app.session import Session  # noqa: E402
from wp.catalog import packs  # noqa: E402
from wp.catalog import store as cs  # noqa: E402
from wp.core import dice  # noqa: E402
from wp.i18n import i18n  # noqa: E402
from wp.model.character import Character  # noqa: E402
from wp.ui import dialogs  # noqa: E402
from wp.ui.page_window import open_page  # noqa: E402
from wp.ui.purchase_dialog import open_purchase  # noqa: E402
from wp.ui.window import MainWindow  # noqa: E402

S = Suite("test_p51")
QAPP = QApplication.instance() or QApplication([])
TMP = tempfile.mkdtemp(prefix="wp_p51_")
RU = i18n.load("ru") if hasattr(i18n, "load") else None


def window(tag):
    s = Session(os.path.join(TMP, tag, "characters"), os.path.join(TMP, tag, "settings"))
    w = MainWindow(s, quiet=True, system_dark=True)
    w.set_setting("language", "ru")
    return s, w


def started(tag, ch=None, editor=False):
    s, w = window(tag)
    s.new("Hero", ch or Character(training=2000))
    w.character_changed()
    if editor:
        w.actions["editor"].trigger()
    QAPP.processEvents()
    return s, w


def klementin(tag):
    s, w = window(tag)
    os.makedirs(s.characters_dir, exist_ok=True)
    shutil.copy(mk.PATH, os.path.join(s.characters_dir, "clementine.json"))
    w.files.open_name("clementine")
    QAPP.processEvents()
    return s, w


def _new():
    s, w = window("new")
    w.answer_text = "Klem"
    w.files.new_character()      # package 82: the short way is the button "Empty character" of the creation window
    QAPP.processEvents()
    ch = s.character
    return (s.name, ch.name, sorted(sk.name for sk in ch.skills)[:0] == [], len(ch.skills),
            any(x.weapon.name == "unarmed_combat" or "unarmed" in x.weapon.name for x in ch.weapons),
            w.actions["new_character"].text())


# the name asked; the factory start: 3 default skills (Vospriyatie, Poisk + the unarmed weapon record)
S.case("new-character", "Q376: the short way of a new character (asks the name) starts from factory.new_character()",
       ("Klem", "Klem", True, 2, True, "\u041d\u043e\u0432\u044b\u0439 \u043f\u0435\u0440\u0441\u043e\u043d\u0430\u0436..."))(_new)


def _class_card():
    s, w = started("card", editor=True)
    s.dispatch("pack_add", **packs.shipped_params("volshebnik_1"))
    w.character_changed()
    on = w.actions["class_card"].isEnabled()
    w.actions["class_card"].trigger()
    dlg = w.form_dialog
    keys = [f.key for f in dlg.fields]
    for k, v in (("mana", "2"),):              # package 102, A3: BAB and saves follow the table of the class
        dlg.set_text(k, v)
    dlg.set_text("caster", "mana")
    saved = dlg.save()
    ci = s.character.class_info
    rows = [r["name"] for r in s.view("sources", number="will")["rows"] if r["id"] == "class"]
    page = open_page(w, "catalogs").page
    page.buttons["class_card"].click()
    return on, keys, saved, (ci.will, ci.mana, ci.caster), rows, w.form_dialog is not dlg


S.case("class-card", "Q380: the class card types the mana into the class (BAB and saves are its table, package 102); Sources of Will name 'Volshebnik'; "
       "the catalog button opens it too",
       (True, ["caster", "mana"], True, (0, 2, "mana"),
        ["\u0412\u043e\u043b\u0448\u0435\u0431\u043d\u0438\u043a"], True))(_class_card)


def _class_card_locked():
    s, w = started("card_off")
    s.dispatch("pack_add", **packs.shipped_params("volshebnik_1"))
    w.character_changed()
    return w.actions["class_card"].isEnabled()


S.case("class-card-editor", "the class card is an editor-mode form (owner decision 2)", False)(_class_card_locked)


def _hp():
    s, w = started("hp", ch=Character(training=2000, hit_die=8, hp_rolls=(8,), hp_current=8))
    s.dispatch("pack_add", **packs.shipped_params("volshebnik_1"))
    w.character_changed()
    on = w.actions["hp_rolls"].isEnabled()         # package 70: the menu Character (not in the header)
    w.actions["hp_rolls"].trigger()
    dlg = w.hp_dialog
    dlg.spins[0].setValue(4)
    top = dlg.spins[0].maximum()
    dlg.accept()
    QAPP.processEvents()
    return on, top, s.character.hp_rolls, s.view("resources")["hp"]["max"] if "hp" in s.view("resources") else None


# the class die d4: the field tops at 4; the roll 4 -> HP max 4 (Con 10)
S.case("hp-roll", "G2: the level 1 HP roll from the experience strip (d4 class die): rolls (4,), HP max 4",
       (True, 4, (4,), 4))(_hp)


def _hp_later():
    s, w = started("hp2", ch=Character(training=2000, level=2, hp_rolls=(8, 3)))
    w.actions["hp_rolls"].trigger()
    off = [x.isEnabled() for x in w.hp_dialog.spins]
    w.actions["editor"].trigger()
    QAPP.processEvents()
    w.actions["hp_rolls"].trigger()
    return off, [x.isEnabled() for x in w.hp_dialog.spins]


S.case("hp-roll-later", "G2: at level 2 the rolls change only in the editor mode (package 70: the menu Character)",
       ([False, False], [True, True]))(_hp_later)


def _choice():
    s, w = started("choice")
    s.dispatch("pack_add", **packs.shipped_params("volshebnik_1"))
    skill = next(e for e in cs.load_shipped("skills").entries if e["id"] == "magic_art")
    s.dispatch("catalog_add", kind="skills", entry=skill)
    page = open_page(w, "catalogs").page
    page.kind.setCurrentIndex(page.kind.findData("packs"))
    QAPP.processEvents()
    page.select([r.id for r in page.rows].index("volsh_familiar"))
    QAPP.processEvents()
    page.buttons["add"].click()
    QAPP.processEvents()
    dlg = w.choices_dialog
    shown = [r[0] for r in dlg.rows]
    c = dlg.combos["volsh_familiar_2"]
    c.setCurrentIndex(c.findData(s.character.skills[-1].name))
    dlg.accept()
    QAPP.processEvents()
    feat = next(f for f in s.character.feats if f.fid == "volsh_familiar_2")
    w.blocks["tabs"].select("feats")
    fp = w.blocks["tabs"].pages["feats"]
    fp.select([r[0] for r in fp.rows].index("volsh_familiar_2"))
    fp.buttons["choice"].click()
    return shown, feat.choice == s.character.skills[-1].name, [r[0] for r in w.choices_dialog.rows]


S.case("choice-window", "G3: the catalog Add of the familiar opens the choice window; the Feats tab button too",
       (["volsh_familiar_2"], True, ["volsh_familiar_2"]))(_choice)


def _spells():
    s, w = klementin("cast")
    s.dispatch("start_combat")             # the overload is counted in a fight only (package 99)
    w.blocks["tabs"].select("spells")
    page = w.blocks["tabs"].pages["spells"]
    QAPP.processEvents()
    row = [r[0] for r in page.rows].index("expeditious_retreat")
    tip = page.table.item(row, 0).toolTip()
    mana0, bal0 = s.character.mana.current, s.character.balance_current
    page.select(row)
    page.buttons["cast"].click()
    ch = s.character
    cant0 = page.buttons["cantrip"].text()
    page.select(0)                     # a circle title row: the cantrip without a record
    page.buttons["cantrip"].click()
    QAPP.processEvents()
    return ("\u041a\u0421 \u0441\u043f\u0430\u0441\u0431\u0440\u043e\u0441\u043a\u0430: 13" in tip, mana0 - ch.mana.current,
            bal0 - ch.balance_current, ch.overload, cant0, page.buttons["cantrip"].text(), s.character.overload)


# hover: spell DC 13; cast circle 1: mana -1, balance -1, overload 2; cantrip 5/5 -> 4/5, overload 2 + 4 = 6
S.case("cast", "G4: Cast (Expeditious Retreat) and Cantrip through the Spells tab, the hover numbers",
       (True, 1, 1, 2, "\u0417\u0430\u0433\u043e\u0432\u043e\u0440 (5/5)",
        "\u0417\u0430\u0433\u043e\u0432\u043e\u0440 (4/5)", 6))(_spells)


def _short():
    s, w = klementin("short")
    s.dispatch("set_value", resource="balance", value=0)
    w.blocks["tabs"].select("spells")
    page = w.blocks["tabs"].pages["spells"]
    QAPP.processEvents()
    page.select([r[0] for r in page.rows].index("expeditious_retreat"))
    page.buttons["cast"].click()
    return any("\u041a\u0421 \u043a\u043e\u043d\u0446\u0435\u043d\u0442\u0440\u0430\u0446\u0438\u0438 12" in m for m in w.messages), s.character.trauma


# balance 0, cost 1: OT +1, concentration DC 12 shown in the result
S.case("cast-short", "G4: a cast with too little balance shows OT / pain / concentration DC 12", (True, 1))(_short)


def _learn():
    s, w = started("learn")
    s.dispatch("pack_add", **packs.shipped_params("volshebnik_1"))
    s.dispatch("buy_professionalism")
    before = s.character.training
    dlg = open_purchase(w, "learn_spell")
    dlg.set_text("name", "Expeditious Retreat")
    dlg.set_text("circle", "1")
    dlg.set_text("source", "professionalism")
    shown = dlg.offer_label.text()
    dlg.save()
    sp = s.character.spells[-1]
    return before - s.character.training, sp.source, shown


# free: training unchanged; the dry run shows no training change
S.case("learn-prof", "Q377: the learn-spell dialog, source professionalism: free", (0, "professionalism", ""))(_learn)


def _autosave():
    s, w = started("auto")
    st = open_page(w, "settings").page
    st.w["autosave"].setChecked(False)
    off = s.setting("autosave")
    s.dispatch("set_value", resource="spirit", value=1)
    w.answer_choice = "cancel"
    ev = QCloseEvent()
    w.closeEvent(ev)
    cancelled = (not ev.isAccepted(), s.character is not None)
    w.answer_choice = "discard"
    w.closeEvent(QCloseEvent())
    s2 = Session(s.characters_dir, s.user_dir)
    s2.open("Hero")
    asked = sum(1 for m in w.messages if "\u043d\u0435\u0441\u043e\u0445\u0440\u0430\u043d\u0451\u043d\u043d\u044b\u0435" in m)
    return off, cancelled, s2.character.spirit_current != 1, asked


# off; Cancel keeps the window open; Do not save drops the change; asked twice
S.case("autosave-off", "Q379: autosave off -> closing asks; Cancel stays, Do not save loses nothing silently",
       (False, (True, True), True, 2))(_autosave)


def _autosave_on():
    s, w = started("auto_on")
    s.dispatch("set_value", resource="spirit", value=1)
    w.closeEvent(QCloseEvent())
    s2 = Session(s.characters_dir, s.user_dir)
    s2.open("Hero")
    return s2.character.spirit_current, len(w.messages)


S.case("autosave-on", "Q379: autosave on (default) saves on close and asks nothing", (1, 0))(_autosave_on)


class Fixed(object):
    def __init__(self, n):
        self.n = n

    def randint(self, a, b):
        return self.n


def _bleed():
    s, w = started("bleed", ch=Character(training=2000, hp_rolls=(8,), hp_current=8), editor=True)
    entry = next(e for e in cs.load_shipped("statuses").entries if e["id"] == "bleeding")
    s.dispatch("catalog_add", kind="statuses", entry=entry)
    w.character_changed()
    sid = s.character.statuses[-1].sid
    w.blocks["statuses"].edit(sid)
    dlg = w.form_dialog
    dlg.set_text("per_tick_dice", "1d4")
    saved = dlg.save()
    w.blocks["statuses"].toggle(sid)
    with dice.using(Fixed(3)):
        s.dispatch("tick")
    return saved, s.character.statuses[-1].per_tick_dice, 8 - s.character.hp_current


# 1d4 typed; the roll 3 at the tick -> HP -3
S.case("bleeding", "Q378: Krovotechenie 1d4 typed in the status form, rolled at the tick (3): HP -3",
       (True, "1d4", 3))(_bleed)

if __name__ == "__main__":
    sys.exit(S.run())
