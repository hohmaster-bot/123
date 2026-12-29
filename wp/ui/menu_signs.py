"""The signs between the words of the menu (package 100): a skin puts a point or a slanted line there; a calm style nothing. A sheet of glass over
the menu bar: it hears no mouse and takes no room."""
from PySide6.QtCore import QEvent, Qt
from PySide6.QtGui import QPainter
from PySide6.QtWidgets import QWidget

from wp.ui import skins


class MenuSigns(QWidget):
    def __init__(self, bar):
        super().__init__(bar)
        self.bar = bar
        self.setAttribute(Qt.WA_TransparentForMouseEvents)
        self.setFocusPolicy(Qt.NoFocus)
        bar.installEventFilter(self)
        self.follow()

    def follow(self):
        self.setGeometry(self.bar.rect())
        self.raise_()

    def eventFilter(self, _bar, event):
        if event.type() in (QEvent.Resize, QEvent.Show, QEvent.ActionAdded, QEvent.LayoutRequest, QEvent.StyleChange):
            self.follow()
            self.update()
        return False

    def places(self):
        """The points between two words that stand side by side."""
        rects = [r for r in (self.bar.actionGeometry(a) for a in self.bar.actions() if a.isVisible()) if not r.isEmpty()]
        return [((a.right() + b.left()) // 2 + 1, a.center().y() + 1) for a, b in zip(rects, rects[1:]) if b.left() - a.right() < a.height() and b.top() == a.top()]

    def paintEvent(self, _event):
        if skins.now() is None:
            return
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        for x, y in self.places():
            skins.now().between(p, x, y)
        p.end()
