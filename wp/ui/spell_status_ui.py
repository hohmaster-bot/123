"""The status block of a spell on the Spells tab (package 56, owner 2026-12-08: "A BUFF (Haste) gets a button: put it on
myself for the actual number of rounds. A DEBUFF (Entangle) is on enemies: ... the owner can add it to Statuses as a
TIMER ONLY").

tip_lines: the hover lines of the spell (each status: name, buff / debuff, rounds now or the formula, escape DC, text).
status_menu: the row button "Statuses" opens a menu: "On myself: X (N rounds)" for a buff (spell_status) and
"Timer only: X (N rounds)" for any row (spell_status timer=True); a formula with no number asks the rounds.
copy_text: the spell description and its statuses to the clipboard ("Copy description").
"""
from PySide6.QtWidgets import QMenu

from wp.app import spell_data as sd
from wp.app import status_window as sw
from wp.ui import popups

NEWLINE = "\n"


def _rounds(tr, n, formula, limit=None):
    if n is not None and limit is not None and n > limit:      # package 58: more than 20 rounds = until ended
        return tr("spell_status.rounds_long", n=n)
    if n is not None:
        return tr("spell_status.rounds", n=n)
    return tr("spell_status.formula", f=formula) if formula else tr("spell_status.until_end")


def tip_lines(tr, rows, limit=None):
    out = []
    for _i, name, kind, n, formula, dc, text in rows:
        out.append(tr("spell_status.line", name=name, kind=tr("status_window.kind." + kind),
                      rounds=_rounds(tr, n, formula, limit)))
        if dc:
            out.append(tr("spell_status.escape", dc=dc))
        if text:
            out.append("  " + text)
    return out


def linked_lines(tr, session, rec):
    """Package 75 (owner): the status of a spell next to it: its name, rounds and effects."""
    from wp.app import status_add as sa
    out = []
    limit = sd.until_ended_over(session)
    for (i, name, kind, n, formula, _dc, _text), e in zip(sd.status_rows(session, rec), sd.status_entries(session, rec)):
        line = tip_lines(tr, ((i, name, kind, n, formula, 0, ""),), limit)[0]
        effects = ", ".join(sa.effect_text(tr, session, d) for d in e.get("effects") or ())
        out.append(line + (": " + effects if effects else ""))
    return out


def status_menu(page, spid):
    win, tr, s = page.block.win, page._tr, page.session
    rec = next((x for x in s.character.spells if x.spid == spid), None)
    rows = sd.status_rows(s, rec)
    if win is None or not rows:
        return None
    menu = page.status_menu_widget = QMenu(win)
    menu.setToolTipsVisible(True)
    limit = sd.until_ended_over(s)
    for i, name, kind, n, formula, _dc, text in rows:
        if kind != sw.DEBUFF:
            a = menu.addAction(tr("spell_status.self", name=name, rounds=_rounds(tr, n, formula, limit)))
            a.setToolTip(text)
            a.triggered.connect(lambda _=False, k=i: page.run("spell_status", spid=spid, index=k))
        a = menu.addAction(tr("spell_status.timer", name=name, rounds=_rounds(tr, n, formula, limit)))
        a.setToolTip(text)
        a.triggered.connect(lambda _=False, k=i, m=n: timer(page, spid, k, m))
    if not win.quiet:
        popups.menu(menu, popups.pressed(win), win)
    return menu


def timer(page, spid, index, n):
    """A timer only; a row without a number (no formula) asks the rounds."""
    if n is not None:
        return page.run("spell_status", spid=spid, index=index, timer=True)
    win = page.block.win
    m = win.ask_int(page._tr("status_window.title"), page._tr("spell_status.ask_rounds"), 1) if win else None
    return None if not m else page.run("spell_status", spid=spid, index=index, timer=True, ticks=m)


def copy_text(page, rec):
    """The description of the spell and its statuses, copied to the clipboard; returns the text."""
    if rec is None:
        return ""
    tr = page._tr
    lines = [str(rec.get("name", "") if isinstance(rec, dict) else rec.name), sd.description(rec)]
    lines += tip_lines(tr, sd.status_rows(page.session, rec), sd.until_ended_over(page.session))
    text = NEWLINE.join(x for x in lines if x)
    from PySide6.QtGui import QGuiApplication
    QGuiApplication.clipboard().setText(text)
    page.copied = text
    return text
