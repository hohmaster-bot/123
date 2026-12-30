"""The window "Special attack" of a record of the character (package 83 C4): from the menu of an attack, from the list
of maneuvers and from the creation window. A live line at the bottom shows how it will be copied."""
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (QDialog, QDialogButtonBox, QFormLayout, QHBoxLayout, QLabel, QLineEdit, QScrollArea,
                               QVBoxLayout, QWidget)

from wp.app import create as cr
from wp.app import own_card
from wp.app import press_data as pd
from wp.app import quick_cells as qc
from wp.app import special_form as sf
from wp.app import special_preview as sp_view
from wp.i18n import i18n
from wp.ui import components as cp
from wp.ui import live_card
from wp.ui.ns_button import Word
from wp.ui.dialog_size import SizedDialog
from wp.ui.ns_side import SideCard
from wp.ui.special_fields import SpecialFields
from wp.ui import ok_box
from wp.ui import popups


class SpecialDialog(SizedDialog, QDialog):
    def __init__(self, win, session, mid="", preset=None, done=None, save=None):
        """mid = the record to change ("" = a new one); preset = plain data of a new one; done() after OK; save(params) =
        another way to keep them (a choice of the creation window changed in place)."""
        super().__init__(win)
        tr = self.tr_ = win.tr
        self.win, self.session, self.mid, self.done_, self.save_ = win, session, mid, done, save
        m = next((x for x in session.character.maneuvers if x.mid == mid), None)
        data = sf.data_of(m) if m is not None else dict(preset or {})
        self.data = data
        self.setWindowTitle(tr("special.form.title"))
        whole = QHBoxLayout(self)
        outer = QVBoxLayout()
        whole.addLayout(outer, 1)
        self.side = SideCard()                 # package 99: how it will be, and what is wrong with it
        self.side.setFixedWidth(live_card.side_width())
        self.side.setVisible(live_card.room(self))
        whole.addWidget(self.side)
        area, page = QScrollArea(), QWidget()
        area.setWidgetResizable(True)
        area.setFrameShape(QScrollArea.NoFrame)
        area.setWidget(page)
        outer.addWidget(area, 1)
        lay = QVBoxLayout(page)
        self.form = QFormLayout()
        lay.addLayout(self.form)
        self.name = QLineEdit(str(data.get("name", "")))
        self.form.addRow(tr("create.row.name"), self.name)
        self.group = popups.Combo()
        self.group.addItem(tr("special.form.no_group"), "")
        for gid, name in sf.groups(session):
            self.group.addItem(name, gid)
        self.group.setCurrentIndex(max(0, self.group.findData(data.get("required_group", ""))))
        self.level = popups.Combo()
        self.level.addItem(tr("create.maneuver.at_once"), 0)
        for n in range(1, cr.GROUP_LEVELS + 1):
            self.level.addItem(tr("mastery.level.%d" % n), n)
        self.level.setCurrentIndex(max(0, self.level.findData(int(data.get("required_level", 0)))))
        self.form.addRow(tr("special.form.group"), self.group)
        self.form.addRow(tr("create.maneuver.level"), self.level)
        self.fields = None
        self.fields_box = QVBoxLayout()
        lay.addLayout(self.fields_box)
        lay.addStretch(1)
        self.preview = QLabel()
        self.preview.setObjectName("muted")
        self.preview.setWordWrap(True)
        self.preview.setTextInteractionFlags(Qt.TextSelectableByMouse)
        outer.addWidget(self.preview)
        self.message = QLabel()
        self.message.setObjectName("message")
        self.message.setWordWrap(True)
        outer.addWidget(self.message)
        box = ok_box.buttons(tr, "save")
        box.accepted.connect(self.accept)
        box.rejected.connect(self.reject)
        if save is None:                       # package 99: the next one filled in the same way
            again = Word(tr("create.save_again"))
            again.setToolTip(tr("create.save_again_tip"))
            again.setAutoDefault(False)
            again.clicked.connect(lambda _=False: self.save_again())
            box.addButton(again, QDialogButtonBox.ActionRole)
        outer.addWidget(box)
        area.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.area, self.page = area, page
        self.build()
        self.group.currentIndexChanged.connect(lambda _=0: self.build())
        self.name.textChanged.connect(lambda _="": self.live())
        self.level.currentIndexChanged.connect(lambda _=0: self.live())
        self.setup_size(win, "special_attack")

    def build(self):
        """The fields for the chosen group (its kinds, stances, resources); what was typed stays."""
        data = dict(self.data)
        if self.fields is not None:
            now = self.fields.read()
            data.update({k: v for k, v in now.items() if k not in ("special", "with")})
            data["special"], data["with"] = dict(data.get("special") or {}, **now["special"]), now["with"]
            while self.fields_box.count():
                w = self.fields_box.takeAt(0).widget()
                if w is not None:
                    w.hide()
                    w.deleteLater()
        holder = QWidget()
        lay = QVBoxLayout(holder)
        lay.setContentsMargins(0, 0, 0, 0)
        form = QFormLayout()
        lay.addLayout(form)
        gid = self.group.currentData()
        choices = sf.choices(self.session, self.tr_, gid, tuple(data.get("required_tags", ())))
        start = self.fields.start if self.fields is not None else None
        self.fields = SpecialFields(self.win, form, data, choices)
        if start is not None:
            self.fields.start = start
        lay.addWidget(self.fields.more)
        if self.mid and self.win is not None:              # package 87B: a file of the player instead of the list
            own = Word(self.tr_("special.form.icon_own"))
            own.setObjectName("small")
            own.clicked.connect(lambda _=False: self.own_picture())
            form.insertRow(form.getWidgetPosition(self.fields.icon)[0] + 1, "", own)
            self.own_button = own
        self.fields_box.addWidget(holder)
        for signal in self.fields.signals():
            signal.connect(lambda *_a: self.live())
        self.level.setEnabled(bool(gid))
        gap = self.page.layout().contentsMargins().left() + self.page.layout().contentsMargins().right()
        self.area.setMinimumWidth(max(self.page.sizeHint().width(), self.fields.more.body.sizeHint().width() + gap)
                                  + self.area.verticalScrollBar().sizeHint().width())
        self.live()

    def own_picture(self):
        from wp.ui.quick_panel import IMAGES, store_picture
        path = self.win.ask_path(self.tr_("special.form.icon_own"), kinds=IMAGES)
        if not path:
            return None
        cell = {"kind": qc.MANEUVER, "id": self.mid, "name": self.name.text().strip()}
        r = store_picture(self.win, cell, path)
        if r is not None and not r.ok:
            cp.say(self.message, i18n.text_for(r, self.win.lang()), cp.ERROR)
        self.win.character_changed()
        return r

    def params(self):
        values = self.fields.value()
        name = self.name.text().strip()
        if not self.mid or name != self.data.get("name", ""):
            values["name"] = name
        gid = self.group.currentData()
        return sf.record_params(self.data if self.mid else dict(self.data, mid=""), values, gid,
                                self.level.currentData() if gid else 0)

    def live(self):
        if self.fields is not None:
            params = self.params()
            self.preview.setText(sp_view.preview(self.session, self.tr_, self.mid, params))
            self.got = own_card.technique(self.session, self.tr_, self.mid, params, self.name.text().strip())
            self.side.show_card(self.win, lambda card: live_card.fill(card, self.tr_, self.got, numbers=False))

    def save_again(self):
        """Saved, and the next window is filled from it, the cursor in its name."""
        before = {m.mid for m in self.session.character.maneuvers}
        self.accept()
        if self.result() != QDialog.Accepted:
            return None
        mid = self.mid or next((m.mid for m in self.session.character.maneuvers if m.mid not in before), "")
        m = next((x for x in self.session.character.maneuvers if x.mid == mid), None)
        return open_special(self.win, "", dict(sf.data_of(m), mid=""), session=self.session, done=self.done_) if m is not None else None

    def accept(self):
        if not self.name.text().strip():
            cp.say(self.message, self.tr_("special.form.name_needed"), cp.ERROR)
            return
        params = self.params()
        if self.save_ is not None:
            r = self.save_(params) if params else None
        elif self.mid:
            r = self.session.dispatch("edit_maneuver", mid=self.mid, **params) if params else None
        else:
            r = self.session.dispatch("add_maneuver", **params)
        if r is not None and not r.ok:
            cp.say(self.message, i18n.text_for(r, self.win.lang()), cp.ERROR)
            return
        super().accept()
        if self.done_ is not None:
            self.done_()
        else:
            self.win.character_changed()


def open_special(win, mid="", preset=None, session=None, done=None, save=None):
    """The window of one record; kept on win.special_dialog (the tests drive it without a screen)."""
    dlg = SpecialDialog(win, session or win.session, mid, preset, done, save)
    win.special_dialog = dlg
    if not win.quiet:
        dlg.open()
    return dlg


def from_attack(win, rid):
    """"A new special attack with this weapon": the weapon and its group filled."""
    session = win.session
    preset = pd.special_preset(session.character, rid)
    return open_special(win, "", preset)
