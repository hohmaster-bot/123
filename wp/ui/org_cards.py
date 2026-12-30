"""The cards of the organisations on the tab 'Narrative' (package 84 A3): stamp, name, works or why not, the link of the
shop, the base bonus ('always'), the lines with their ticks, what the character has of a condition, the buttons of the
ticked lines. Every change is a command of the page."""
from PySide6.QtCore import QUrl
from PySide6.QtGui import QDesktopServices, QIcon
from PySide6.QtWidgets import (QCheckBox, QFrame, QHBoxLayout, QLabel, QMenu, QPushButton, QScrollArea, QVBoxLayout,
                               QWidget)

from wp.app import org_data
from wp.app.org_data import COLORS, FORMS
from wp.app import ui_data
from wp.model import organisations as og
from wp.ui.skins.sheet import Sheet
from wp.ui import components as cp
from wp.ui import icons as ui_icons
from wp.ui import stamp


def _label(text, name="", wrap=True):
    out = QLabel(text)
    out.setWordWrap(wrap)
    if name:
        out.setObjectName(name)
    return out


def _open(link):
    return QDesktopServices.openUrl(QUrl(link))


class OrgCards(QScrollArea):
    def __init__(self, page):
        super().__init__()
        self.page = page
        self.setWidgetResizable(True)
        self.setFrameShape(QFrame.NoFrame)
        self.ticks, self.buttons, self.heads = {}, {}, {}     # (oid, lid) -> widget; oid -> {key: button}
        self.add_button = None

    def show_data(self, tr, s):
        holder = QWidget()
        lay = QVBoxLayout(holder)
        self.ticks, self.buttons, self.heads = {}, {}, {}
        toks, side = ui_icons.tokens(self.page.block.win, s)
        for org in s.character.organisations:
            lay.addWidget(self.card(tr, s, org, toks, side))
        if not s.character.organisations:
            lay.addWidget(_label(tr("org.empty"), "muted"))
        row = QHBoxLayout()
        self.add_button = cp.by_key(QPushButton(tr("org.add")), "add")
        have = {o.source for o in s.character.organisations}
        menu = QMenu(self.add_button)
        for eid, name in org_data.catalog(s):
            if "catalog:" + eid not in have:
                menu.addAction(name, lambda eid=eid: self.page.run(
                    "take_org", entry=ui_data.catalog_entry(s, org_data.KIND, eid)))
        self.add_button.setMenu(menu)
        cp.grey(self.add_button, not menu.isEmpty(), "nothing_to_choose")
        row.addWidget(self.add_button)
        row.addStretch(1)
        lay.addLayout(row)
        lay.addStretch(1)
        self.setWidget(holder)

    def card(self, tr, s, org, toks, side):
        box = Sheet()
        box.setObjectName("block")
        lay = QVBoxLayout(box)
        head = QHBoxLayout()
        mark = QPushButton()
        mark.setIcon(QIcon(stamp.pixmap((org.form, org.color), toks, side)))
        mark.setToolTip("%s: %s, %s" % (tr("org.stamp"), tr("choice.stamp_form." + org.form),
                                        tr("choice.stamp_color." + org.color)))
        mark.setAccessibleName(mark.toolTip())
        mark.setMenu(self.stamp_menu(tr, org, toks, side, mark))
        head.addWidget(mark)
        head.addWidget(_label(org.name, "block_title"), 1)
        state = _label(org_data.state_text(s, tr, org), "" if org_data.works(s, org) else "muted")
        head.addWidget(state)
        buttons = self.buttons[org.oid] = {}
        if org.link:
            buttons["shop"] = QPushButton(tr("org.shop"))
            buttons["shop"].setToolTip(org.link)
            buttons["shop"].clicked.connect(lambda _=False, link=org.link: _open(link))
            head.addWidget(buttons["shop"])
        eid = org.source[len(org_data.CATALOG):] if str(org.source).startswith(org_data.CATALOG) else ""
        if eid:                            # package 102, B9: who changes the brand changes its mechanic
            buttons["change"] = QPushButton(tr("org.change"))
            buttons["change"].setToolTip(tr("org.change_tip"))
            buttons["change"].clicked.connect(lambda _=False, e=eid: self.change(e))
            head.addWidget(buttons["change"])
        buttons["remove"] = cp.by_key(QPushButton(tr("org.remove")), "delete")
        buttons["remove"].clicked.connect(lambda _=False, oid=org.oid: self.page.run("remove_org", oid=oid))
        head.addWidget(buttons["remove"])
        lay.addLayout(head)
        self.heads[org.oid] = state
        lay.addWidget(_label(tr("org.brand_worn", name=org.name, n=sum(1 for _i, o in og.marked(s.character) if o.oid == org.oid)), "muted"))
        if org.text:
            lay.addWidget(_label("%s: %s" % (tr("org.always"), org.text)))
        works = org_data.works(s, org)
        for line in org.lines:
            row = QHBoxLayout()
            tick = self.ticks[(org.oid, line.lid)] = QCheckBox(line.condition)
            tick.setChecked(line.lid in org.ticked)
            tick.toggled.connect(lambda on, oid=org.oid, lid=line.lid: self.page.run("tick_org_line", oid=oid, lid=lid,
                                                                                    on=on))
            row.addWidget(tick)
            row.addWidget(_label(line.text), 1)
            have = org_data.have_now(s, tr, line.condition)
            if have:
                row.addWidget(_label(have, "muted", False))
            if line.button:
                press = buttons[line.lid] = QPushButton(tr("org.press." + line.button, n=line.amount))
                press.setEnabled(works and line.lid in org.ticked)
                press.clicked.connect(lambda _=False, oid=org.oid, lid=line.lid: self.page.run("org_press", oid=oid,
                                                                                              lid=lid))
                row.addWidget(press)
            lay.addLayout(row)
        return box

    def change(self, eid):
        from wp.ui.create_dialog import edit_own
        from wp.app import own_things
        win, s = self.page.block.win, self.page.block.win.session
        if not getattr(s, "editor_mode", False) and not own_things.is_own(s, org_data.KIND, eid):
            win.message(win.tr("org.change_locked"))
            return None
        return edit_own(win, org_data.KIND, eid)

    def stamp_menu(self, tr, org, toks, side, parent):
        menu = QMenu(parent)
        for form in FORMS:
            menu.addAction(QIcon(stamp.pixmap((form, org.color), toks, side)), tr("choice.stamp_form." + form),
                           lambda form=form: self.page.run("edit_org", oid=org.oid, fields={"form": form}))
        menu.addSeparator()
        for color in COLORS:
            menu.addAction(QIcon(stamp.pixmap((org.form, color), toks, side)), tr("choice.stamp_color." + color),
                           lambda color=color: self.page.run("edit_org", oid=org.oid, fields={"color": color}))
        return menu
