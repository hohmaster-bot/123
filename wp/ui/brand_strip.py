"""The strip of stamps (package 84 A, 'THE STRIP'): one stamp for each counted thing with a brand, on top of the item tabs
and of the doll of Lite. Two brands: all grey. More than fit one line: 'form x7'. The hover and the focus say whose it is
and what works; a press selects the first of these things. Nothing with a brand: no strip."""
from PySide6.QtCore import QRectF, QSize, Qt
from PySide6.QtGui import QPainter
from PySide6.QtWidgets import QAbstractButton, QHBoxLayout, QSizePolicy, QToolTip, QWidget

from wp.app import org_data
from wp.ui import icons as ui_icons
from wp.ui import stamp

LEAST = 24                  # the smallest place for the mouse, px (DESIGN_ADDENDUM_1)
GAP = 2                     # UI


class Sign(QAbstractButton):
    def __init__(self, sign, toks, side, count=0):
        super().__init__()
        self.sign, self.toks, self.side, self.count = sign, toks, side, count
        self.setFocusPolicy(Qt.StrongFocus)
        self.setCursor(Qt.PointingHandCursor)
        self.setToolTip(sign.tip)
        self.setAccessibleName(sign.tip)
        self.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Fixed)

    def sizeHint(self):
        high = max(LEAST, self.side + GAP * 2)
        wide = high
        if self.count:
            wide += self.fontMetrics().horizontalAdvance(self.counted()) + GAP
        return QSize(wide, high)

    def counted(self):
        return "\u00d7%d" % self.count

    def focusInEvent(self, event):
        super().focusInEvent(event)
        if event.reason() in (Qt.TabFocusReason, Qt.BacktabFocusReason):
            QToolTip.showText(self.mapToGlobal(self.rect().bottomLeft()), self.sign.tip, self)

    def paintEvent(self, _event):
        p = QPainter(self)
        left = (min(self.width(), self.height()) - self.side) / 2
        stamp.draw(p, QRectF(left, (self.height() - self.side) / 2, self.side, self.side),
                   (self.sign.form, self.sign.color), self.toks)
        p.setPen(self.palette().windowText().color())
        if self.count:
            p.drawText(self.rect().adjusted(self.height(), 0, 0, 0), Qt.AlignVCenter | Qt.AlignLeft, self.counted())
        if self.hasFocus():
            p.drawRect(self.rect().adjusted(0, 0, -1, -1))
        p.end()


class BrandStrip(QWidget):
    def __init__(self, win, on_pick):
        super().__init__()
        self.win, self.on_pick = win, on_pick
        self.signs, self.shown, self.toks, self.side = (), [], {}, LEAST
        self.row = QHBoxLayout(self)
        self.row.setContentsMargins(0, 0, 0, 0)
        self.row.setSpacing(GAP)
        self.row.addStretch(1)
        self.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Fixed)
        self.hide()

    def show_signs(self, session, tr):
        self.signs = org_data.strip(session, tr)
        # the creation window is no program window: there the colours are the ones of the session
        self.toks = ui_icons.tokens(self.win if hasattr(self.win, "_system_dark") else None, session)[0]
        self.side = int(self.toks.get("font_body", self.toks.get("icon", 16)))
        self.setVisible(bool(self.signs))
        self.setFixedHeight(max(LEAST, self.side + GAP * 2))
        self.fill()

    def fill(self):
        for w in self.shown:
            self.row.removeWidget(w)
            w.hide()
            w.deleteLater()
        self.shown = []
        each = max(LEAST, self.side + GAP * 2) + GAP
        rows = [(s, 0) for s in self.signs]
        if len(rows) * each > max(self.width(), each):      # one sign for each organisation, with the number
            firsts = {}
            for s in self.signs:
                firsts.setdefault(s.org, s)
            rows = [(s, sum(1 for x in self.signs if x.org == s.org)) for s in firsts.values()]
        for i, (sign, count) in enumerate(rows):
            w = Sign(sign, self.toks, self.side, count)
            w.clicked.connect(lambda _=False, iid=sign.iid: self.on_pick(iid))
            self.row.insertWidget(i, w)
            self.shown.append(w)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        if event.size().width() != event.oldSize().width() and self.signs:
            self.fill()
