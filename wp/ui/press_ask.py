"""The questions of a press (package 87C): which damage of this round, which bad statuses, does the concentration hold."""
from PySide6.QtWidgets import QCheckBox, QDialog, QDialogButtonBox, QLabel, QVBoxLayout

from wp.app import journal_text
from wp.app import roll_text as rt
from wp.app import skill_rows as sr
from wp.ui import roll_copy as rc

COPY, BROKEN, HELD = "copy", "broken", "held"
NUMBER = "skill:concentration"


def ticks(win, title, rows):
    """The ids left ticked of ((id, name), ...), all ticked at first; None = closed. Tests set win.answer_ticks."""
    win.messages.append(title)
    if win.quiet:
        return getattr(win, "answer_ticks", tuple(key for key, _n in rows))
    box = QDialog(win)
    box.setWindowTitle(title)
    lay = QVBoxLayout(box)
    label = QLabel(title)
    label.setWordWrap(True)
    lay.addWidget(label)
    made = []
    for key, name in rows:
        t = QCheckBox(name)
        t.setChecked(True)
        lay.addWidget(t)
        made.append((key, t))
    buttons = QDialogButtonBox()
    buttons.addButton(win.tr("dialog.ok"), QDialogButtonBox.AcceptRole)
    buttons.addButton(win.tr("dialog.cancel"), QDialogButtonBox.RejectRole)
    buttons.accepted.connect(box.accept)
    buttons.rejected.connect(box.reject)
    lay.addWidget(buttons)
    ok = box.exec() == QDialog.Accepted
    out = tuple(key for key, t in made if t.isChecked())
    box.deleteLater()
    return out if ok else None


def hits(win):
    """((line, words), ...) of the damage received this round, newest first."""
    return tuple((x.lid, "; ".join(journal_text.text(e, win.lang(), win.session.character) for e in x.entries) or str(x.lid))
                 for x in win.session.round_hits())


def concentration(win, name):
    """The throw; a hero without the skill throws the number the tab "Skills" shows for it (package 95R: it was a fault)."""
    tr, session = win.tr, win.session
    own = next((r for r in sr.every(session, lambda sid: sid) if r.sid == NUMBER.rpartition(":")[-1]), None)
    if own is None or own.there:
        return rt.check(tr, session, NUMBER, name, rc.fmt(session))
    return rt.plain_check(name, own.number, "", rc.fmt(session))


def focus(win, name, dc):
    """True = the player says that the concentration broke. "Copy" gives the roll and asks again."""
    tr = win.tr
    text = tr("focus_ask.text", name=name, dc=dc)
    rows = ((COPY, tr("focus_ask.copy")), (BROKEN, tr("focus_ask.broken")), (HELD, tr("focus_ask.held")))
    got = win.ask_choice(text, rows, COPY)
    if got == COPY:
        rc.put(win, concentration(win, tr("focus_ask.roll", dc=dc)), text)
        got = win.ask_choice(text, rows[1:], HELD)
    return got == BROKEN

