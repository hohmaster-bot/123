"""Package 81 B (owner 2026-12-23, RULES/defense_layers.md "The hover"): the mouse over a side of the AC shows the
ranges of the ENEMY's attack roll total against that side. Numbers by hand from the package and RULES.
Run: python Wp_claude/tests/ui/test_p81b.py"""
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
    print("test_p81b: SKIPPED (PySide6 is not installed: pip install PySide6); TOTAL 0")
    sys.exit(0)

from wp.app import ladder_text as lt  # noqa: E402
from wp.app import small_card as sc  # noqa: E402
from wp.app.session import Session  # noqa: E402
from wp.core import ac as acm  # noqa: E402
from wp.core import bonuses as bo  # noqa: E402
from wp.i18n import i18n  # noqa: E402
from wp.model.character import ABILITIES, Ability, Character, Item  # noqa: E402
from wp.ui import lite_mode  # noqa: E402
from wp.ui.window import MainWindow  # noqa: E402

S = Suite("test_p81b")
QAPP = QApplication.instance() or QApplication([])
TMP = tempfile.mkdtemp(prefix="wp_p81b_")
SHIELD = Item("sh", "Shield", kind="shield", shield=2, shield_type="heavy", hands=1, hp=10, in_hands=True)


def tr(key, **params):
    return i18n.t(key, "ru", **params)


def settle(n=4):
    for _ in range(n):
        QAPP.processEvents()


VUL = "\u0443\u044f\u0437\u0432\u0438\u043c\u043e\u0441\u0442\u044c \u0432\u0440\u0430\u0433\u0443"
MISS = "\u043c\u0438\u043c\u043e"
DODGE = "\u0443\u043a\u043b\u043e\u043d\u0435\u043d\u0438\u0435"
SHLD = "\u0449\u0438\u0442"
ARMOR = "\u0434\u043e\u0441\u043f\u0435\u0445"
PARRY = "\u043f\u0430\u0440\u0438\u0440\u043e\u0432\u0430\u043d\u0438\u0435"
EXACT = "\u0440\u043e\u0432\u043d\u043e, \u0440\u0435\u0448\u0430\u0435\u0442 \u0413\u041c"
HIT = "\u043f\u043e\u043f\u0430\u043b"
UPTO, FROM = "%d\u2212", "%d+"


def block(*rows):
    """(range text, name) rows -> the rows of the card in words: the name, then the range."""
    return "\n".join("%s  %s" % (r[1], r[0]) for r in rows)


def ladder(*args):
    """The rows of the card without its head (the side and its number)."""
    return sc.plain(lt.side(tr, "x", *args)).split("\n", 1)[1]


AC15 = block((UPTO % 5, VUL), ("6\u20139", MISS), ("10\u201312", DODGE), ("13\u201314", SHLD), ("15", EXACT),
             (FROM % 16, HIT))
AC13 = block((UPTO % 3, VUL), ("4\u20139", MISS), ("10\u201312", DODGE), ("13", EXACT), (FROM % 14, HIT))
# package 83 A1: the vulnerability line is there at 0 and below too
AC10 = block((UPTO % 0, VUL), ("1\u20139", MISS), ("10", EXACT), (FROM % 11, HIT))


# ---------------------------------------------------------------- the lines themselves (core)
def parts(**kw):
    return acm.parts(acm.AcInput(**kw), acm.FRONT)


S.case("ac-8", "package 83 A1: AC 8, the vulnerability line below 0",
       block(("\u0434\u043e \u22122", VUL), ("\u22121\u20137", MISS), ("8", EXACT), (FROM % 9, HIT)))(
    lambda: ladder(parts(dex_mod=-2)))
S.case("ac-5", "package 83 A1: AC 5",
       block(("\u0434\u043e \u22125", VUL), ("\u22124\u20134", MISS), ("5", EXACT), (FROM % 6, HIT)))(
    lambda: ladder(parts(dex_mod=-5)))
S.case("example", "package 81 B: AC 15 with dodge 3 and shield 2", AC15)(
    lambda: ladder(parts(dex_mod=3, shield=2)))
S.case("ac-24", "AC 24 (dodge 3, shield 2, armor 9): the vulnerability line overlaps, every other range keeps its length",
       block((UPTO % 14, VUL), (UPTO % 9, MISS), ("10\u201312", DODGE), ("13\u201314", SHLD), ("15\u201323", ARMOR),
             ("24", EXACT), (FROM % 25, HIT)))(lambda: ladder(parts(dex_mod=3, shield=2, armor=9)))
