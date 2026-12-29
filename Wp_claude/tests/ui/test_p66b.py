"""Package 66, part B: the REAL read-only character sheet (View -> "Character sheet", F2; UI/DESIGN_SYSTEM.md section 8).
Expected: by hand from RULES for the level-1 characters (below), and for EVERY number of the page the value of the view
the game screens use. Windows need PySide6 (offscreen).
By hand, the demo warrior: HP 10, Con 14 (+2), level 1. Max BP = 10 / 4 rounded up = 3 (rest.md); balance recovery =
level 1 + 2 = 3 (resources.md); HP per 1 BP = 2 + level 1 = 3 (rest.md); BAB of the class 1. Klementin: HP 4 -> max BP
1; Con 11 (+0) -> recovery 1; the goddess' blessing doubles the natural regeneration: HP per 1 BP = 3 * 2 = 6.
Run: python Wp_claude/tests/ui/test_p66b.py"""
import os
import re
import shutil
import sys
import tempfile
from dataclasses import replace

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
for p in (os.path.join(HERE, "..", "core"), os.path.join(HERE, "..", "..", "tools"), ROOT):
    sys.path.insert(0, p)
from _runner import Suite  # noqa: E402

try:
    import PySide6  # noqa: F401
except ImportError:
    print("SKIP test_p66b: PySide6 is not installed")
    sys.exit(0)
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
from PySide6.QtWidgets import QAbstractButton, QLabel, QApplication  # noqa: E402

QAPP = QApplication.instance() or QApplication([])
import demo_characters as demo  # noqa: E402
from wp.app.session import Session  # noqa: E402
from wp.model import notebook as nb  # noqa: E402
from wp.model import sheet_sources, sources  # noqa: E402
from wp.ui import params_logic as pl, sheet_page as sp  # noqa: E402
from wp.ui.window import MainWindow  # noqa: E402

S = Suite("test_p66b")
TMP = tempfile.mkdtemp(prefix="wp_p66b_")
CASES = ("clementine", "warrior", "heavy")
TITLE = "\u041b\u0438\u0441\u0442 \u043f\u0435\u0440\u0441\u043e\u043d\u0430\u0436\u0430: \u0414\u0435\u043c\u043e-\u0432\u043e\u0438\u043d \u0411\u0440\u0430\u043d\u0434"


def open_for(cid, change=None):
    folder = os.path.join(TMP, cid + str(len(os.listdir(TMP))))
    s = Session(os.path.join(folder, "c"), os.path.join(folder, "s"))
    w = MainWindow(s, quiet=True, system_dark=True)
    w.set_setting("language", "ru")
    s.character = dict(demo.CASES)[cid]()
    if change:
        s.character = change(s.character)
    w.refresh_all()
    w.retranslate()
    w.actions["character_sheet"].trigger()
    return s, w, w.page_windows["character_sheet"]


OPEN = {c: open_for(c) for c in CASES}


def shown(dlg):
    """{number: value text} of the page, {section: [(label, value)]}"""
    numbers, secs = {}, {}
    for sid, w in dlg.rows:
        secs.setdefault(sid, []).append((w.label.text(), w.value.text()))
        if w.row.number:
            numbers[w.row.number] = w.value.text()
    return numbers, secs


def expected(s):
    """The same numbers straight from the views of the game screens (no code of the sheet)."""
    sheet, res, d = s.view("sheet"), s.view("resources"), s.view("defense")
    out = {}
    for n in ("fort", "ref", "will", "initiative", "cmb"):
        out[n] = pl.signed(sheet["stats"][n].total)
    out["cmd"], out["speed"] = str(sheet["stats"]["cmd"].total), str(sheet["speed"])
    for n in ("attack_melee", "attack_ranged"):
        out[n] = pl.signed(sheet[n]["total"])
    for key, n in (("hp", "hp_max"), ("spirit", "spirit_max"), ("mana", "mana_max"), ("balance", "balance_max"),
                   ("bp", "sheet:bp_max")):
        if res[key]["max"]:
            out[n] = "%d / %d" % (res[key]["current"], res[key]["max"])
    for a, v in sheet["ability_table"].items():
        out["ability:" + a] = "%d / %d (%s)" % (v["current"], v["current"] + v["damage"] + v["drain"], pl.signed(v["mod"]))
    for n, _tier, _ranks, bonus in s.view("skills"):
        out["skill:" + n] = pl.signed(bonus)
    out["ac:2"] = str(d["modes"]["front"])
    flat = [n for n in OPEN_NUMBERS[s] if n.startswith("ac:") and n != "ac:2"]
    out[flat[0]] = str(d["modes"]["flat_footed"])
    out["sheet:touch"] = str(d["modes"]["touch"])
    cls = s.view("class")
    out["sheet:professionalism"] = str(cls["professionalism"])
    return out


