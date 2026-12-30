"""Package 80: the widgets of the chosen fields of a weapon (wp/app/form_picks.py): damage types as ticks with words, a
number from a list."""
from PySide6.QtWidgets import QCheckBox, QWidget

from wp.app import change_text
from wp.app import form_picks as fp
from wp.ui import popups
from wp.ui.flow_layout import FlowLayout, flow_policy


class TypeTicks(QWidget):
    """The stored text of the damage types; untouched ticks give back the text exactly as it was."""

    def __init__(self, tr, value):
        super().__init__()
        self.names = change_text.damage_types(tr)
        self.was = str(value or "")
        lay = FlowLayout(self)             # package 102, A1: as many columns as fit, all of one width
        flow_policy(self)
        self.boxes = {}
        for tid, name in self.names.items():
            box = self.boxes[tid] = QCheckBox(name)
            lay.addWidget(box)
        wide = max((box.sizeHint().width() for box in self.boxes.values()), default=0)
        for box in self.boxes.values():
            box.setMinimumWidth(wide)
        self.set_value(self.was)

    def ticked(self):
        return tuple(t for t, box in self.boxes.items() if box.isChecked())

    def set_value(self, text):
        ids, _ = fp.split(text, self.boxes)
        for tid, box in self.boxes.items():
            box.setChecked(tid in ids)

    def value(self):
        ids, others = fp.split(self.was, self.boxes)
        if set(ids) == set(self.ticked()):
            return self.was
        return fp.join(self.ticked(), others)


def number_box(rows, value, empty):
    """A list of the numbers; a value outside the list stays as it is."""
    box = popups.Combo()
    if empty and value in (None, ""):
        box.addItem("-", "")
    for v, shown in rows:
        box.addItem(shown, str(v))
    now = "" if value is None else str(value)
    i = box.findData(now)
    if i < 0 and now:
        box.addItem(now, now)
        i = box.count() - 1
    box.setCurrentIndex(max(i, 0))
    return box
