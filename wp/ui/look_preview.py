"""The live preview of Settings, the section "Look" (package 67, UI/DESIGN_SYSTEM.md 11): a small block with a title, a
text, a note, a number, the three kinds of buttons and a flask, drawn with the tokens of the window. While the text-size
slider is dragged it shows the new size at once (trial), the window follows when the handle is let go."""
from PySide6.QtWidgets import QHBoxLayout, QLabel, QPushButton, QVBoxLayout

from wp.ui.skins.sheet import Sheet
from wp.ui import auto_scale as asc
from wp.ui import components as cp
from wp.ui import look
from wp.ui.tube import Tube

SAMPLE, SAMPLE_MAX, SAMPLE_STEP = 14, 20, 5      # the sample flask: not a number of any character
TUBE = (220, 20)
TOKEN = "hp"
TEXTS = ("title", "text", "note")


class LookPreview(Sheet):
    def __init__(self, win):
        super().__init__()
        self.win, self.size = win, None
        self.setObjectName("block")
        self.box = QVBoxLayout(self)
        self.labels = {k: QLabel() for k in TEXTS}
        self.labels["title"].setObjectName("block_title")
        self.labels["note"].setObjectName("muted")
        self.number = QLabel("%d / %d" % (SAMPLE, SAMPLE_MAX))
        self.number.setObjectName("value_main")
        for k in TEXTS:
            self.labels[k].setWordWrap(True)
            self.box.addWidget(self.labels[k])
        self.box.addWidget(self.number)
        self.tube = Tube(TOKEN, TOKEN)
        self.box.addWidget(self.tube)
        row = QHBoxLayout()
        self.buttons = {"primary": cp.kind(QPushButton(), cp.PRIMARY), "secondary": QPushButton(),
                        "danger": cp.kind(QPushButton(), cp.DANGER)}
        for b in self.buttons.values():
            row.addWidget(b)
        row.addStretch(1)
        self.box.addLayout(row)

    def retranslate(self, tr):
        for k, lab in self.labels.items():
            lab.setText(tr("settings_tab.preview." + k))
        for k, b in self.buttons.items():
            b.setText(tr("settings_tab.preview." + k))

    def refresh(self, session, size=None):
        """The tokens of the window now; `size` = a text size that is only tried (not saved)."""
        self.size = size
        self.setStyleSheet("" if size is None else look.style(self.win, size=size))
        toks = look.tokens(self.win, size=size)
        gap = int(toks["space_2"])
        self.box.setContentsMargins(gap, gap, gap, gap)
        self.box.setSpacing(gap)
        scale = asc.number(session)
        self.tube.set_look(session.setting("resource_style"), "big", toks, *(v * scale for v in TUBE))
        self.tube.set_values(SAMPLE, SAMPLE_MAX, 0, SAMPLE_STEP)
