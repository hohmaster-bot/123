"""Package 96, point 5: a grey button always says why; what deletes is red and stands apart; no long grey explanation on the pages of the new
screen. Three heroes, every tab, in a fight and out of it. ASCII only. Run: python Wp_claude/tests/ui/test_p96_grey.py [hero]"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "core"))
import _ns_kit as nsk  # noqa: E402
from _runner import Suite  # noqa: E402
from PySide6.QtWidgets import QAbstractButton, QLabel  # noqa: E402

from wp.ui import components as cp  # noqa: E402
from wp.ui import ns_card as nc  # noqa: E402

S = Suite("test_p96_grey")
LONG = 110                             # letters: more of them in a line of a page belong into its hover


def look(top, where, out):
    for b in top.findChildren(QAbstractButton):
        if b.isVisibleTo(top) and not b.isEnabled() and not str(getattr(b, "reason", b.toolTip)()).strip():
            out.append((where, "no reason", b.text() or b.objectName()))
        if b.isVisibleTo(top) and b.text().startswith("\u0423\u0434\u0430\u043b\u0438\u0442\u044c") and b.property("kind") != cp.DANGER:
            out.append((where, "not red", b.text()))


def add(hero):
    @S.case(hero, "every grey button says why, 'Delete' is red, no page has a long explanation", [])
    def _():
        out = []
        for fight in (True, False):
            _s, w = nsk.window(hero, fight=fight)
            look(w.board, "main", out)
            t = w.blocks["tabs"]
            for tab in t.open_tabs():
                t.select(tab)
                nsk.settle(1)
                look(t, tab, out)
                out += [(tab, "long", x.text()[:40]) for x in t.pages[tab].findChildren(QLabel)
                        if x.isVisibleTo(t) and x.objectName() == "muted" and len(x.text()) > LONG]
            for b in list(w.creatures.found())[:1] if fight else ():
                w.creatures.show_creature(b["head"]["id"])
                nsk.settle(1)
                look(w.creatures.page, "creature", out)
        return out


for h in ("full_ranger", "wizard20", "empty"):
    add(h)


@S.case("grey", "one helper: the reason first, the own hover after it; allowed again = the own hover alone", ("Own", True, "Own"))
def _():
    _s, w = nsk.window("empty")
    from wp.ui import ns_kit as nk
    b = nk.Button("x")
    b.setToolTip("Own")
    cp.grey(b, False, "no_undo")
    one = b.toolTip()
    cp.grey(b, False, "no_undo")
    cp.grey(b, True, "no_undo")
    return b.toolTip(), one == w.tr("why.no_undo") + "\nOwn", b.toolTip()


@S.case("apart", "a card: the button that deletes is red and a line stands before it", ("danger", True))
def _():
    _s, w = nsk.window("empty")
    card = nc.actions(w, None, "t", [("edit", "e", lambda: None), ("delete", "d", lambda: None)])
    at = card.outer.indexOf(card.buttons["delete"])
    return card.buttons["delete"].property("kind"), card.outer.itemAt(at - 1).widget().objectName() == "ns_line"


if __name__ == "__main__":
    sys.exit(S.run())