S.case("low-dex", "Dex 8 (a penalty lowers the base to 9), armor 4: AC 13",
       block((UPTO % 3, VUL), ("4\u20138", MISS), ("9\u201312", ARMOR), ("13", EXACT), (FROM % 14, HIT)))(
    lambda: ladder(parts(dex_mod=-1, armor=4)))
S.case("ac-20", "AC 20: the vulnerability reaches 10, the miss range keeps 1..9",
       block((UPTO % 10, VUL), (UPTO % 9, MISS), ("10\u201319", ARMOR), ("20", EXACT), (FROM % 21, HIT)))(
    lambda: ladder(parts(armor=10)))
S.case("ac-19", "AC 19: the vulnerability ends right under the base: no miss range is left",
       block((UPTO % 9, VUL), ("10\u201318", ARMOR), ("19", EXACT), (FROM % 20, HIT)))(
    lambda: ladder(parts(armor=9)))


# ---------------------------------------------------------------- through the window
def hero(tag, armor=0, grade="none", dex=16):
    ch = Character(abilities={a: Ability(base=dex if a == "dex" else 10) for a in ABILITIES},
                   items=(SHIELD,) + ((Item("a", "Armor", slot="armor", equipped=True, armor=armor, hp=10),) if armor
                                      else ()),
                   armor_grade=grade, shield_grade="heavy")
    s = Session(os.path.join(TMP, tag, "characters"), os.path.join(TMP, tag, "settings"))
    w = MainWindow(s, quiet=True, system_dark=True)
    w.set_setting("language", "ru")
    w.set_setting("hints_off", True)
    s.new("Hero", ch)
    s.save()
    w.files.open_name("Hero")
    w.resize(1440, 900)
    w.show()
    settle()
    return s, w, w.blocks["ac_block"]


def _eight():
    s, w, b = hero("eight")
    tips = {c: cell.toolTip() for c, cell in b.cells.items() if c != "5"}
    w.close()
    return tuple(tips[c].endswith(AC15) for c in "12347"), tips["6"].endswith(AC13) and tips["9"].endswith(AC13), \
        tips["8"].endswith(AC10), \
        "" == "".join(cell.toolTip() for c, cell in b.cells.items() if c == "5")


S.case("eight", "all eight sides through the window: 1 2 3 4 7 carry the shield (AC 15), 6 and 9 not (13), 8 loses the "
       "dodge (10); the middle has no list", ((True, True, True, True, True), True, True, True))(_eight)


def _flat_touch():
    s, w, b = hero("modes")
    text = b.modes.toolTip()
    w.close()
    touch = block((UPTO % 3, VUL), ("4\u20139", MISS), ("10\u201312", DODGE), ("13", EXACT), (FROM % 14, HIT))
    flat = "\u0412\u0440\u0430\u0441\u043f\u043b\u043e\u0445  10"
    name = "\u041a\u0430\u0441\u0430\u043d\u0438\u0435  13"
    return text == "\n".join((flat, AC10, name, touch))


S.case("flat-touch", "the flat-footed (10) and the touch (13) have their own numbers: their lists on the line above",
       True)(_flat_touch)


def _parry():
    s, w, b = hero("parry", armor=4, grade="heavy", dex=10)
    tip = b.cells["2"].toolTip()
    far = b.cells["6"].toolTip()
    w.close()
    # parry 6 > armor 4: cell 2 has the shield: 10 + 4 + 2 = 16, with parry 18 (package 93 3.3: one table, two columns)
    none = "\u2014"
    rows = [(VUL, UPTO % 6, UPTO % 8), (MISS, "7\u20139", "9"), (SHLD, "10\u201311", "10\u201311"), (ARMOR, "12\u201315", none),
            (PARRY, none, "12\u201317"), (EXACT, "16", "18"), (HIT, FROM % 17, FROM % 19)]
    want = ["\u0421\u043f\u0435\u0440\u0435\u0434\u0438  16  18", "\u043e\u0431\u044b\u0447\u043d\u043e  " + PARRY] + ["  ".join(x) for x in rows]
    return tip.split("\n") == want, PARRY in far


S.case("parry", "a side with a parry number: one table, the usual number and the parry side by side, a dash where a step does not "
       "exist; a side where one cannot parry has one column", (True, False))(_parry)


def _lite():
    s, w, b = hero("lite")
    want = {c: b.cells[c].toolTip() for c in "12346789"}
    m = lite_mode.of(w)
    m.enter()
    settle()
    d = m.lite.plates["defense"].block
    got = {c: d.cells[c].toolTip() for c in "12346789"}
    m.leave()
    w.close()
    return got == want, got["1"].endswith(AC15)


S.case("lite", "Lite shows the same list on its sides", (True, True))(_lite)

if __name__ == "__main__":
    sys.exit(S.run())