OPEN_NUMBERS = {}
for _c in CASES:
    OPEN_NUMBERS[OPEN[_c][0]] = shown(OPEN[_c][2])[0]
BY_HAND = {"clementine": {"sheet:bp_max": "1 / 1", "sheet:balance_regen": "1", "sheet:rest_heal": "6", "sheet:bab": "0",
                          "sheet:parry": "0", "sheet:touch": "10", "sheet:professionalism": "1"},
           "warrior": {"sheet:bp_max": "3 / 3", "sheet:balance_regen": "3", "sheet:rest_heal": "3", "sheet:bab": "+1",
                       "sheet:parry": "0", "sheet:touch": "11", "sheet:professionalism": "0"},
           "heavy": {"sheet:bp_max": "1 / 2", "sheet:balance_regen": "3", "sheet:rest_heal": "6", "sheet:bab": "0",
                     "sheet:parry": "0", "sheet:touch": "10", "sheet:professionalism": "1"}}


@S.case("opens", "package 66 B: the sheet opens from the menu View and with F2, only with a character; it is an own "
        "window and has no button that changes anything", ("F2", True, TITLE, 0, False))
def _():
    _s, w, dlg = OPEN["warrior"]
    empty = MainWindow(Session(os.path.join(TMP, "e", "c"), os.path.join(TMP, "e", "s")), quiet=True, system_dark=True)
    empty.retranslate()
    a = w.actions["character_sheet"]
    return (a.shortcut().toString(), a in w.menus["view"].actions(), dlg.windowTitle(),
            len([b for b in dlg.findChildren(QAbstractButton) if b is not dlg.pdf]), empty.actions["character_sheet"].isEnabled())


for _cid in CASES:
    @S.case("numbers-" + _cid, "package 66 B: every number equals the value of the view the game screens use", {})
    def _(cid=_cid):
        s, _w, dlg = OPEN[cid]
        got, want = shown(dlg)[0], expected(s)
        return {n: (got.get(n), v) for n, v in want.items() if got.get(n) != v}

    @S.case("by-hand-" + _cid, "RULES/rest.md, resources.md, training.md: the numbers only the sheet shows, by hand",
            BY_HAND[_cid])
    def _(cid=_cid):
        got = shown(OPEN[cid][2])[0]
        return {n: got.get(n) for n in BY_HAND[cid]}

    @S.case("sources-" + _cid, "package 66 B: every number opens its sources like in the game; the counted rows add up "
            "to the total and the total is the shown number", [])
    def _(cid=_cid):
        s, _w, dlg = OPEN[cid]
        bad = []
        for n, text in shown(dlg)[0].items():
            v = s.view("sources", number=n)
            last = int(re.findall(r"-?\d+", text.replace("\u2212", "-").split("(")[0])[-1])
            if v["total"] != last or sum(r["value"] for r in v["rows"] if r["counted"]) != v["total"]:
                bad.append((n, text, v["total"]))
        return bad

    @S.case("russian-" + _cid, "package 66 B: no English word and no raw key on the page or in a hover (a catalog text "
            "that has no Russian yet says so in its hover)", [])
    def _(cid=_cid):
        dlg = OPEN[cid][2]
        bad = []
        for lab in dlg.findChildren(QLabel):
            if re.search(r"[A-Za-z]{2,}", re.sub(r"\b([IVX]+|CMB|CMD)\b", "", lab.text())):      # package 94B: the abbreviations of the owner
                bad.append(lab.text())
        for _sid, w in dlg.rows:
            tip = re.sub(r"https?://\S+", "", w.toolTip())         # the owner's links inside a text
            if re.search(r"[a-z]+[._:][a-z]+|\{\w+\}", tip) and not tip.startswith(dlg.win.tr("char_sheet.english")):
                bad.append(tip[:80])
            if tip and not re.search("[\u0400-\u04ff]", tip):
                bad.append(tip[:80])
        return bad


ROWS = {"warrior": {"bp_max": {"bp_cap": 3}, "balance_regen": {"level": 1, "stat_con": 2},
                    "touch": {"ac_base": 10, "layer_dodge": 1}, "bab": {"class": 1}, "rest_heal": {"short_rest_free": 3}},
        "clementine": {"bp_max": {"bp_cap": 1}, "balance_regen": {"level": 1}, "touch": {"ac_base": 10},
                       "rest_heal": {"short_rest_free": 3, "rest_regen": 3}, "professionalism": {"professionalism": 1}}}


