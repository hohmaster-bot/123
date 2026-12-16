"""Package 67, part D: the small fixes of the owner's answers: the character sheet (no line of class choices, only filled
fields, the CURRENT speed, no race entries that only hold numbers), armor has its slot on the doll, the Rest tab names the
real healing. Run: python Wp_claude/tests/ui/test_p67d.py"""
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
    print("SKIP test_p67d: PySide6 is not installed")
    sys.exit(0)
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
from PySide6.QtWidgets import QApplication  # noqa: E402

QAPP = QApplication.instance() or QApplication([])
import demo_characters as demo  # noqa: E402
from wp.app.session import Session  # noqa: E402
from wp.catalog import armor_catalog as ac  # noqa: E402
from wp.model import doll_layout as dl  # noqa: E402
from wp.model.character import Feat  # noqa: E402
from wp.core.effects import Effect  # noqa: E402
from wp.ui import sheet_page as sp  # noqa: E402
from wp.ui.rest_dialog import open_short_rest  # noqa: E402
from wp.ui.window import MainWindow  # noqa: E402

S = Suite("test_p67d")
TMP = tempfile.mkdtemp(prefix="wp_p67d_")
CASES = dict(demo.CASES)
N = [0]


def window(ch):
    N[0] += 1
    s = Session(os.path.join(TMP, str(N[0]), "c"), os.path.join(TMP, str(N[0]), "s"))
    w = MainWindow(s, quiet=True, system_dark=True)
    w.set_setting("language", "ru")
    s.character = ch
    w.refresh_all()
    w.retranslate()
    return s, w


def sections(ch):
    s, w = window(ch)
    return {x.sid: x.rows for x in sp.page(s, w.tr)}, w.tr


# ---------------------------------------------------------------- 1: the sheet
@S.case("no-specialization", "package 67 D1: the sheet has no line of class choices (Klementin chose a school and two bonds)",
        ["rules", "name", "experience", "level", "class", "race", "type", "languages"])
def _():
    secs, tr = sections(CASES["clementine"]())
    keys = {tr("char_sheet." + k): k for k in ("rules", "name", "experience", "level", "class", "race", "type", "languages")}
    return [keys.get(r.label, r.label) for r in secs["title"]]


@S.case("only-filled", "package 67 D1: a field without a value is not on the sheet (a character without a name, class, race)",
        (False, False, False, 0))
def _():
    secs, tr = sections(replace(CASES["warrior"](), name="", class_id=""))
    labels = [r.label for r in secs["title"]]
    return (tr("char_sheet.name") in labels, tr("char_sheet.class") in labels, tr("char_sheet.race") in labels,
            sum(1 for r in secs["title"] if not r.value.strip()))


@S.case("speed-now", "package 67 D1: ONE line, the current speed: the warrior 20 ft - 5 ft of the chain mail = 15; a mail 60 "
        "heavier: 111 of 139 is a heavy load, -10 ft more = 5 (RULES/gear.md)", (("15",), ("5",)))
def _():
    ch = CASES["warrior"]()
    loaded = replace(ch, items=tuple(replace(i, weight_l=i.weight_l + 60) if i.iid == "chainmail" else i for i in ch.items))
    out = []
    for c in (ch, loaded):
        secs, tr = sections(c)
        out.append(tuple(r.value for r in secs["fight"] if r.number == "speed" and r.label == tr("number.speed")))
    return tuple(out)


@S.case("race-numbers", "package 67 D1 (Q481): the race entries that only hold numbers are not listed, the others are (the "
        "languages entry has its own text)", ["ragmal_languages", "burning_gaze", "magic_body", "bottomless_belly",
                                              "blessing_of_people", "heavy_swing", "hunt_for_incarnations"])
def _():
    ch = CASES["clementine"]()
    secs, _tr = sections(ch)
    names = {f.title: f.fid for f in ch.feats}
    return [names[r.label] for r in secs["racials"]]


@S.case("only-numbers", "what counts as 'only numbers': scores, mana, speed, the type; a text (with numbers too), a use or a "
        "resistance does not", (True, True, True, False, False, False, False))
