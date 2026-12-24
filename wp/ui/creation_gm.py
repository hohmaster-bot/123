"""The switch "Free, decided by the GM" on top of a step of the creation window, the mark of a gift and the list "level
from the GM" of a weapon group (package 87A2 B). What it does: wp/app/creation_gm.py."""
from PySide6.QtCore import QTimer
from PySide6.QtWidgets import QCheckBox, QComboBox

from wp.app import creation_gm as gifts
from wp.ui import creation_widgets as cw


def switch(page, lay):
    """The line on top; while it is on the line is framed and says what it means."""
    tr, session = page.tr, page.session
    box = QCheckBox(tr("creation.gm.switch"))
    box.setChecked(session.gm)
    box.setProperty(cw.FOCUS, "gm_switch")
    box.setToolTip(tr("creation.gm.tip"))
    box.toggled.connect(lambda on: QTimer.singleShot(0, page, lambda: turn(page.win, on)))
    if not session.gm:
        lay.addWidget(box)
        return box
    frame, inner = cw.frame()
    inner.addWidget(box)
    inner.addWidget(cw.label(tr("creation.gm.on"), "warning"))
    lay.addWidget(frame)
    return box


def turn(win, on):
    win.session.gm = bool(on)
    win.pages[win.step].refresh()


def mark(tr):
    return cw.label(tr("creation.gm.mark"), "success", False)


def level_list(page, wid, focus):
    """"Level from the GM": the names of the levels; what is bought stands on top of it."""
    combo = QComboBox()
    for n, name in gifts.levels(page.tr):
        combo.addItem(name, n)
    combo.setCurrentIndex(combo.findData(gifts.level(page.session, wid)))
    combo.setProperty(cw.FOCUS, focus)
    combo.setToolTip(page.tr("creation.gm.level"))
    combo.activated.connect(lambda _=0: QTimer.singleShot(
        0, page, lambda: gifts.set_level(page.session, wid, combo.currentData())))
    return cw.flow(cw.label(page.tr("creation.gm.level"), "muted", False), combo)
