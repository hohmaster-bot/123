"""ONE place that says how large a small window is and where it stands (package 101, A5): the cards of a number, the menus, the lists of the
choosers. As wide as its longest line, at least LINES lines high (or as many as there are; more scrolls), wholly on the screen of the
main window, beside the BUTTON that opened it, never at the mouse."""
from PySide6.QtCore import QPoint, QRect, QSize
from PySide6.QtGui import QCursor, QGuiApplication
from PySide6.QtWidgets import QAbstractButton, QApplication, QComboBox

import shiboken6

from wp.ui import hover_card as hc

LINES = 10                             # so many lines are always seen when there are as many
SIDES = ("below", "right", "left", "above")
AIR = 8                                # px round the words of a line in the list of a chooser


def screen_of(win):
    """The usable part of the screen the main window stands on."""
    return ((win.screen() if win is not None else None) or QGuiApplication.primaryScreen()).availableGeometry()


def inside(point, size, room):
    """The nearest point where a window of this size is wholly in the room (a larger one begins at its corner)."""
    return QPoint(max(room.left(), min(point.x(), room.right() + 1 - size.width())), max(room.top(), min(point.y(), room.bottom() + 1 - size.height())))


def spot(size, beside, room):
    """Where a window of this size stands: beside the rectangle, on the first side where it fits; else pushed into the room."""
    return inside(hc.place(size, beside, room, SIDES), size, room)


def rect_of(at):
    """The place on the screen of the widget, or of a point."""
    return QRect(at, QSize(1, 1)) if isinstance(at, QPoint) else QRect(at.mapToGlobal(QPoint(0, 0)), at.size())


def pressed(win):
    """The button under the press: for what is opened from many places. Opened by a key = the middle of the window."""
    w = QApplication.widgetAt(QCursor.pos())
    while w is not None and not isinstance(w, QAbstractButton):
        w = w.parentWidget()
    if w is not None and (win is None or w.window() is win.window()):
        return w
    return win.mapToGlobal(win.rect().center()) if win is not None else QCursor.pos()


def menu(m, at, win=None):
    """Show a menu beside the widget (or the point) `at`."""
    m.ensurePolished()
    beside = rect_of(at)
    m.popup(spot(m.sizeHint(), beside, screen_of(win if win is not None else at if not isinstance(at, QPoint) else m.parentWidget())))
    return m


class Combo(QComboBox):
    """A chooser whose list is as wide as its longest line."""

    def list_width(self):
        self.view().ensurePolished()
        m, picture = self.view().fontMetrics(), self.iconSize().width() + AIR if any(not self.itemIcon(i).isNull() for i in range(self.count())) else 0
        wide = max([self.view().sizeHintForColumn(self.modelColumn())] + [m.horizontalAdvance(self.itemText(i)) + picture for i in range(self.count())])
        bar = self.view().verticalScrollBar().sizeHint().width() if self.count() > self.maxVisibleItems() else 0
        return wide + bar + 2 * AIR

    def showPopup(self):
        room = screen_of(self.window())
        self.setMaxVisibleItems(max(LINES, self.maxVisibleItems()))
        self.view().setMinimumWidth(min(max(self.list_width(), self.width()), room.width()))
        super().showPopup()
        shown = self.view().window()
        if shiboken6.isValid(shown) and shown is not self.window():
            shown.move(inside(shown.pos(), shown.size(), room))
