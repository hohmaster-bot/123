"""The button "Change weapon" (package 87B B-1.12): a small list by the mouse: the remembered sets on top, then every weapon
and shield of the character with its picture; one click = in the hands, free of actions, one undo; what is in the way goes
into the bag. A thing that is held is ticked: a click puts it away."""
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QMenu

from wp.app import hand_rows as hr
from wp.ui import icons as ui_icons
from wp.ui import popups
from wp.ui import run_action as act


def ask_keep(win, run):
    """Remember what both hands hold; the name may stay as offered."""
    name = win.ask_text(win.tr("arms.keep"), win.tr("arms.keep_ask"), hr.offer(win.session))
    return None if name is None else run("keep_hands", name=name)


def fill(menu, win, run):
    """{key: action}: "set:<id>", "item:<id>", "keep", "drop:<id>"."""
    tr, s = win.tr, win.session
    acts = {}
    gear, colors = s.view("items")["gear"], win.theme()["colors"]
    toks, side = ui_icons.tokens(win, s)

    def add(where, key, text, do, tip=""):
        a = acts[key] = where.addAction(text)
        a.setToolTip(tip)
        a.triggered.connect(lambda _=False: do())
        return a
    for hid, name, words, gone in hr.sets(s):
        add(menu, "set:" + hid, name + (" (%s)" % tr("arms.set_gone") if gone else ""),
            lambda h=hid: run("take_hands", hid=h), words)
    if hr.sets(s):
        menu.addSeparator()
    for it, held in hr.arms(s):
        a = add(menu, "item:" + it.iid, tr("arms.off", name=it.name) if held else it.name + ui_icons.weight_words(tr, it),
                lambda i=it.iid, h=held: run("unequip_hands", iid=i) if h else act.take_arm(win, run, i))
        a.setIcon(ui_icons.item_icon(s, it, gear, toks, side, colors["text"]))
    if not hr.arms(s):
        menu.addAction(tr("arms.none")).setEnabled(False)
    menu.addSeparator()
    add(menu, "keep", tr("arms.keep"), lambda: ask_keep(win, run), tr("arms.keep_tip")).setEnabled(bool(hr.offer(s)))
    if hr.sets(s):
        sub = menu.addMenu(tr("arms.drop"))
        for hid, name, _words, _gone in hr.sets(s):
            add(sub, "drop:" + hid, name, lambda h=hid: run("drop_hands", hid=h))
    return acts


def open_menu(win, run, at=None):
    """Beside the widget or the point `at`, else beside the pressed button; -> {key: action} (the tests press them)."""
    if win is None or win.session.character is None:
        return {}
    menu = QMenu(win)
    menu.setAttribute(Qt.WA_DeleteOnClose)
    menu.setToolTipsVisible(True)
    acts = fill(menu, win, run)
    win.arms_menu = menu
    if not win.quiet:
        popups.menu(menu, at if at is not None else popups.pressed(win), win)
    return acts
