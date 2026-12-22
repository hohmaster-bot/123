"""Package 78 part E: Help > About and authors: the name of the program, the build date, the authors, "made with the
help of Claude" and a tab for every license text of wp/legal/. Non-blocking (window.quiet: built, not shown)."""
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QDialog, QLabel, QPlainTextEdit, QPushButton, QTabWidget, QVBoxLayout

from wp.app import about
from wp.ui.dialog_size import SizedDialog


class AboutDialog(SizedDialog, QDialog):
    LEAST = (680, 520)

    def __init__(self, win):
        super().__init__(win)
        tr = win.tr
        facts = about.facts()
        self.setWindowTitle(tr("about.title"))
        lay = QVBoxLayout(self)
        self.head = []
        lines = [facts["name"], tr("about.build", date=facts["date"])] + list(facts["authors"])
        for text in lines + [tr("about.made_with")]:
            label = QLabel(text)
            label.setTextFormat(Qt.PlainText)
            label.setWordWrap(True)
            lay.addWidget(label)
            self.head.append(label)
        self.tabs = QTabWidget()
        self.texts = {}
        for key, text in facts["texts"]:
            box = QPlainTextEdit()
            box.setPlainText(text or tr("about.no_text"))
            box.setReadOnly(True)
            self.texts[key] = box
            self.tabs.addTab(box, tr("about.tab." + key))
        lay.addWidget(self.tabs, 1)
        self.close_button = QPushButton(tr("gear.card.close"))
        self.close_button.clicked.connect(self.reject)
        lay.addWidget(self.close_button, 0, Qt.AlignRight)
        self.setup_size(win, "about")


def open_about(win):
    dlg = AboutDialog(win)
    win.about_dialog = dlg
    if not win.quiet:
        dlg.open()
    return dlg
