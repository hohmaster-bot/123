"""The preview (package 82 C): the real main window with the built character, over the whole creation window; above
it a bar with the big button back. Esc does the same."""
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QVBoxLayout, QWidget

from wp.app import creation_preview as cp_app
from wp.ui import components as cp
from wp.ui import creation_widgets as cw
from wp.ui.window import MainWindow


class Preview(QWidget):
    def __init__(self, window):
        super().__init__()
        self.creation = window
        real = window.main.session
        self.session = cp_app.open_session(real, window.session.character, window.look)
        lay = QVBoxLayout(self)
        self.back = cw.button(window.tr("creation.back"), window.close_preview, kind=cp.PRIMARY, small=False)
        lay.addWidget(self.back)
        name = window.draft["name"].strip() or window.tr("creation.no_name")
        lay.addWidget(cw.label(window.tr("creation.trial", name=name), "muted"))
        self.main = MainWindow(self.session, window.main.quiet, window.main._system_dark, preview=True)
        self.main.setWindowFlags(Qt.Widget)
        lay.addWidget(self.main, 1)
        self.main.show()
        self.back.setFocus()

    def shut(self):
        """Nothing stays: no window, no subscriber, no file."""
        self.main.gone = True
        self.session._subscribers.clear()
        self.session.ask_focus = self.session.ask_typed = self.session.ask_on_self = self.session.ask_negative_state = None
        self.hide()
        self.main.hide()
        self.deleteLater()
        cp_app.remove(self.creation.main.session)
