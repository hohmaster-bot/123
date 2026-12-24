"""Package 84 part B: the one window after the end of a mission - what happened to the things. It blocks nothing and its
text can be copied."""
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QApplication, QDialog, QHBoxLayout, QLabel, QPushButton, QScrollArea, QVBoxLayout

from wp.app import mission_text
from wp.ui.dialog_size import SizedDialog

LEAST = (440, 220)        # the text reads without a narrow column (UI)


class MissionWindow(SizedDialog, QDialog):
    def __init__(self, win, result, parent=None):
        super().__init__(parent or win)
        tr = win.tr
        self.setWindowTitle(tr("mission.title"))
        self.setModal(False)
        self.lines = mission_text.lines(tr, result)      # the rolls stay in the journal line
        outer = QVBoxLayout(self)
        self.text = QLabel("\n\n".join(self.lines))
        self.text.setWordWrap(True)
        self.text.setTextInteractionFlags(Qt.TextSelectableByMouse | Qt.TextSelectableByKeyboard)
        self.text.setAlignment(Qt.AlignTop | Qt.AlignLeft)
        area = QScrollArea()
        area.setWidgetResizable(True)
        area.setWidget(self.text)
        area.setMinimumSize(*LEAST)
        outer.addWidget(area, 1)
        low = QHBoxLayout()
        low.addStretch(1)
        self.copy_button = QPushButton(tr("mission.copy"))
        self.copy_button.clicked.connect(lambda _=False: self.copy())
        self.close_button = QPushButton(tr("mission.close"))
        self.close_button.clicked.connect(self.close)
        low.addWidget(self.copy_button)
        low.addWidget(self.close_button)
        outer.addLayout(low)
        self.setup_size(win, "mission")

    def copy(self):
        QApplication.clipboard().setText("\n".join(self.lines))


def show_result(win, result, parent=None):
    win.mission_window = out = MissionWindow(win, result, parent)
    if not win.quiet:
        out.show()
    return out
