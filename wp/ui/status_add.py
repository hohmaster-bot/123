"""The dialog "+ Status" of the statuses block (package 72 C, owner 2026-12-17): pick a ready status (the basic
conditions, the status catalog, the spells and powers, the player's own catalog) or make one here: a name, a picture,
effects, a text, what starts when it ends (Aftermath, package 56). Both ways end in the one field "when it ends"
(wp/ui/end_field.py) and in one command, apply_status: one undo step.

Package 75 (owner): a status that comes from a spell has two buttons: "Cast" (the book) pays the cost of the spell and
starts the effect, one record (run_action.cast); "Effect only" starts it free.

to_self(win, entry): "Apply to myself" of a catalog spell (the Spells tab, the catalog window): asks the end, puts the
statuses of the spell on the character. set_picture(win, sid, name): the picture of a status (the image registry).
"""
from PySide6.QtCore import Qt
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import (QSpinBox, QCheckBox, QComboBox, QDialog, QFormLayout, QHBoxLayout, QLabel, QLineEdit, QListWidget,
                               QListWidgetItem, QPlainTextEdit, QPushButton, QVBoxLayout, QWidget)

from wp.app import spell_data as sd
from wp.app import effect_editor as ee
from wp.app import effect_targets as etg
from wp.app import spell_self
from wp.app import status_add as sa
from wp.app import status_end as se
from wp.app import ui_data
from wp.i18n import i18n
from wp.ui import components as cp
from wp.ui import popups
from wp.ui import run_action as act
from wp.ui import slot_icons as si
from wp.ui import tab_logic as tl
from wp.ui.dialog_size import SizedDialog
from wp.ui.end_field import EndField, ask_end, params
from wp.ui.flow_layout import FlowLayout
from wp.ui.item_dialogs import IMAGES

PICTURE = "status"                     # image_for "status:<sid>"
TEXT_LINES = 3
BOOK_PX = 18                           # the picture on the button "Cast"
VALUE_AIR = 24                         # px round the words of the number field


ACTIONS_MAX = 100                      # the spin box range (UI, not a rule)


def book_icon(color, size):
    return QIcon(si.pixmap("book", color, size))


def store_picture(win, sid, name, path):
    r = win.session_settings("image_add", source=path, name=name, kind="icon", user_folder=win.session.user_dir)
    if r is not None and r.ok:
        r = win.session_settings("image_set_for", target_kind=PICTURE, target_id=sid, image_id=r.info["id"])
    if win.blocks.get("statuses") is not None:
        win.blocks["statuses"].refresh(win.session)
        win.adapt_soon()
    return r


def set_picture(win, sid, name):
    path = win.ask_path(win.tr("status_add.picture"), kinds=IMAGES)
    return store_picture(win, sid, name, path) if path else None


def to_self(win, entry, run=None):
    """A spell of the catalog on the character: the end is asked once, every row of its status block is applied."""
    how = None if win is None or win.session.character is None else ask_end(win, entry["name"])
    if how is None:
        return None
    r = None
    for ent, source in spell_self.statuses(entry):
        r = (run or win.session.dispatch)("apply_status", entry=ent, source=source, **params(how))
    return r


class EffectRow(QWidget):
    """Target (by its words or id), value, type and "+": one effect of the new status."""

    def __init__(self, win, take):
        super().__init__()
        tr = win.tr
        self.offers = etg.offers(win.session, tr)      # package 77: every ability, skill, damage type ... by its name
        row = QHBoxLayout(self)
        row.setContentsMargins(0, 0, 0, 0)
        self.target, self.value, self.btype = popups.Combo(), QLineEdit(), popups.Combo()
        self.target.setEditable(True)
        self.target.setInsertPolicy(QComboBox.NoInsert)
        for t, words in self.offers:
            self.target.addItem(words, t)
        self.target.setCurrentIndex(-1)
        self.target.completer().setFilterMode(Qt.MatchContains)
        self.target.lineEdit().setPlaceholderText(tr("status_add.target"))
        self.value.setPlaceholderText(tr("status_add.value"))
        for b in ee.BTYPES:
            self.btype.addItem(tr("btype." + b), b)
        self.value.setMinimumWidth(self.value.fontMetrics().horizontalAdvance(tr("status_add.value")) + VALUE_AIR)
        self.plus = QPushButton(tr("status_add.effect_add"))
        self.plus.clicked.connect(take)
        for w, stretch in ((self.target, 3), (self.value, 2), (self.btype, 2), (self.plus, 0)):
            row.addWidget(w, stretch)

    def form(self):
        return {"target": etg.id_of(self.offers, self.target.currentText()), "value": self.value.text(),
                "btype": self.btype.currentData()}

    def clear(self):
        self.target.setCurrentIndex(-1)
        self.target.setEditText("")
        self.value.setText("")
        self.btype.setCurrentIndex(0)


