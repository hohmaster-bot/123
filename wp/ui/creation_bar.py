"""The bar of a purse of the creation window (package 82 B4a): the whole purse cut into the shares of the sections,
each with its name and number (in the hover when narrow), the rest "not spent". Colours of the theme; the shares are
told apart by their words and by the lines between them, not by colour alone."""
from PySide6.QtCore import QRectF, QSize, Qt, Signal
from PySide6.QtGui import QColor, QPainter, QPen
from PySide6.QtWidgets import QSizePolicy, QToolTip, QWidget

from wp.theme import qss

PAD = 6                                # px of air inside a share


class PurseBar(QWidget):
    picked = Signal(str)               # the id of the clicked share

    def __init__(self, win, shares, total, rest_text, over_text=""):
        """shares = ((id, name, amount), ...) of `total`; rest_text = the words of what is left."""
        super().__init__()
        self.shares, self.total, self.rest_text, self.over_text = tuple(shares), total, rest_text, over_text
        theme = win.main.theme()
        self.colors = qss.all_colors(theme, qss.fallback_of(theme))
        self.setMouseTracking(True)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        self.setAccessibleName("; ".join(["%s %s" % (n, a) for _i, n, a in self.shares] + [over_text or rest_text]))
        self.parts = []                # (rect, id, the words)

    def sizeHint(self):
        return QSize(200, max(28, self.fontMetrics().height() * 2))

    def minimumSizeHint(self):
        return QSize(80, self.sizeHint().height())

    def _color(self, name):
        return themes_color(self.colors[name])

    def paintEvent(self, _event):
        p = QPainter(self)
        w, h = self.width() - 1, self.height() - 1
        p.fillRect(QRectF(0, 0, w, h), self._color("surface"))
        spent = sum(a for _i, _n, a in self.shares)
        whole = max(self.total, spent, 1)
        self.parts, x = [], 0.0
        for k, (sid, name, amount) in enumerate(self.shares):
            width = w * amount / whole
            rect = QRectF(x, 0, width, h)
            over = bool(self.over_text)
            fill = self._color("danger" if over else "accent")
            if k % 2 and not over:
                fill = fill.darker(125)
            p.fillRect(rect, fill)
            p.setPen(QPen(self._color("background"), 2))
            p.drawLine(rect.topRight(), rect.bottomRight())
            self._words(p, rect, "%s %d" % (name, amount), "accent_text")
            self.parts.append((rect, sid, "%s: %d" % (name, amount)))
            x += width
        if not self.over_text and x < w:
            rect = QRectF(x, 0, w - x, h)
            self._words(p, rect, self.rest_text, "text")
            self.parts.append((rect, "", self.rest_text))
        p.setPen(QPen(self._color("control_outline"), 1))
        p.drawRect(QRectF(0, 0, w, h))
        p.end()

    def _words(self, p, rect, text, color):
        if self.fontMetrics().horizontalAdvance(text) + 2 * PAD <= rect.width():
            p.setPen(self._color(color))
            p.drawText(rect, Qt.AlignCenter, text)

    def _at(self, pos):
        return next((x for x in self.parts if x[0].contains(pos)), None)

    def mouseMoveEvent(self, event):
        found = self._at(event.position())
        QToolTip.showText(event.globalPosition().toPoint(), found[2] if found else "", self)

    def mousePressEvent(self, event):
        found = self._at(event.position())
        if found and found[1]:
            self.picked.emit(found[1])


def themes_color(value):
    """A theme colour (#rrggbb or #rrggbbaa) as a QColor."""
    v = str(value)
    if len(v) == 9:
        return QColor(int(v[1:3], 16), int(v[3:5], 16), int(v[5:7], 16), int(v[7:9], 16))
    return QColor(v)

