"""One cell of the quick panel (package 74, UI/DESIGN_SYSTEM.md 10.4): the own picture, a line picture or the short name in
the middle, the key in the upper corner, charges / a quantity / rounds / a bonus in the lower one; dimmed when a press
would be refused now; a status that is on has the accent border. Painted, so a cell keeps its size whatever it holds."""
from PySide6.QtCore import QRect, QRectF, Qt, QTimer
from PySide6.QtGui import QColor, QFont, QFontMetrics, QPainter, QPixmap
from PySide6.QtWidgets import QPushButton

from wp.app import quick_cells as qc
from wp.ui import components as cp
from wp.ui import icons as ui_icons
from wp.ui import ns_look as lk
from wp.ui import quick_drag
from wp.ui import skins
from wp.ui import slot_icons as si
from wp.ui import stamp

CORNER, NAME = 13, 14                  # px at 100 %: the corners, the short name (UI sizes, not rules)
PAD = 3
ICON = 0.5                             # the part of the cell a line picture takes
DIM = 0.38                             # the opacity of what cannot be used now
BACK = 215                             # the alpha of the plate under a corner text


class QuickCell(QPushButton):
    def __init__(self, parent):
        super().__init__(parent)
        self.setObjectName("quick_cell")
        self.setContextMenuPolicy(Qt.CustomContextMenu)
        self.setFocusPolicy(Qt.TabFocus)       # a click leaves no focus ring: it would look like "on"
        self.state, self.cell, self.key, self.plus = None, {}, "", False
        self.dropped = None                    # package 87B: what is done with a thing dragged here
        self.setAcceptDrops(True)
        self.colors, self.scale = {}, 1.0

    def show_cell(self, tr, cell, state, key):
        self.cell, self.state, self.key = cell, state, key
        tip = qc.hover(tr, cell, state, key) if cell else tr("quick.empty")
        self.setToolTip(tip)
        self.setAccessibleName(state.name if state is not None else tr("quick.empty"))
        for name, on in (("active", state is not None and state.active), ("empty", not cell)):
            cp._set(self, name, "true" if on else "")
        self.update()

    def set_bare(self, bare, first):
        """Package 94B R10: an empty cell is only its digit, the frame comes under the mouse; the first empty one has "+"."""
        cp._set(self, "bare", "true" if bare else "")
        self.plus = bool(first)
        self.update()

    def set_look(self, colors, scale):
        self.colors, self.scale = colors, scale
        self.update()

    def dragEnterEvent(self, event):
        if self.dropped is not None and quick_drag.read(event.mimeData()) is not None:
            event.acceptProposedAction()

    def dropEvent(self, event):
        cell = quick_drag.read(event.mimeData())
        if cell is not None and self.dropped is not None:
            event.acceptProposedAction()
            QTimer.singleShot(0, self, lambda: self.dropped(cell))

    # ------------------------------------------------------------ what it shows (tests read it too)
    def corner_font(self):
        f = QFont(self.font())
        f.setPixelSize(max(CORNER, round(CORNER * self.scale)))
        return f

    def shown_name(self):
        """The short name, or "" when a picture stands in the cell."""
        st = self.state
        return "" if st is None or st.picture or st.icon or st.slot or st.mark else qc.short(st.name)

    def _color(self, token):
        return QColor(self.colors.get(token, "#808080"))

    def _middle(self, p, st, side):
        if st.picture:
            pm = QPixmap(st.picture)
            if not pm.isNull():
                box = QRectF(self.rect()).adjusted(PAD, PAD, -PAD, -PAD)
                pm = pm.scaled(box.size().toSize(), Qt.KeepAspectRatio, Qt.SmoothTransformation)
                p.drawPixmap(int(box.center().x() - pm.width() / 2), int(box.center().y() - pm.height() / 2), pm)
                return
        ink = self._color("text").name()
        size = int(side * ICON)
        at = (self.width() - size) // 2, (self.height() - size) // 2
        if st.icon:
            p.drawPixmap(*at, si.path_pixmap(st.icon, ink, size))
        elif st.mark:
            p.drawPixmap(*at, ui_icons.pixmap(st.mark, self.colors, size, ink))
        elif st.slot:
            p.drawPixmap(*at, si.pixmap(st.slot, ink, size))
        else:
            f = QFont(self.font())
            f.setPixelSize(max(CORNER, round(NAME * self.scale)))
            f.setBold(True)
            p.setFont(f)
            p.setPen(QColor(ink))
            p.drawText(self.name_rect(), Qt.AlignCenter, qc.short(st.name))

    def name_rect(self):
        """Where the short name stands: between the key above and the number below (package 87B: a name of four letters
        covered the key of its cell)."""
        line = QFontMetrics(self.corner_font()).height() - PAD
        st = self.state
        return self.rect().adjusted(0, line if self.key else 0, 0, -line if st is not None and st.count else 0)

    def _corner(self, p, text, align, token):
        if not text:
            return
        m = p.fontMetrics()
        w, h = m.horizontalAdvance(text) + PAD, m.height()
        x = PAD if align & Qt.AlignLeft else self.width() - w - PAD
        y = PAD - 1 if align & Qt.AlignTop else self.height() - h - PAD + 1
        plate = self._color("surface")
        plate.setAlpha(BACK)
        if skins.now() is None:
            p.fillRect(QRect(x, y, w, h), plate)
        p.setPen(self._color(token))
        p.drawText(QRect(x, y, w, h), Qt.AlignCenter, text)

    def paintEvent(self, event):
        super().paintEvent(event)
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        st, side = self.state, min(self.width(), self.height())
        if st is not None:
            if getattr(st, "rank", ""):                       # package 94B: the frame of a trained skill
                lk.rank(p, self.rect(), st.rank)
            p.setOpacity(DIM if st.dim else 1.0)
            self._middle(p, st, side)
            p.setOpacity(1.0)
            if st.stamp:                   # package 84: the brand of the thing, lower left
                box = QRectF(self.rect()).adjusted(PAD, PAD, -PAD, -PAD)
                stamp.draw(p, stamp.corner_box(box, left=True), st.stamp, self.colors)
        if self.plus and st is None:
            f = QFont(self.font())
            f.setPixelSize(max(CORNER, round(NAME * self.scale)) + PAD)
            p.setFont(f)
            p.setPen(self._color("text"))
            p.drawText(self.rect(), Qt.AlignCenter, "+")
        p.setFont(self.corner_font())
        self._corner(p, self.key, Qt.AlignLeft | Qt.AlignTop, "muted")
        if st is not None:
            self._corner(p, st.count, Qt.AlignRight | Qt.AlignBottom, "text")
        p.end()