def _():
    f = Feat(fid="x", title="X", source="race:y")
    return (sp.only_numbers(replace(f, effects=(Effect("stat:con", 2),))), sp.only_numbers(replace(f, type_tags=("elf",))),
            sp.only_numbers(replace(f, brought=("base_speed:20",))), sp.only_numbers(replace(f, text="Sees in the dark")),
            sp.only_numbers(replace(f, effects=(Effect("resist:fire", 5),))), sp.only_numbers(f),
            sp.only_numbers(replace(f, text="Sees in the dark", effects=(Effect("stat:con", 2),))))


# ---------------------------------------------------------------- 2: the doll
@S.case("worn-on-doll", "package 67 D2 (RULES/doll.md): every worn item of every demo character is visible on the doll",
        {"clementine": (), "warrior": (), "heavy": (), "swift": ()})
def _():
    return {cid: dl.unseen(make()) for cid, make in demo.CASES}


@S.case("chainmail", "package 67 D2: the chain mail of the demo warrior lies in the slot 'armor'; its AC is the same",
        ("armor", "chainmail", 16))
def _():
    ch = CASES["warrior"]()
    s, _w = window(ch)
    return ch.item("chainmail").slot, dl.contents(ch)[0]["armor"], s.view("defense")["modes"]["flat_footed"]


@S.case("catalog-slots", "package 67 D2 (RULES/gear.md): every armor of the catalog goes into the slot 'armor', a shield into "
        "the hands (no slot of its own)", (True, True))
def _():
    rows = [r for s in ac.load_sets().values() for r in s.rows]
    items = [(r, ac.make_item(r, r.aid)) for r in rows]
    return (all(i.slot == "armor" for r, i in items if r.kind != ac.SHIELD),
            all(i.slot == "" and i.hands == 1 for r, i in items if r.kind == ac.SHIELD))


@S.case("unseen", "the check itself: of two mails in one slot the hidden one is named; package 69 (owner Q482): an item "
        "without a slot is a base item and cannot be worn, so it is not named", ("chainmail", ()))
def _():
    ch = CASES["warrior"]()
    mail = ch.item("chainmail")
    hidden = dl.unseen(replace(ch, items=ch.items + (replace(mail, iid="second"),)))
    loose = replace(mail, iid="loose", slot="", armor=0, kind="gear")
    return hidden[0] if len(hidden) == 1 else hidden, dl.unseen(replace(ch, items=ch.items + (loose,)))


# ---------------------------------------------------------------- 3: the rest
def rest_page(w):
    return __import__("wp.ui.page_window", fromlist=["x"]).open_page(w, "rest").page


def _digits(text):
    return [int(x) for x in re.findall(r"\d+", text)]


@S.case("rest-label", "package 67 D3 (RULES/rest.md): 2 + level 1 = 3, doubled for Klementin (blessing_of_people, 100 %) = 6: "
        "the tab, the dialog and the sheet say what the command gives (-5 HP -> +1)", (6, 6, "6", 6))
def _():
    ch = replace(CASES["clementine"](), hp_current=-5)
    s, w = window(ch)
    page = rest_page(w)
    label = _digits(page.summary.text())[0]
    dlg = open_short_rest(page)
    texts = " ".join(x.text() for x in dlg.findChildren(type(page.summary)))
    secs = {x.sid: x.rows for x in sp.page(s, w.tr)}
    sheet = next(r.value for r in secs["fight"] if r.number == "sheet:rest_heal")
    s.dispatch("short_rest")
    return label, 6 if "6" in texts and w.tr("rest_dialog.free", heal=6) in texts else texts, sheet, s.character.hp_current + 5


@S.case("rest-plain", "RULES/rest.md: without any effect the label says 2 + level = 3, as before", (3, 3))
def _():
    s, w = window(replace(CASES["warrior"](), hp_current=1))
    label = _digits(rest_page(w).summary.text())[0]
    s.dispatch("short_rest")
    return label, s.character.hp_current - 1


if __name__ == "__main__":
    code = S.run()
    shutil.rmtree(TMP, ignore_errors=True)
    sys.exit(code)
