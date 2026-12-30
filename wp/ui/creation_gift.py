"""The gifts of the GM in the window "Creating a character" (package 87B B-1.14): the small button with a gift box right of
every button with a price, the mark at a row that was given, the line "Gifts: N" with its list, the small window of
training and money. One press = the same purchase for nothing; no question. Only here: a ready character has no gifts
(the editor mode changes it for nothing)."""
from PySide6.QtCore import Qt, QTimer
from PySide6.QtWidgets import (QDialog, QDoubleSpinBox, QFormLayout, QHBoxLayout, QLabel, QLineEdit, QMenu,
                               QPushButton, QSpinBox, QVBoxLayout, QWidget)

from wp.app import creation_gifts as gifts
from wp.i18n import i18n
from wp.ui import components as cp
from wp.ui import icons as ui_icons
from wp.ui import popups
from wp.ui import slot_icons as si
from wp.ui.ns_button import Word
from wp.ui.flow_layout import FlowLayout, flow_policy
from wp.ui import ok_box
from wp.ui.dialog_size import SizedDialog

PICTURE, LINE = "gift", "1.6"
POINTS_MAX = 10 ** 6                   # input limit of the points of a gift (UI)
LONG = 60                              # letters of a line of the list before it wraps (UI)
AIR = 8                                # px round the picture (UI)
LEAST = 24                             # px at 100 %: the least click area (UI)
MOST = 16777215                        # no limit (Qt)
FIRST = 100                            # the number the small window starts with (UI)


def _pixmap(win, session, token):
    toks, side = ui_icons.tokens(getattr(win, "main", win), session)       # the creation window looks as the program
    return si.pixmap(PICTURE, toks.get(token) or toks["text"], side, LINE), side


def button(tr, win, session, on, why="", focus=""):
    """The button with the gift box; why = the reason it cannot be given (grey)."""
    pm, side = _pixmap(win, session, "muted")
    b = QPushButton()
    b.setObjectName("small")
    b.setProperty("gift", True)
    b.setAutoDefault(False)
    b.setIcon(pm)
    b.setIconSize(ui_icons.size(side))
    least = max(LEAST, side + AIR)
    b.setMinimumSize(least, LEAST)
    b.setMaximumWidth(least + AIR)
    b.setToolTip(why or tr("gift.tip"))
    b.setAccessibleName(tr("gift.tip"))
    b.setEnabled(not why)
    if focus:
        b.setProperty("focus_key", focus)
    b.clicked.connect(lambda _=False: QTimer.singleShot(0, b, on))
    return b


def why_not(session, win, command, params):
    """The reason in words, "" = it can be given."""
    no = gifts.refusal(session.character, command, params)
    return "" if no is None else i18n.text_for(no, win.lang() if win is not None else i18n.BASE)


def of_purchase(tr, win, session, command, params, run, focus="", sure=False):
    """The gift button of one purchase. run(command, **params) is what runs a command in this window; sure = the
    purchase itself is possible now, so no second dry run."""
    return button(tr, win, session, lambda: run("gift", do=command, params=params),
                  "" if sure else why_not(session, win, command, params), focus)


def mark(tr, win, session, found):
    """The sign at a row that was given; None = nothing there is a gift."""
    if not found:
        return None
    pm, _side = _pixmap(win, session, "success")
    lab = QLabel()
    lab.setPixmap(pm)
    lab.setProperty("gift_mark", True)
    lab.setToolTip("\n".join(gifts.hover(tr, g) for g in found))
    return lab


def mark_of(tr, win, session, ref):
    return mark(tr, win, session, gifts.on(session, ref)) if ref else None


def beside(*widgets):
    """Widgets in one line without air (the button with the price and the gift)."""
    w = QWidget()
    lay = QHBoxLayout(w)
    lay.setContentsMargins(0, 0, 0, 0)
    lay.setSpacing(1)
    for x in widgets:
        if x is not None:
            lay.addWidget(x)
    return w


