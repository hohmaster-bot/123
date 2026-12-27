"""Package 59 in the window (offscreen; without PySide6 the suite is SKIPPED, exit 0). Klementin (make_clementine).
- P1 GP28: every number of the parameters block (9) and every row of the resources block (HP, balance, spirit, mana,
  comfort and the 2 class pools = 7) has a hover: the name and value, the rule line, the breakdown, "Shchelchok";
  3..7 lines; no raw key ("source.", "number.", "tip.") anywhere. The mana hover is the breakdown of the Sources
  (class Volshebnik 2 + Ragmal mana 6 = 8, the same rows as the dialog); a single source says "istochnik: <name>".
  Clicking a number still opens the Sources dialog. The bottom strip numbers have hovers too. Screenshots:
  parameters_hover_dark.png, resources_hover_dark.png.
- P2 GP41: "Dobavit' predmet" Posokh 15 L and Zel'e 2 L x 3 in the unload: the load Sources name both items with
  their L and place, the unload 6 of 10 and the formula; the hover names them. Screenshot sources_load_dark.png.
- P4 GP43: the Fort Sources name "Blagoslovenie bogini lyudej" as a race ability; no cell of any Sources dialog of
  Klementin shows a raw key, the "source." prefix or an id with "_". Screenshot sources_race_dark.png.
- P5 GP31: the Training tab button opens the base slots Sources (5 stored + Ranniag 3 = 8, the rule set named);
  the Baza tab summary hover says "Zanyato 0 iz 8".
- P6: a status with DR 5 and fire resistance 10: the combat tab defense line shows "SU 5" and the resistance, the
  hover names the status; without them the line is hidden.
Run: python Wp_claude/tests/ui/test_p59.py"""
import os
import re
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
    from PySide6.QtWidgets import QApplication, QLabel
except ImportError:
    print("test_p59: SKIPPED (PySide6 is not installed: pip install PySide6); TOTAL 0")
    sys.exit(0)

import make_clementine as mk  # noqa: E402

from dataclasses import replace  # noqa: E402

from wp.app.session import Session  # noqa: E402
from wp.model import sources as so  # noqa: E402
from wp.ui.window import MainWindow  # noqa: E402

S = Suite("test_p59")
QAPP = QApplication.instance() or QApplication([])
TMP = tempfile.mkdtemp(prefix="wp_p59_")
SHOTS = os.path.join(HERE, "..", "ui_shots")
HOVER_WIDTH = 420
CLICK = "\u0429\u0435\u043b\u0447\u043e\u043a"                       # "Shchelchok"
SOURCE = "\u0438\u0441\u0442\u043e\u0447\u043d\u0438\u043a: "          # "istochnik: "
VOLSH = "\u0412\u043e\u043b\u0448\u0435\u0431\u043d\u0438\u043a"     # "Volshebnik"
CLASS = "\u043a\u043b\u0430\u0441\u0441"                              # "klass"
RACE_ABILITY = "\u0440\u0430\u0441\u043e\u0432\u0430\u044f \u0441\u043f\u043e\u0441\u043e\u0431\u043d\u043e\u0441\u0442\u044c"
BLESSING = "\u0411\u043b\u0430\u0433\u043e\u0441\u043b\u043e\u0432\u0435\u043d\u0438\u0435 \u0431\u043e\u0433\u0438\u043d\u0438 " \
    "\u043b\u044e\u0434\u0435\u0439"
STAFF = "\u041f\u043e\u0441\u043e\u0445"                              # "Posokh"
POTION = "\u0417\u0435\u043b\u044c\u0435"                             # "Zel'e"
RANNIAG = "\u0420\u0430\u043d\u043d\u0438\u0430\u0433"                # "Ranniag"
STONE = "\u041a\u0430\u043c\u0435\u043d\u043d\u0430\u044f \u043a\u043e\u0436\u0430"   # "Kamennaya kozha"
DR5 = "\u0421\u0423 5"                                                # "SU 5"
RAW_KEY = re.compile(r"(?<![A-Za-z])(source|number|tip|sources|layer)\.[a-z]")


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