class StatusAddDialog(SizedDialog, QDialog):
    def __init__(self, win, page="", entry="", cid=""):
        super().__init__(win)
        self.win, self.session, self.tr, self.cid = win, win.session, win.tr, cid     # cid (package 89A): on this creature
        tr = self.tr
        self.setWindowTitle(tr("status_add.title"))
        lay = QVBoxLayout(self)
        bar = FlowLayout()
        self.pages = {}
        for p in sa.PAGES:
            b = cp.by_key(QPushButton(tr("status_add.page." + p)), "filter")
            b.setCheckable(True)
            b.clicked.connect(lambda _=False, k=p: self.show_page(k))
            self.pages[p] = b
            bar.addWidget(b)
        lay.addLayout(bar)
        self.ready, self.new = self._ready_page(), self._new_page()
        lay.addWidget(self.ready, 1)
        lay.addWidget(self.new, 1)
        low = QHBoxLayout()
        low.addWidget(QLabel(tr("status_end.label")))
        self.end = EndField(tr)
        self.own_end = self.end.value()
        low.addWidget(self.end, 1)
        lay.addLayout(low)
        self.message = QLabel()
        self.message.setObjectName("message")
        self.message.setWordWrap(True)
        lay.addWidget(self.message)
        bar = QHBoxLayout()
        bar.addStretch(1)
        self.ok = cp.by_key(QPushButton(tr("status_end.start")), "apply", small=False)
        self.ok.clicked.connect(self.take)
        self.cast = cp.by_key(QPushButton(tr("status_add.cast")), "apply", small=False)
        self.cast.clicked.connect(lambda _=False: self.take_cast())
        self.spell = None                  # the spell the chosen status comes from (status_add.spell_of)
        self.cancel = QPushButton(tr("form.cancel"))
        self.cancel.clicked.connect(self.reject)
        self.actions_label = QLabel(tr("status_add.actions"))     # package 83 B2: once, for this cast
        self.actions = QSpinBox()
        self.actions.setRange(0, ACTIONS_MAX)
        bar.addWidget(self.actions_label)
        bar.addWidget(self.actions)
        bar.addWidget(self.cast)
        bar.addWidget(self.ok)
        bar.addWidget(self.cancel)
        lay.addLayout(bar)
        self.result_ = None
        self.show_page(page or sa.BASIC)
        if entry:
            self.choose(entry)
        self.setup_size(win, "status_add")

    # ------------------------------------------------------------ a ready one
    def _ready_page(self):
        box = QWidget()
        lay = QVBoxLayout(box)
        lay.setContentsMargins(0, 0, 0, 0)
        self.search = QLineEdit()
        self.search.setPlaceholderText(self.tr("status_add.search"))
        self.search.textChanged.connect(lambda _t: self._fill())
        lay.addWidget(self.search)
        self.list = QListWidget()
        self.list.currentRowChanged.connect(self._describe)
        lay.addWidget(self.list, 1)
        self.about = QLabel()
        self.about.setObjectName("muted")
        self.about.setWordWrap(True)
        lay.addWidget(self.about)
        self.make = QPushButton(self.tr("status_add.make"))     # "+ Add" of the tabs "Basic" and "Own": make one
        self.make.clicked.connect(self.make_here)
        lay.addWidget(self.make, 0, Qt.AlignLeft)
        self.rows = ()
        return box

    def show_page(self, page):
        self.page = page
        for p, b in self.pages.items():
            b.setChecked(p == page)
        self.ready.setVisible(page != sa.NEW)
        self.new.setVisible(page == sa.NEW)
        self.make.setVisible(page in (sa.BASIC, sa.OWN))
        cp.say(self.message, "")
        self._fill()
        self._two_buttons(None)

    def _two_buttons(self, row):
        """A status of a spell: "Cast" with the cost of now in its hover, and "Effect only"."""
        tr = self.tr
        self.spell = sa.spell_of(self.session, row[0]) if row and not self.cid else None
        self.cast.setVisible(self.spell is not None)
        for w in (self.actions_label, self.actions):
            w.setVisible(self.spell is not None)
        if self.spell is not None:
            self.actions.setValue(sd.cast_actions(self.session, self.spell["spid"]))
        self.ok.setText(tr("status_add.only_effect" if self.spell else "status_end.start"))
        self.ok.setToolTip(tr("status_add.only_effect_tip") if self.spell else "")
        if self.spell is not None:
            theme = self.win.theme() if callable(getattr(self.win, "theme", None)) else {}
            self.cast.setIcon(book_icon((theme.get("colors") or {}).get("text", "#808080"), BOOK_PX))
            o = ui_data.cast_offer(self.session, spid=self.spell["spid"], circle=self.spell["circle"])
            lines = [tr("cast.title", name=self.spell["name"])] + tl.cast_lines(tr, o)
            if not self.spell["spid"]:
                lines.append(tr("status_add.not_known"))
            if o.get("refusal") is not None:
                lines.append(tr("cast.refused", why=i18n.text_for(o["refusal"], self.win.lang())))
            self.cast.setToolTip("\n".join(lines))

    def _typed_actions(self):
        """The number the player changed; the usual one is no number of his own: a cast of one round goes on into the next (package 99)."""
        n = self.actions.value()
        return None if n == sd.cast_actions(self.session, self.spell["spid"]) else n

    def _fill(self):
        self.rows = sa.rows(self.session, self.page, self.search.text())
        self.list.clear()
        for _key, name, tip, _e, _s in self.rows:
            it = QListWidgetItem(name)
            it.setToolTip(tip)
            self.list.addItem(it)
        self.about.setText("" if self.rows or self.page == sa.NEW else self.tr("status_add.nothing"))

    def _describe(self, i):
        row = self.rows[i] if 0 <= i < len(self.rows) else None
        self.about.setText(sa.hover(self.tr, self.session, row) if row else "")
        self._two_buttons(row)
        if self.end.value() == self.own_end:       # the end of the ready one, until the player typed another
            self.own_end = sa.end_of(row[3] if row else {})
            self.end.set_value(self.own_end)

    def choose(self, key):
        i = next((i for i, r in enumerate(self.rows) if r[0] == key), -1)
        self.list.setCurrentRow(i)
        return i >= 0

    def make_here(self):
        self.basic.setChecked(self.page == sa.BASIC)
        self.show_page(sa.NEW)

    # ------------------------------------------------------------ an own one
    def _new_page(self):
        tr = self.tr
        box = QWidget()
        form = QFormLayout(box)
        form.setContentsMargins(0, 0, 0, 0)
        self.name, self.text = QLineEdit(), QPlainTextEdit()
        self.text.setFixedHeight(int(self.text.fontMetrics().lineSpacing() * (TEXT_LINES + 1)))
        self.picture_path, self.effects = "", []
        pic = QWidget()
        row = QHBoxLayout(pic)
        row.setContentsMargins(0, 0, 0, 0)
        self.picture = QPushButton(tr("status_add.picture_pick"))
        self.picture.clicked.connect(self.pick_picture)
        self.picture_name = QLabel(tr("status_add.picture_none"))
        self.picture_name.setObjectName("muted")
        row.addWidget(self.picture)
        row.addWidget(self.picture_name, 1)
        self.effect = EffectRow(self.win, lambda _=False: self.add_effect())
        self.effect_list = QWidget()
        self.effect_lines = QVBoxLayout(self.effect_list)
        self.effect_lines.setContentsMargins(0, 0, 0, 0)
        self.effect_list.hide()
        self.basic = QCheckBox(tr("status_add.basic"))
        self.after = popups.Combo()
        self.after.addItem("-", "")
        for sid, name in sa.aftermaths(self.session):
            self.after.addItem(name, sid)
        self.after_ask = QCheckBox(tr("status_add.after_ask"))
        for key, w in (("name", self.name), ("picture", pic), ("effects", self.effect), ("", self.effect_list),
                       ("text", self.text), ("after", self.after), ("", self.after_ask), ("", self.basic)):
            form.addRow(tr("status_add." + key) if key else "", w)
        return box

    def pick_picture(self):
        path = self.win.ask_path(self.tr("status_add.picture"), kinds=IMAGES)
        if path:
            self.picture_path = path
            self.picture_name.setText(path.replace("\\", "/").rpartition("/")[2])
        return path

    def add_effect(self):
        try:
            self.effects.append(sa.effect(self.effect.form()))
        except sa.EffectFormError as e:
            cp.say(self.message, i18n.text_for(ee._refused(e), self.win.lang()), cp.ERROR)
            return False
        cp.say(self.message, "")
        self.effect.clear()
        self._effects()
        return True

    def _effects(self):
        while self.effect_lines.count():
            w = self.effect_lines.takeAt(0).widget()
            w.hide()
            w.hide()
            w.setParent(None)
            w.deleteLater()
        for i, d in enumerate(self.effects):
            b = cp.by_key(QPushButton("%s  \u2715" % sa.effect_text(self.tr, self.session, d)),
                          "effect_drop")
            b.setToolTip(self.tr("status_add.effect_drop"))
            b.clicked.connect(lambda _=False, k=i: self.drop_effect(k))
            self.effect_lines.addWidget(b, 0, Qt.AlignLeft)
        self.effect_list.setVisible(bool(self.effects))

    def drop_effect(self, i):
        del self.effects[i]
        self._effects()

    # ------------------------------------------------------------ both
    def chosen(self):
        """(entry, source) of what the dialog puts on, or None with the message shown."""
        if self.page == sa.NEW:
            form = self.effect.form()
            if (form["target"] or form["value"].strip()) and not self.add_effect():
                return None                # an effect typed but not added yet is taken, not lost
            name = self.name.text().strip()
            if not name:
                cp.say(self.message, self.tr("status_add.name_needed"), cp.ERROR)
                return None
            e = sa.own_entry(name, self.effects, self.text.toPlainText(), self.basic.isChecked(),
                             self.after.currentData(), self.after_ask.isChecked())
            return e, sa.own_ref(self.session.character, name)
        i = self.list.currentRow()
        if not 0 <= i < len(self.rows):
            cp.say(self.message, self.tr("status_add.pick_one"), cp.ERROR)
            return None
        return self.rows[i][3], self.rows[i][4]

    def _how(self, known):
        """The end of the field as parameters, or None with the message shown; the end of an own spell the player did not
        touch stays with the spell (its own rounds, more than 20 of them = until ended)."""
        if known and self.end.value() == self.own_end:
            return {}
        try:
            return params(self.end.stored())
        except se.EndError as e:
            cp.say(self.message, self.tr("status_end.bad", raw=e.raw), cp.ERROR)
            return None

    def _run(self, command, **p):
        r = self.result_ = self.session.dispatch(command, **p)
        if not r.ok:
            cp.say(self.message, i18n.text_for(r, self.win.lang()), cp.ERROR)
        return r

    def take_cast(self):
        """"Cast": the cost of the spell and its effect in one record."""
        how = None if self.spell is None else self._how(bool(self.spell["spid"]))
        if how is None:
            return False
        _o, r = act.cast(self.win, self.session, self.tr, self._run, self.spell["spid"], self.spell["circle"],
                         rows=self.spell["on_self"], how={"self_" + k: v for k, v in how.items()},
                         name=self.spell["name"], actions=self._typed_actions())
        if r is None or not r.ok:
            return False
        self.accept()
        return True

    def take(self):
        got = self.chosen()
        if got is None:
            return False
        key = "" if self.page == sa.NEW else self.rows[self.list.currentRow()][0]
        how = self._how(key.startswith(sa.KNOWN) and not self.cid)
        if how is None:
            return False
        command, p = sa.start(self.session, key, got[0], got[1], how, self.cid)
        r = self._run(command, **p)
        if not r.ok:
            return False
        if self.page == sa.NEW and self.picture_path and not self.cid:
            store_picture(self.win, r.info["sid"], got[0]["name"], self.picture_path)     # a refusal shows its reason
        self.accept()
        return True


def open_status_add(win, page="", entry="", cid=""):
    dlg = win.status_add = StatusAddDialog(win, page, entry, cid)
    if not win.quiet:
        dlg.open()
    return dlg