@S.case("rows-by-hand", "RULES/rest.md, resources.md, defense.md: the PARTS of the sheet numbers by hand, with no "
        "left-over row (the row of a limit may not hide a wrong part)", ROWS)
def _():
    out = {}
    for cid, want in ROWS.items():
        ch = OPEN[cid][0].character
        out[cid] = {n: {r["id"]: r["value"] for r in sources.view(ch, "sheet:" + n)["rows"] if r["value"]} for n in want}
    return out


@S.case("order", "DESIGN_SYSTEM section 8: the order of the sections; an empty section is not on the sheet (the demo "
        "warrior: no drives, no mana, no race; his maneuvers, his armor)", (True, True, False, False))
def _():
    secs = {c: [x.sid for x, _t in OPEN[c][2].data] for c in CASES}
    ordered = all(v == [x for x in sp.ORDER if x in v] for v in secs.values())
    labels = [lab for rows in shown(OPEN["warrior"][2])[1].values() for lab, _v in rows]
    tr = OPEN["warrior"][1].tr
    return ordered, "drives" in secs["heavy"], bool({"drives", "racials"} & set(secs["warrior"])), tr("resource.mana") in labels


@S.case("skill-marks", "DESIGN_SYSTEM section 8: an advanced skill has the star, a specialized one the cross-star, and "
        "the hover names the word", (4, 1, True, True))
def _():
    _s, w, dlg = OPEN["clementine"]
    rows = [r for sid, r in dlg.rows if sid == "skills"]
    adv = [r for r in rows if r.mark.text() == "\u2605"]
    spec = [r for r in rows if r.mark.text() == "\u272a"]
    return (len(adv), len(spec), all(w.tr("tier.advanced") in r.toolTip().split("\n") for r in adv),
            all(w.tr("tier.specialized.full") in r.toolTip().split("\n") for r in spec))


@S.case("click", "package 66 B: a click on a number opens its Sources (read-only for the numbers of the sheet)",
        ("sheet:parry", False))
def _():
    s, w, dlg = OPEN["warrior"]
    row = next(r for _sid, r in dlg.rows if r.row.number == "sheet:parry")
    row.value.clicked.emit()
    v = s.view("sources", number="sheet:parry")
    return w.sources.number, v["editable_target"]


@S.case("live", "package 66 B: the open sheet follows the character (a wound: HP 12 -> 9; package 77: level 1 of a fighter = 10, Con +2)", ("12 / 12", "9 / 12"))
def _():
    s, _w, dlg = open_for("warrior")
    before = shown(dlg)[0]["hp_max"]
    s.dispatch("take_damage", amount=3)
    return before, shown(dlg)[0]["hp_max"]


@S.case("drives-courts", "DESIGN_SYSTEM section 8: the drives with their numbers, the courts with trust and tier",
        [("Honour", "3"), (True, True)])
def _():
    def change(ch):
        return replace(ch, drives=(nb.Drive(did="d", name="Honour", level=3),),
                       courts=(nb.Court(cid="c", name="Salt", level=5, tier=1),))
    _s, _w, dlg = open_for("warrior", change)
    rows = shown(dlg)[1]["drives"]
    return [rows[0], ("Salt" in rows[1][0], "5" in rows[1][1] and "1" in rows[1][1])]


@S.case("main-window", "package 66 B: opening the sheet changes nothing in the main window (the same blocks in the same "
        "places) and nothing in the character", (True, True))
def _():
    s, w, _dlg = open_for("heavy")
    before = {b: (x.geometry().getRect(), x.isVisible()) for b, x in w.blocks.items()}, s.character
    w.actions["character_sheet"].trigger()
    after = {b: (x.geometry().getRect(), x.isVisible()) for b, x in w.blocks.items()}, s.character
    return before[0] == after[0], before[1] is after[1]


@S.case("sources-known", "package 66 B: the numbers of the sheet are known to the Sources view, others are not",
        (True, False))
def _():
    ch = OPEN["warrior"][0].character
    return all(sources.known(ch, "sheet:" + n) for n in sheet_sources.BUILD), sources.known(ch, "sheet:none")


if __name__ == "__main__":
    code = S.run()
    shutil.rmtree(TMP, ignore_errors=True)
    sys.exit(code)