def hover_shot(w, text, name):
    lab = QLabel(text)                 # the hover as the player sees it (a tooltip cannot be grabbed)
    lab.setFont(w.font())
    lab.setStyleSheet("background: #1e1f22; color: #e6e6e6; padding: 8px; border: 1px solid #555;")
    lab.setMinimumWidth(HOVER_WIDTH)
    lab.adjustSize()
    os.makedirs(SHOTS, exist_ok=True)
    return bool(lab.grab().save(os.path.join(SHOTS, name), "PNG"))


def dialog_shot(dlg, name):
    dlg.resize(640, 420)
    QAPP.processEvents()
    os.makedirs(SHOTS, exist_ok=True)
    return bool(dlg.grab().save(os.path.join(SHOTS, name), "PNG"))


def raw(text):
    """A raw i18n key ("source.x", "tip.x" ...), never a RULES file name ("resources.md")."""
    return bool(RAW_KEY.search(text))


def good_tip(t):
    lines = t.split("\n")
    return bool(t) and 3 <= len(lines) <= 7 and CLICK in lines[-1] and not raw(t)


# ------------------------------------------------------------------ P1 hovers
def _parameters():
    s, w = klementin("params")
    par = w.blocks["parameters"]
    tips = {nid: c.toolTip() for nid, c in par.cells.items()}
    ok = [nid for nid, t in tips.items() if good_tip(t)]
    will = tips["will"]
    opened = par.open_sources("cmd")
    shot = hover_shot(w, tips["speed"] + "\n\n" + tips["will"], "parameters_hover_dark.png")
    strip_tips = [c.toolTip().replace(w.tr("tip.click_ot"), CLICK) for nid, c in w.blocks["identity"].state.cells.items()
                  if nid != "round"]      # package 84: the round shows only in a fight
    w.close()
    return (len(ok), len(tips), (SOURCE + VOLSH + " (" + CLASS + ")") in will, opened is not None and
            opened.table.rowCount() > 0, all(good_tip(t) for t in strip_tips), shot)


S.case("params", "9 of 9 numbers have a hover of 3-7 lines without raw keys; Will: 'istochnik: Volshebnik (klass)'; "
       "the click opens the Sources; the state line of the header too (package 70); screenshot",
       (9, 9, True, True, True, True))(_parameters)


def _resources():
    s, w = klementin("res")
    res = w.blocks["resources"]
    tips = {rid: r.toolTip() for rid, r in res.rows.items()}
    ok = [rid for rid, t in tips.items() if good_tip(t)]
    mana = tips["mana"]
    want = VOLSH + " (" + CLASS + ") 2 + "
    rows = s.view("sources", number="mana_max")["rows"]
    counted = sorted(r["value"] for r in rows if r["counted"] and r["value"])
    comfort = res.open_sources("comfort")
    shot = hover_shot(w, mana + "\n\n" + tips["balance"], "resources_hover_dark.png")
    w.close()
    return len(ok), len(tips), want in mana, "= 8" in mana, counted, comfort is not None, shot


S.case("resources", "7 of 7 rows have a hover (package 65: the staff bond has 1 pool, the book bond had 2); mana: "
       "'Volshebnik (klass) 2 + ... = 8' = the Sources rows 2 and 6; comfort opens its Sources; screenshot", (7, 7, True, True, [2, 6], True, True))(_resources)


# ------------------------------------------------------------------ P2 load
def _load():
    s, w = klementin("load")
    r1 = s.dispatch("add_own_item", name=STAFF, weight_l=15, slot="back")
    r2 = s.dispatch("add_own_item", name=POTION, weight_l=2, quantity=3, place="pouch")
    QAPP.processEvents()
    dlg = w.blocks["identity"].state.open("load")         # package 70: the weight stands in the header
    text = dlg.total.text() + "\n" + dlg.extra.text()
    tip = w.blocks["identity"].state.cells["load"].toolTip()
    shot = dialog_shot(dlg, "sources_load_dark.png")
    w.close()
    return (r1.ok, r2.ok, (STAFF + ": 15 \u0431") in text, (POTION + ": 6 \u0431") in text, "6 \u0438\u0437 10 \u0431" in text,
            "109 \u0431" in text, STAFF in tip and "31 / 139" in tip, not raw(text), shot)


