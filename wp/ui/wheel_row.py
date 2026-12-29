"""The row over the wheel of the attacks (package 96.2, "above it, not in it"): the stance and the cells of the class row, so first one chooses
and then strikes. The same cells as in the block of the attacks (lite_fight.class_cells); a press changes the numbers of the open wheel
at once. While the mouse is on the row the release of the key strikes nothing."""
from PySide6.QtCore import QEvent, Qt, QTimer
from PySide6.QtWidgets import QApplication, QDialog, QVBoxLayout, QWidget

from wp.ui.skins.sheet import Sheet
from wp.ui import ns_kit as nk
from wp.ui import screen_pick as sp

AIR = 8                                # px at 100 % between the row and the wheel


def block_of(win):
    """The block of the attacks that answers for the cells: of Lite, of the new main screen, else a hidden one of its own."""
    mode = win.lite_mode
    if mode is not None and mode.on:
        if mode.lite.look != "panels":
            return mode.lite.engine.attacks()
    elif sp.is_new(win) and "combat" in win.blocks:
        return win.blocks["combat"].attacks_block
    combat = getattr(win, "hidden_combat", None)
    if combat is None:
        from wp.ui.ns_combat import NewCombat
        store = QWidget(win)
        store.hide()
        combat = win.hidden_combat = NewCombat("combat", {"id": "combat", "size": (1, 1)}, dict(win.shell, strips=()))
        combat.setParent(store)
        combat.attach(win)
    combat.retranslate(win.tr)
    combat.refresh(win.session)
    return combat.attacks_block


class WheelRow(Sheet):
    def __init__(self, menu):
        super().__init__(menu)
        self.menu, self.over, self.grid, self.count, self.gone = menu, False, None, 0, False
        self.setObjectName("block")
        self.setAttribute(Qt.WA_Hover)
        self.lay = QVBoxLayout(self)
        nk.margins(self.lay, menu.scale)
        self.block = block_of(menu.win)
        self.fill()
        menu.win.session.subscribe(self.heard)
        QApplication.instance().installEventFilter(self)

    def fill(self):
        from wp.ui.lite_fight import class_cells
        nk.clear(self.lay)
        self.grid, self.count = class_cells(self.block, self.menu.scale)
        if self.count:
            self.lay.addWidget(self.grid)
            for w in self.grid.things:
                w.setAttribute(Qt.WA_Hover)
            for w in [self.grid] + self.grid.findChildren(QWidget):
                w.setFocusPolicy(Qt.NoFocus)   # the keyboard stays with the game
        self.setVisible(bool(self.count))
        self.place()

    def heard(self, _topics):
        """A command from the row or from its card: the cells and the numbers of the wheel are those of now."""
        if not self.gone and not self.menu.done:
            QTimer.singleShot(0, self, self.again)

    def again(self):
        if self.gone or self.menu.done:
            return
        self.menu.load()
        self.menu.find_again()                 # other cells may stand there now
        self.fill()
        self.menu.update()

    def end(self):
        self.gone = True
        self.menu.win.session.unsubscribe(self.heard)
        QApplication.instance().removeEventFilter(self)

    def eventFilter(self, obj, event):
        """A window that a cell opens (the choice of the enemies) is not covered by the wheel: it goes."""
        if event.type() == QEvent.Show and isinstance(obj, QDialog) and obj.isWindow() and not self.gone:
            QTimer.singleShot(0, self.menu, self.menu.cancel)
        return False

    def place(self):
        """Over the wheel; without room there under it."""
        m = self.menu
        if not self.count or getattr(m, "centre", None) is None:
            return
        self.lay.activate()
        size, gap = self.lay.totalSizeHint(), round(AIR * m.scale)
        x = int(max(0, min(m.centre.x() - size.width() / 2, m.area.width() - size.width())))
        top = m.centre.y() - m.far() - gap - size.height()
        y = top if top >= 0 else min(m.centre.y() + m.far() + gap, m.area.height() - size.height())
        self.setGeometry(x, int(y), size.width(), size.height())
        self.raise_()

    def event(self, event):
        if event.type() == QEvent.Enter:
            self.over = True
            self.menu.leave_wheel()
        elif event.type() == QEvent.Leave:
            self.over = False
        return super().event(event)

    def mousePressEvent(self, event):
        event.accept()                         # beside a cell: nothing, the wheel stays

    def mouseReleaseEvent(self, event):
        event.accept()


def dress(menu):
    """The style of the window on the row: the wheel itself is painted and has none."""
    mode = menu.mode
    return mode.lite.styleSheet() if mode.on else menu.win.styleSheet()


__all__ = ["WheelRow", "block_of", "dress"]
