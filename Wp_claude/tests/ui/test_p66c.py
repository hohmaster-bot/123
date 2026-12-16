"""Package 66, part C: the tabs Inventory, Unload, Doll, Base: UI/TABS_INVENTORY.md names every control of
the tabs of today (package 69), and their wireframes (tools/ds_tabs.py) hide nothing: every text fits its box, every box stands
inside the tab, every item of the character is shown or counted.
Run: python Wp_claude/tests/ui/test_p66c.py"""
import os
import re
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
for p in (os.path.join(HERE, "..", "core"), os.path.join(HERE, "..", "..", "tools"), ROOT):
    sys.path.insert(0, p)
from _runner import Suite  # noqa: E402

try:
    import PySide6  # noqa: F401
except ImportError:
    print("SKIP test_p66c: PySide6 is not installed")
    sys.exit(0)
import ds_tabs  # noqa: E402
from wp.ui import tab_base, tab_doll, tab_gear, tab_pouch  # noqa: E402
from wp.ui.tab_pages import EDIT, REMOVE  # noqa: E402

S = Suite("test_p66c")
TMP = tempfile.mkdtemp(prefix="wp_p66c_")
DATA = ds_tabs.sessions(TMP)
DOC = open(os.path.join(ROOT, "Wp_claude", "UI", "TABS_INVENTORY.md"), encoding="utf-8").read()
ALL = [(c, w, t) for c in ds_tabs.CASES for w in ds_tabs.SIZES for t in ds_tabs.TABS]
LINE = 1.2                             # a line of text is at least this part of its font size high


def section(title_part):
    return next(x for x in DOC.split("\n## ") if title_part in x.split("\n")[0])


@S.case("doc-controls", "package 66 C1: every button and field of the four tabs stands in the table of its tab", [])
def _():
    pages = ((tab_gear.InventoryPage, "\u0418\u043d\u0432\u0435\u043d\u0442\u0430\u0440\u044c", ("meets", EDIT, REMOVE, "money", "count", "weight")),
             (tab_pouch.PouchPage, "\u0420\u0430\u0437\u0433\u0440\u0443\u0437\u043a\u0430", (EDIT, REMOVE, "delete_empty")),
             (tab_doll.DollPage, "\u041a\u0443\u043a\u043b\u0430", ("tiles", "ready_tiles", "click")),
             (tab_base.BasePage, "\u0411\u0430\u0437\u0430", ("tower", "slots_button", "buy_slots", EDIT, REMOVE)))
    out = []
    for cls, title, more in pages:
        names = set(re.findall(r"`(\w+)`", section("\u00ab%s\u00bb" % title)))
        out += ["%s.%s" % (cls.TAB, k) for k in cls.ACTIONS + more if k not in names]
    return out


@S.case("doc-commands", "package 66 C1: the commands the document calls commands without a button have none in the tabs", [])
def _():
    text = "".join(open(os.path.join(ROOT, "wp", "ui", f), encoding="utf-8").read()
                   for f in ("tab_gear.py", "tab_pouch.py", "tab_doll.py", "tab_base.py", "item_dialogs.py"))
    part = DOC.split("\n## ")
    names = re.findall(r"^\| `(.+?)\|", "\n".join(x for x in part if "set_item_masterwork" in x), re.M)
    ids = [x for n in names for x in re.findall(r"(\w+)`", "`" + n) if x != "use_consumable"]
    return [x for x in ids if '"%s"' % x in text] + ([] if len(ids) >= 3 else ["too few: %r" % ids])


@S.case("inside", "package 66 C2, DESIGN_SYSTEM 16.1: every box of the wireframes stands inside the tab", [])
def _():
    bad = []
    for c, w, t in ALL:
        its, tw, th = ds_tabs.items(DATA[c], w, t)
        bad += [(c, w, t, it["text"][:20]) for it in its
                if it["x"] < 0 or it["y"] < 0 or it["x"] + it["w"] > tw or it["y"] + it["h"] > th or it["w"] < 1]
    return bad


@S.case("not-cut", "package 66 C2, DESIGN_SYSTEM 16.1: no text is cut: its lines fit the height of its box", [])
def _():
    return [(c, w, t, it["text"][:30]) for c, w, t in ALL for it in ds_tabs.items(DATA[c], w, t)[0]
            if it["lines"] * it["px"] * LINE > it["h"] + 1]


@S.case("nothing-hidden", "package 66 C2, principle 3: the Inventory shows every item of the character or says how many "
        "it shows; the Doll shows every slot and a worn item without a slot", [])
def _():
    bad = []
    for c in ds_tabs.CASES:
        for w in ds_tabs.SIZES:
            texts = [it["text"] for it in ds_tabs.items(DATA[c], w, "inventory")[0]]
            names = [x.name for x in DATA[c]["items"]]
            if [n for n in names if n not in texts] and ds_tabs.dw.tr("layout.scroll", n=0, all=len(names))[-6:] not in "".join(texts):
                bad.append((c, w, "inventory"))
            texts = "\n".join(it["text"] for it in ds_tabs.items(DATA[c], w, "doll")[0])
            bad += [(c, w, e) for e, _i in DATA[c]["doll"] if ds_tabs.dw.tr("slot." + e) not in texts]
            bad += [(c, w, x.name) for x in DATA[c]["items"] if (x.equipped or x.in_hands) and x.name not in texts]
    return bad


@S.case("one-main", "DESIGN_SYSTEM principle 5: one main button in the card of the chosen item (the warrior's shield in "
        "the hand: Take off)", (2, True))
def _():
    its = ds_tabs.items(DATA["warrior"], 1366, "inventory")[0]
    main = [it["text"] for it in its if it["kind"] == "main" and it["y"] > 40]
    return len(main), ds_tabs.dw.tr("tabs_page.inventory.unequip") in main        # the filter chosen + the button


if __name__ == "__main__":
    code = S.run()
    shutil.rmtree(TMP, ignore_errors=True)
    sys.exit(code)
