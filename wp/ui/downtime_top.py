"""What the hero has for the downtime (package 87B B-1.2 [OWNER]): attention and comfort large above the rows, comfort with its
maximum and the bar of the resources; then the time points and the training. No rule: the numbers of the views."""
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QFrame, QHBoxLayout, QLabel, QVBoxLayout, QWidget

from wp.ui.flow_layout import FlowLayout, flow_policy
from wp.ui.tube import Tube

COMFORT, ATTENTION = "comfort", "attention"
BAR_W, BAR_H, GAP, LEAST = 260, 14, 8, 130        # px at 100 %


class Tile(QFrame):
    """A name, a large number, for the comfort its bar."""

    def __init__(self, resource=""):
        super().__init__()
        self.setObjectName("stat")
        col, row = QVBoxLayout(self), QHBoxLayout()
        self.name, self.number = QLabel(), QLabel()
        self.name.setObjectName("muted")
        self.number.setObjectName("big")
        row.addWidget(self.name)
        row.addStretch(1)
        row.addWidget(self.number)
        col.addLayout(row)
        self.tube = Tube(resource, resource) if resource else None
        if self.tube is not None:
            col.addWidget(self.tube)

    def show_text(self, name, number):
        self.name.setText(name)
        self.number.setText(str(number))


class DowntimeTop(QWidget):
    def __init__(self):
        super().__init__()
        line = FlowLayout(self, spacing=GAP)
        flow_policy(self)
        self.tiles = {ATTENTION: Tile(), COMFORT: Tile(COMFORT), "ov": Tile(), "training": Tile()}
        for t in self.tiles.values():
            line.addWidget(t)

    def show_data(self, tr, ch, comfort_max, scale, look):
        """look = (the style of the tubes, the theme colours) of the window."""
        for t in self.tiles.values():
            t.setMinimumWidth(round(LEAST * scale))
        ov = tr("downtime.top.ov_craft", n=ch.ov, craft=ch.ov_craft) if ch.ov_craft else ch.ov
        for key, number in ((ATTENTION, ch.attention), (COMFORT, "%d / %d" % (ch.comfort_current, comfort_max)), ("ov", ov),
                            ("training", ch.training)):
            self.tiles[key].show_text(tr("downtime.top." + key), number)
        tube = self.tiles[COMFORT].tube
        tube.set_look(look[0], "big", look[1], round(BAR_W * scale), round(BAR_H * scale))
        tube.setMinimumWidth(round(BAR_W * scale))
        tube.setCursor(Qt.ArrowCursor)            # nothing opens here
        tube.set_values(ch.comfort_current, comfort_max)