S.case("load", "Posokh 15 L, Zel'e 3 x 2 L in the unload: the dialog names both with the weight in b (package 72) and the place, the unload 6 of 10, "
       "the formula (109 L); the hover names the staff, 31 / 139 (with the stick of 10, package 72; the shift +3 B of the blessing: 109 + 30); screenshot",
       (True, True, True, True, True, True, True, True, True))(_load)


# ------------------------------------------------------------------ P4 race ability names, no raw keys
def _cells(dlg):
    out = []
    for i in range(dlg.table.rowCount()):
        out.append(tuple(dlg.table.item(i, c).text() if dlg.table.item(i, c) else "" for c in range(4)))
    return out


def _race():
    s, w = klementin("race")
    par = w.blocks["parameters"]
    dlg = par.open_sources("fort")
    dlg.show_all.setChecked(True)
    QAPP.processEvents()
    fort = _cells(dlg)
    shot = dialog_shot(dlg, "sources_race_dark.png")
    numbers = list(so.NUMBERS) + ["pool:" + p.pid for p in s.character.pools] + ["ac:2"]
    bad = []
    for n in numbers:
        d = par.open_sources(n)
        d.show_all.setChecked(True)
        QAPP.processEvents()
        for row in _cells(d):
            if raw(" ".join(row)) or "_" in row[0]:
                bad.append((n, row[0]))
        if raw(d.windowTitle() + d.total.text() + d.extra.text()) or "pool:" in d.windowTitle():
            bad.append((n, d.windowTitle()))
    w.close()
    return (BLESSING, RACE_ABILITY, "+2") in [(a, b, c) for a, b, c, _d in fort], bad, shot


S.case("race", "Fort: 'Blagoslovenie bogini lyudej' | race ability | +2; no Sources cell or title of any number shows "
       "a raw key or an id; screenshot", (True, [], True))(_race)


# ------------------------------------------------------------------ P5 base slots
def _base():
    s, w = klementin("base")
    tabs = w.blocks["tabs"]
    tp = tabs.tab_page("training")
    dlg = tp.open_slot_sources()
    names = [r[0] for r in _cells(dlg)]
    total = dlg.total.text()
    bp = tabs.tab_page("base")
    tip = bp.slots_button.toolTip()
    count = bp.buy_slots.text()            # package 69: the counter is the button that buys a slot
    w.close()
    return "8" in total, RANNIAG in names, "0 / 8" in count and bool(tip), not raw(tip)


S.case("base", "the Training tab button: base slots 8 (Ranniag named); the Baza counter '0 / 8' (package 70: the stick is in the hands, the book and the components lie in the bag), its Sources in the hover",
       (True, True, True, True))(_base)


# ------------------------------------------------------------------ P6 defense line
def _defense():
    s, w = klementin("defense")
    b = w.blocks["combat"]
    QAPP.processEvents()
    hidden = not b.defense_row.isVisibleTo(b)
    r = s.dispatch("apply_status", entry={"name": STONE, "effects": [{"target": "dr", "value": 5},
                                                                     {"target": "resist:fire", "value": 10}]})
    QAPP.processEvents()
    texts = [x.text() for x in b.defense_row.labels]
    tips = " ".join(x.toolTip() for x in b.defense_row.labels)
    shown = b.defense_row.isVisibleTo(b)
    w.close()
    return hidden, r.ok, shown, DR5 in texts, any("10" in t for t in texts[1:]), STONE in tips


S.case("defense", "no DR: the line hidden; a status DR 5 + fire 10: 'SU 5' and the resistance shown, the hover names "
       "the status", (True, True, True, True, True, True))(_defense)

def _dice():
    s, w = klementin("dice")
    from wp.app import dice_shown
    ch = s.character
    axe = {"damage_small": "1d10", "damage_medium": "1d12"}
    large, small = (dice_shown.text(w.tr, replace(ch, size=z), axe) for z in ("large", "small"))
    w.close()
    return "3d6" in large and "1d12" in large, "1d10" in small and "1d12" in small


S.case("dice", "P8 (Q421): the dice of a large and of a small character stand with the usual ones beside them (package 93 3.2)",
       (True, True))(_dice)

if __name__ == "__main__":
    sys.exit(S.run())
