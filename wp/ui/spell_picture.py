"""Package 84 (owner 2026-12-24): the player's own picture of a spell is set AT THE SPELL - its form and the right button
of its row - and is seen in the spell list, the wheels, the quick panel and Lite (wp/app/quick_cells.py
spell_picture). A picture chosen in a cell before still shows; a new choice goes to the spell."""
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import QHBoxLayout, QLabel, QPushButton

from wp.app import quick_cells as qc
from wp.ui import components as cp
from wp.ui import icons as ui_icons

IMAGES = "PNG, JPG, SVG (*.png *.jpg *.jpeg *.webp *.svg)"
BIG = 48                               # px: the picture beside the buttons of the form


def store(win, spid, name, path):
    r = win.session_settings("image_add", source=path, name=name or spid, kind="icon",
                             user_folder=win.session.user_dir)
    if r is not None and r.ok:
        r = win.session_settings("image_set_for", target_kind=qc.SPELL, target_id=spid, image_id=r.info["id"])
    _again(win)
    return r


def choose(win, spid, name):
    path = win.ask_path(win.tr("spell_picture.choose"), kinds=IMAGES)
    return store(win, spid, name, path) if path else None


def drop(win, spid):
    """Both records go: the one of the spell and one chosen in a cell before."""
    win.session_settings("image_set_for", target_kind=qc.SPELL, target_id=spid, image_id="")
    r = win.session_settings("image_set_for", target_kind=qc.CELL, target_id="%s:%s" % (qc.SPELL, spid), image_id="")
    _again(win)
    return r


def _again(win):
    win.refresh_all()
    win.adapt_soon()


def icon(session, spid, side):
    """The QIcon of the spell's own picture, or None."""
    path = qc.spell_picture(session, spid)
    pm = ui_icons.own_file(path, side) if path else None
    return None if pm is None else QIcon(pm)


def form_bar(dlg):
    """The row of the spell form: the picture, choose, take away."""
    win, spid = dlg.win, dlg.oid
    bar = QHBoxLayout()
    shown = QLabel()
    pick = cp.by_key(QPushButton(win.tr("spell_picture.choose")), "picture")
    off = cp.by_key(QPushButton(win.tr("spell_picture.drop")), "no_picture")

    def show():
        found = icon(dlg.session, spid, BIG)
        shown.setVisible(found is not None)
        off.setVisible(found is not None)
        if found is not None:
            shown.setPixmap(found.pixmap(BIG, BIG))

    def name():
        return next((s.name for s in dlg.session.character.spells if s.spid == spid), spid)

    pick.clicked.connect(lambda _=False: (choose(win, spid, name()), show()))
    off.clicked.connect(lambda _=False: (drop(win, spid), show()))
    for w in (shown, pick, off):
        bar.addWidget(w)
    bar.addStretch(1)
    dlg.head.addLayout(bar)
    dlg.picture_buttons, dlg.picture_shown = (pick, off), shown
    show()
