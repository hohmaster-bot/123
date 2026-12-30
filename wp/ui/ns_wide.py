"""What covers the fighting screen (package 101, B1, B8): the one way back "<- To the fight", at the upper right corner of every unfolded tab,
of the page of a creature and of every own window of the program; Esc does the same. And the columns of a wide page: no line of a list is
longer than MOST px, so a number stands beside its name."""
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QHBoxLayout, QVBoxLayout, QWidget

from wp.ui import ns_kit as nk
from wp.ui import ns_look as lk
from wp.ui import screen_pick
from wp.ui.tab_pages import is_expanded

MOST, LEAST, COLUMNS = 700, 520, 3     # px at 100 %: the longest line of a list, the narrowest column of a wide page; so many columns
BACK, EDGE, GAP = 139, 8, 10           # px at 100 %: the button, its place from the right edge, the air before it


class WidePage:
    """A mixin of the pages whose rows stand in columns while the page is unfolded: they are made anew when it unfolds, folds or gets wider."""

    def sync_expand(self):
        super().sync_expand()
        self.wide_again()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        if self.expanded() and event.oldSize().width() != event.size().width():
            self.wide_again()

    def wide_again(self):
        if self._tr is not None and self.session is not None and self.session.character is not None:
            self._show()


def back_button(tr, do, scale):
    """The same button everywhere."""
    b = nk.Button(nk.LEFT_ARROW + " " + tr("ns.back"), "b")
    b.setToolTip(tr("ns.back_tip"))
    b.setFixedWidth(round(BACK * scale))
    b.clicked.connect(lambda _=False: do())
    return b


def say(block, tr, button):
    """The button "Unfold" of a page; the unfolded page has the button at its corner instead of "Fold" (the former screen keeps "Fold")."""
    whole = is_expanded(block)
    button.setText(tr("tabs_page.collapse" if whole else "tabs_page.expand"))
    if isinstance(button, nk.Button):
        button.sign = lk.LEFT if whole else lk.RIGHT
    if whole and screen_pick.is_new(block.win):
        if not button.isHidden():
            button.hide()
            button.setProperty("gone", True)
    elif button.property("gone") is True:                              # only what was put away here comes back
        button.setProperty("gone", None)
        button.show()


def columns(lines, width, scale, least=LEAST):
    """The widgets of the list `lines` in columns side by side, broken where a section begins, as near to equal heights as that gives."""
    n = max(1, min(COLUMNS, int(width / (least * scale))))
    made = []
    while lines.count():
        w = lines.takeAt(0).widget()
        if w is not None:
            made.append(w)
    holder = QWidget()
    holder.setObjectName("list_inner")
    row = QHBoxLayout(holder)
    row.setContentsMargins(0, 0, 0, 0)
    row.setSpacing(2 * nk.px(scale, "col_gap"))
    parts = [[]]
    for w in made:                                                     # a section stays whole
        if w.property("section") is True and parts[-1]:
            parts.append([])
        parts[-1].append(w)
    high = [sum(w.sizeHint().height() + lines.spacing() for w in p) for p in parts]
    if len(parts) == 1 and len(made) > n:                               # one long list without headings: equal parts
        size = -(-len(made) // n)
        parts = [made[i:i + size] for i in range(0, len(made), size)]
        high = [1] * len(parts)
    share, at, filled = sum(high) / n, 0, 0
    cols = [[] for _ in range(n)]
    for p, h in zip(parts, high):
        if filled and filled + h / 2 > share * (at + 1) and at < n - 1:
            at += 1
        cols[at] += p
        filled += h
    for c in cols:
        w = QWidget()
        w.setObjectName("list_inner")
        w.setMaximumWidth(round(MOST * scale))
        lay = QVBoxLayout(w)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(lines.spacing())
        for x in c:
            lay.addWidget(x)
        lay.addStretch(1)
        row.addWidget(w, 1)
    if n == 1:
        row.addStretch(0)
    row.setAlignment(Qt.AlignLeft)
    lines.addWidget(holder)
    return holder
