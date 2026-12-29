"""The live card at the right of a form of an own thing (package 99, ergo/ux3_builder.html): the name, how it will stand on the screen,
what changes for the hero, the checks in words. It looks at the fields every WATCH ms while the form is open and counts again when
nothing has changed for one look: whatever box was used, also a window opened from the form. The numbers: wp/app/own_card.py."""
from PySide6.QtCore import QObject, QTimer
from PySide6.QtGui import QGuiApplication
from PySide6.QtWidgets import QHBoxLayout

from wp.app import create as cr
from wp.app import forms
from wp.app import own_card as oc
from wp.ui import ns_kit as nk
from wp.ui import ns_look as lk
from wp.ui.ns_side import SideCard

WATCH = 200                            # ms after the last key
SIDE_W = 310                           # px at 100 %
LEAST_SCREEN = 1000                    # a narrower screen shows the form alone
MARKS = {True: "\u2713", False: "!", None: "!"}
TONES = {True: "good", False: "warn", None: ""}


def side_width():
    return round(SIDE_W * lk.INK["scale"])


def room(form):
    """Is the screen wide enough for a form and its card beside it."""
    wide = (form.screen() or QGuiApplication.primaryScreen()).availableGeometry().width()
    return wide >= round(LEAST_SCREEN * lk.INK["scale"])


def fill(card, tr, got, base_name="", problem="", numbers=True):
    """The parts of the drawing: head, "how it will be", "what changes" (not of a technique: numbers), "check"."""
    card.head(got.title or tr("own.card.name"))
    if got.sub:
        card.note(got.sub)
    if problem:
        nk.paint(card.note(problem, "line"), "tone", "warn")
        return
    if got.lines:
        card.note(tr("own.card.comes"))
        for text in got.lines:
            card.note(text, "line")
    if (got.lines or got.changes) and numbers:
        card.note(tr("own.card.changes_from", name=base_name) if base_name else tr("own.card.changes"))
    for name, a, b in got.changes:
        card.row(name, "%s \u2192 %s" % (a, b))
    if got.lines and not got.changes and numbers:
        card.note(tr("own.card.no_change"), "line")
    if got.lines or got.checks:
        card.note(tr("own.card.check"))
    for ok, text in got.checks:
        nk.paint(card.note("%s %s" % (MARKS[ok], text), "line"), "tone", TONES[ok])
    if got.lines and not got.checks:
        nk.paint(card.note("%s %s" % (MARKS[True], tr("own.check.fine")), "line"), "tone", "good")


class Watch(QObject):
    """state() = what the fields say now (anything with a repr); show() = count again."""

    def __init__(self, form, state, show):
        super().__init__(form)
        self.form, self.state, self.show, self.seen, self.due = form, state, show, None, True
        self.timer = QTimer(self)
        self.timer.setInterval(WATCH)
        self.timer.timeout.connect(self.look)
        self.timer.start()

    def look(self):
        if not self.form.isVisible():
            return
        now = repr(self.state())
        if now != self.seen:
            self.seen, self.due = now, True
        elif self.due:
            self.due = False
            self.show()


class LiveCard:
    def __init__(self, form):
        self.form, self.side, self.got = form, SideCard(), oc.EMPTY
        self.side.setFixedWidth(side_width())
        lay = form.layout()
        at = lay.indexOf(form.scroll)
        lay.removeWidget(form.scroll)
        row = QHBoxLayout()
        row.setSpacing(nk.px(lk.INK["scale"], "col_gap"))
        row.addWidget(form.scroll, 1)
        row.addWidget(self.side)
        lay.insertLayout(at, row, 1)
        self.side.setVisible(room(form))
        self.show()
        self.watch = Watch(form, self.state, self.show)

    def state(self):
        try:
            return self.form.entry_now()
        except forms.FormError as e:
            return e.key, e.values

    def base(self):
        """(the entry it is compared with, its name): the stored one, or the pattern."""
        f = self.form
        if f.oid:
            return f.entry, str(f.entry.get("name") or "")
        e = cr._entry(f.session, f.kind, f.seed_id) if f.seed_id and f.kind == oc.WEAPONS else None       # the rest: the hero without it
        return e, str((e or {}).get("name") or "")

    def show(self):
        f, tr = self.form, self.form.win.tr
        base, name = self.base()
        problem = ""
        try:
            entry = f.entry_now()
            self.got = oc.card(f.session, tr, f.kind, entry, base)
            if f.session.character is None:
                problem = tr("own.card.no_hero")
        except forms.FormError as e:
            problem = f.error_text(e)
        self.side.show_card(f.win, lambda card: fill(card, tr, self.got, name, problem))