class GiftList(QWidget):
    """"Gifts: 2" - a press opens the list: what, its steps, the day, "Remove". No gifts = not shown."""

    def __init__(self, run, opened=False):
        super().__init__()
        self.run, self.opened, self.shown = run, opened, None
        self.box = QVBoxLayout(self)
        self.box.setContentsMargins(0, 0, 0, 0)
        self.head, self.removes, self.lines = None, {}, []
        self.on_toggle = lambda opened: None

    def show_data(self, tr, session):
        self.shown = (tr, session)
        cp.drop_focus(self)
        while self.box.count():
            w = self.box.takeAt(0).widget()
            if w is not None:
                w.hide()
                w.setParent(None)
                w.deleteLater()
        self.head, self.removes, self.lines = None, {}, []
        found = gifts.of_draft(session)
        self.setVisible(bool(found))
        if not found:
            return
        self.head = Word("%s %s" % (tr("gift.count", n=len(found)), "\u25be" if self.opened else "\u25b8"))
        self.head.setAutoDefault(False)
        self.head.setProperty("focus_key", "gifts")
        self.head.clicked.connect(lambda _=False: QTimer.singleShot(0, self, self.toggle))
        holder = beside(self.head)
        holder.layout().addStretch(1)
        self.box.addWidget(holder)
        if self.opened:
            for g in found:
                self._row(tr, g)

    def toggle(self):
        self.opened = not self.opened
        self.on_toggle(self.opened)
        self.show_data(*self.shown)

    def _row(self, tr, g):
        text = gifts.of(tr, g)
        line = QWidget()
        lay = FlowLayout(line)
        flow_policy(line)
        lab = QLabel(text)
        lab.setWordWrap(len(text) > LONG)      # a short line stays one line
        b = cp.by_key(QPushButton(tr("gift.remove")), "remove")
        b.setObjectName("small")
        b.setAutoDefault(False)
        b.setProperty("focus_key", "gift_remove_%s" % g.key)
        b.clicked.connect(lambda _=False, key=g.key: QTimer.singleShot(0, self, lambda: self.run("remove_gift", key=key)))
        lay.addWidget(lab)
        lay.addWidget(b)
        self.lines.append(text)
        self.removes[g.key] = b
        self.box.addWidget(line)


def listing(page):
    """The list on a page of the creation, which is built anew at every change: open stays open."""
    out = GiftList(page.send, getattr(page, "gifts_open", False))
    out.on_toggle = lambda opened: setattr(page, "gifts_open", opened)
    out.show_data(page.tr, page.session)
    return out


class PointsDialog(SizedDialog, QDialog):
    """Training or money from the GM: the number and what for; Enter = done."""

    def __init__(self, win, tr, what, name):
        super().__init__(win)
        self.what = what
        self.setWindowTitle(tr("gift.points_title", name=name))
        lay, form = QVBoxLayout(self), QFormLayout()
        self.number = QSpinBox() if what == gifts.TRAINING else QDoubleSpinBox()
        self.number.setRange(1 if what == gifts.TRAINING else 0, POINTS_MAX)
        self.number.setValue(FIRST)
        self.number.selectAll()
        self.note = QLineEdit()
        form.addRow(tr("gift.points_n"), self.number)
        form.addRow(tr("gift.points_note"), self.note)
        lay.addLayout(form)
        box = ok_box.buttons(tr, "add")
        box.accepted.connect(self.accept)
        box.rejected.connect(self.reject)
        lay.addWidget(box)
        self.setup_size(win, "gift_points")

    def params(self):
        self.number.interpretText()
        n = self.number.value()
        return {"what": self.what, "n": int(n) if n == int(n) else n, "note": self.note.text().strip()}


def ask_points(win, tr, what, run):
    dlg = PointsDialog(win, tr, what, tr("gift.what." + what))
    dlg.accepted.connect(lambda: run("gift_points", **dlg.params()))
    win.gift_dialog = dlg
    if not win.quiet:
        dlg.open()
    return dlg


def points_button(tr, win, session, what, run, focus=""):
    b = button(tr, win, session, lambda: ask_points(win, tr, what, run), focus=focus or "gift_" + what)
    b.setToolTip(tr("gift.points_tip", name=tr("gift.what." + what)))
    return b


def give_creature(win, tr, session, run):
    """Package 89A A9: a creature from the GM, only here: a template or a new one. The menu {template id or "new": action}."""
    from wp.app import creature_view as cv
    from wp.ui.creature_form import open_creature_form
    menu, acts = QMenu(win), {}
    menu.setAttribute(Qt.WA_DeleteOnClose)
    acts["new"] = menu.addAction(tr("creature.new") + "...")
    acts["new"].triggered.connect(lambda _=False: open_creature_form(
        win, lambda _command, fields: run("gift", do="create_creature", params={"fields": fields}), session=session))
    for e, _src in cv.templates(session, called=False):
        if "fid" not in e:
            acts[e["id"]] = menu.addAction(e["name"])
            acts[e["id"]].triggered.connect(lambda _=False, x=e: run("gift", do="summon_from_template", params={"entry": x}))
    win.gift_menu, win.gift_acts = menu, acts
    if not win.quiet:
        popups.menu(menu, popups.pressed(win), win)
    return acts


def creature_button(tr, win, session, run):
    b = button(tr, win, session, lambda: give_creature(win, tr, session, run), focus="gift_creature")
    b.setText(tr("creature.gift"))
    b.setMaximumWidth(MOST)
    b.setToolTip(tr("creature.gift_tip"))
    return b
