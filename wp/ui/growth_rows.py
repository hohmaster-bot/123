"""The growth of an own class (package 102, A3 [OWNER]): two kinds of rows with words to choose from, no numbers: the BAB low 1/2, medium 3/4, high 1;
each save good (+2 at level 1) or poor (+0). In the creation and on the tab "Class"."""
from PySide6.QtWidgets import QComboBox, QDialog, QGridLayout, QLineEdit, QVBoxLayout, QWidget

from wp.model.class_types import GOOD, MEDIUM, POOR, SAVES
from wp.ui import creation_widgets as cw
from wp.ui import ok_box
from wp.ui import popups
from wp.ui.dialog_size import SizedDialog

BABS = (POOR, MEDIUM, GOOD)
KINDS = (GOOD, POOR)


def start():
    """The saves of a new own class: nothing chosen is poor."""
    return {k: POOR for k in SAVES}


class GrowthRows(QWidget):
    """on_change(bab growth, {save: growth}) after every choice; values() = the same."""

    def __init__(self, tr, bab=None, saves=None, on_change=None):
        super().__init__()
        self.boxes, grid = {}, QGridLayout(self)
        grid.setContentsMargins(0, 0, 0, 0)
        grid.setColumnStretch(2, 1)
        now = dict(start(), **dict(saves or {}))
        for row, key in enumerate(("bab",) + SAVES):
            box = self.boxes[key] = popups.Combo()
            for v in BABS if key == "bab" else KINDS:
                box.addItem(tr("growth.%s.%s" % ("bab" if key == "bab" else "save", v)), v)
            box.setCurrentIndex(max(0, box.findData((bab or MEDIUM) if key == "bab" else now[key])))
            box.setSizeAdjustPolicy(QComboBox.AdjustToContents)
            box.setProperty(cw.FOCUS, "grow_" + key)
            if on_change is not None:
                box.activated.connect(lambda _=0: on_change(*self.values()))
            grid.addWidget(cw.label(tr("creation.num." + key), "", False), row, 0)
            grid.addWidget(box, row, 1)

    def values(self):
        return self.boxes["bab"].currentData(), {k: self.boxes[k].currentData() for k in SAVES}


class OwnClassDialog(SizedDialog, QDialog):
    """A class made by hand on the tab "Class": its name and its growth."""

    def __init__(self, win, tr):
        super().__init__(win)
        self.setWindowTitle(tr("class_tab.own_class_title"))
        lay = QVBoxLayout(self)
        self.name = QLineEdit()
        self.name.setPlaceholderText(tr("class_tab.own_class_name"))
        self.rows = GrowthRows(tr)
        lay.addWidget(self.name)
        lay.addWidget(self.rows)
        box = ok_box.buttons(tr, "save")
        box.accepted.connect(self.accept)
        box.rejected.connect(self.reject)
        lay.addWidget(box)
        self.setup_size(win, "own_class")

    def setTextValue(self, text):
        self.name.setText(text)

    def params(self):
        bab, saves = self.rows.values()
        return {"name": self.name.text().strip(), "bab_growth": bab, "saves": saves}
