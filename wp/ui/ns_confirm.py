"""A button that asks by itself (package 95.6 [OWNER]): the first press makes it red with the question in it, the second one does it, a
press anywhere else (or Esc) takes it back. No window."""
from PySide6.QtCore import QEvent, Qt
from PySide6.QtWidgets import QApplication

from wp.ui import components as cp
from wp.ui import ns_kit as nk


class Confirm(nk.Button):
    """on_turn(armed) = the place may give the question more room."""

    def __init__(self, do, on_turn=None):
        super().__init__("", "b")
        self.do, self.on_turn, self.words, self.question, self.armed = do, on_turn, "", "", False
        self.clicked.connect(lambda _=False: self.pressed_once())

    def put(self, words, question):
        self.words, self.question = words, question
        self.setText(question if self.armed else words)

    def turn(self, on):
        if on == self.armed:
            return
        self.armed = on
        cp.kind(self, cp.DANGER if on else "")
        nk.paint(self, "armed", True if on else None)
        self.setText(self.question if on else self.words)
        app = QApplication.instance()
        app.installEventFilter(self) if on else app.removeEventFilter(self)
        if self.on_turn is not None:
            self.on_turn(on)

    def pressed_once(self):
        if not self.armed:
            return self.turn(True)
        self.turn(False)
        return self.do()

    def eventFilter(self, w, event):
        if self.armed and (event.type() == QEvent.MouseButtonPress and w is not self and w.isWidgetType()
                           or event.type() == QEvent.KeyPress and event.key() == Qt.Key_Escape):
            self.turn(False)
        return False

    def hideEvent(self, event):
        super().hideEvent(event)
        self.turn(False)
