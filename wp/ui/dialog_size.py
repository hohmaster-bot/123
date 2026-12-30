"""Dialogs scale to their content (owner review 4, package 35 P1): a dialog takes the size of its content
(adjustSize / sizeHint, no fixed frames), or the size the owner dragged it to (the app setting dialog_sizes, one entry
per dialog id), never larger than the screen. The size is remembered when the dialog closes and its size differs
from the fitted one (window.set_setting: a settings command, D22). Pure numbers: dialog_logic.fit_size."""
import shiboken6
from PySide6.QtCore import QEvent, QSize, Qt, QTimer
from PySide6.QtGui import QGuiApplication
from PySide6.QtWidgets import QAbstractItemView, QListView, QScrollArea, QTableView

from wp.ui import auto_scale as asc
from wp.ui import dialog_logic as dl

SETTING = "dialog_sizes"


COLUMN_LEAST = 40                      # px: no column of a table is made narrower (UI)
MOST = 0.95                            # package 102, A1: the most of the screen a window takes


def room(dialog):
    """The free part of the screen a window stands on."""
    return (dialog.screen() or QGuiApplication.primaryScreen()).availableGeometry()


def wrap_list(view):
    """A list goes on in the next line, it never scrolls sideways."""
    if view.wordWrap() and view.horizontalScrollBarPolicy() == Qt.ScrollBarAlwaysOff:
        return
    view.setWordWrap(True)
    view.setTextElideMode(Qt.ElideNone)
    view.setResizeMode(QListView.Adjust)
    view.setVerticalScrollMode(QAbstractItemView.ScrollPerPixel)
    view.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)


def squeeze_table(view):
    """The columns of a table share the width there is: what is too much goes off the widest ones, their words wrap."""
    head, room_ = view.horizontalHeader(), view.viewport().width()
    sizes = {i: head.sectionSize(i) for i in range(head.count()) if not head.isSectionHidden(i)}
    over = sum(sizes.values()) - room_
    if over <= 0:
        return
    head.setMinimumSectionSize(COLUMN_LEAST)
    words = {i: max(COLUMN_LEAST, head.sectionSizeHint(i)) for i in sizes}
    over = _taken(sizes, over, words)                    # first down to the words of the heads, only then through them
    _taken(sizes, over, dict.fromkeys(sizes, COLUMN_LEAST))
    for i, w in sizes.items():
        head.resizeSection(i, w)
    if view.wordWrap():
        view.resizeRowsToContents()


def _taken(sizes, over, least):
    """Takes `over` px off the widest columns, none below its least; returns what is still too much."""
    while over > 0:
        free = [i for i in sizes if sizes[i] > least[i]]
        if not free:
            break
        widest = max(free, key=sizes.get)
        others = [sizes[i] for i in free if sizes[i] < sizes[widest]]
        step = min(over, max(1, sizes[widest] - max(others, default=0)), sizes[widest] - least[widest])
        sizes[widest], over = sizes[widest] - step, over - step
    return over


def missing(dialog):
    """px the widest scrolling part of a window lacks (its content cannot be narrower)."""
    least = 0
    for area in dialog.findChildren(QScrollArea):
        inner = area.widget()
        if inner is not None and area.isVisibleTo(dialog) and area.widgetResizable():
            least = max(least, inner.minimumSizeHint().width() - area.viewport().width())
    for view in dialog.findChildren(QTableView):
        if view.isVisibleTo(dialog) and view.horizontalScrollBar().maximum():
            least = max(least, view.horizontalHeader().length() - view.viewport().width())
    return least


def window_of(parent):
    """The main window of a parent widget (the window itself or a block with .win)."""
    if parent is None:
        return None
    if hasattr(parent, "session") and hasattr(parent, "set_setting"):
        return parent
    return getattr(parent, "win", None)


class SizedDialog:
    """Mix into a QDialog: call setup_size(parent, dialog_id) at the end of __init__."""
    LEAST = None                       # package 77: (width, height at the scale 1) of the first opening: a table asks for too little

    SHARE = None                       # package 101, B12: the part of the screen the first opening takes

    def setup_size(self, parent, dialog_id):
        self._size_win, self.dialog_id, self.fitted = window_of(parent), dialog_id, None
        self._drop_closed()
        self.fit()

    def saved_size(self):
        win = self._size_win
        if win is None:
            return None
        return dict(win.session.setting(SETTING) or {}).get(self.dialog_id)

    def fit(self):
        self.adjustSize()
        hint = self.sizeHint()
        avail = room(self)
        if self.SHARE is not None and self.saved_size() is None:
            hint = QSize(int(avail.width() * self.SHARE), int(avail.height() * self.SHARE))
        w, h = dl.fit_size(self._least((hint.width(), hint.height())), self.saved_size(), (int(avail.width() * MOST), int(avail.height() * MOST)))
        self.resize(w, h)
        self.fitted = (self.width(), self.height())
        return self.fitted

    def settle(self):
        """Package 102, A1: nothing scrolls sideways: lists wrap, tables share the width, and when the content cannot be narrower the
        window grows, as far as the screen goes."""
        self._settling = True
        try:
            for view in self.findChildren(QListView):
                if view.isVisibleTo(self) and view.window() is self and not isinstance(view.parentWidget(), QAbstractItemView):
                    wrap_list(view)
            lack = missing(self)
            if lack > 0:
                most = int(room(self).width() * MOST)
                if self.width() < most:
                    same = self.fitted == (self.width(), self.height())
                    self.resize(min(most, self.width() + lack), self.height())
                    if same:
                        self.fitted = (self.width(), self.height())
            for view in self.findChildren(QTableView):
                if view.isVisibleTo(self):
                    squeeze_table(view)
        finally:
            self._settling = False

    def showEvent(self, event):
        super().showEvent(event)
        self.settle()

    def event(self, event):
        done = super().event(event)
        if event.type() in (QEvent.LayoutRequest, QEvent.Resize) and self.isVisible() and not getattr(self, "_settling", True):
            self._settling = True          # once for all the requests of one moment
            QTimer.singleShot(0, self, self.settle)
        return done

    def _least(self, size):
        if self.LEAST is None or self._size_win is None:
            return size
        scale = asc.number(self._size_win.session)
        return tuple(max(a, round(b * scale)) for a, b in zip(size, self.LEAST))

    def remember(self):
        win = self._size_win
        now = (self.width(), self.height())
        if win is None or self.fitted is None or now == self.fitted:
            return False
        sizes = dict(win.session.setting(SETTING) or {})
        sizes[self.dialog_id] = list(now)
        self.fitted = now
        return bool(win.set_setting(SETTING, sizes).ok)

    def done(self, result):
        self.remember()
        super().done(result)
        if self._size_win is not None:
            self._size_win.closed_dialogs = getattr(self._size_win, "closed_dialogs", ()) + (self,)

    def _drop_closed(self):
        """Package 90: a closed window stayed in the memory until the end of the program (its parent is the main window). It goes
        when the next one of its kind opens: until then whoever opened it may still read its answer."""
        kept = []
        for d in getattr(self._size_win, "closed_dialogs", ()):
            if not shiboken6.isValid(d) or d is self:
                continue
            if d.dialog_id == self.dialog_id and not d.isVisible():
                d.deleteLater()
            elif d not in kept:
                kept.append(d)
        if self._size_win is not None:
            self._size_win.closed_dialogs = tuple(kept)
