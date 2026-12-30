""""Create" of the creation window (package 82 E, RULES/creation.md): one question with what is still open, then the
character is saved, opened, the draft deleted and the window closed."""
from PySide6.QtWidgets import QDialog, QListWidget, QVBoxLayout

from wp.app import creation as cr
from wp.app import creation_drafts as dr
from wp.app import creation_gifts as gifts
from wp.app import creation_rows as rows
from wp.app import creation_view as cv
from wp.app import files
from wp.app.session import CommandError
from wp.ui import creation_widgets as cw
from wp.ui import ok_box
from wp.ui.dialog_size import SizedDialog


def name_refusal(win):
    """Why the character cannot be saved under this name, in words ("" = it can)."""
    name = win.draft["name"].strip()
    if not name:
        return win.tr("creation.need_name")
    if files.name_problem(name):
        return win.tr("reason.bad_name", values=(name,))
    taken = [n for n in win.main.session.list_characters() if n.casefold() == name.casefold()]
    return win.tr("creation.name_taken", name=name) if taken else ""


def confirmed(win):
    found = cv.open_items(win.tr, win.session)
    given = gifts.summary(win.tr, win.session)
    if not found and not given:
        return True
    lines = [win.tr("creation.create_ask")] + ["- " + line for line in found] if found else []
    if given:                          # package 87A2 B4
        lines += [win.tr("gift.list", list="; ".join(given))]
    text = "\n".join(lines)
    choices = (("back", win.tr("creation.return")), ("create", win.tr("creation.create")))
    return win.ask_choice(text, choices, "back") == "create"


def character(win):
    """The finished character: full resources, no training left, one journal line."""
    tr, draft, session = win.tr, win.draft, win.session
    ch, given = session.character, gifts.summary(tr, session)
    if given:                          # package 87A2 B4: the GM sees it on the sheet
        ch = gifts.noted(ch, cr.NOTES_KIND, tr("gift.note"), given)
    return cr.finished(ch, rows.race_name(tr, session, draft), rows.class_name(tr, session, draft),
                       files.stamp(win.main.session.clock()))


def heroes(session):
    """((name, the id of his design), ...) of the other heroes that have one."""
    found = []
    for did, _name, _live, users in session.designs_view()["designs"]:
        found += [(who, did) for who in users]
    return tuple(sorted(found, key=lambda x: x[0].casefold()))


def ask_look(win):
    """Package 102, A11 [OWNER]: after "Create", when there are other heroes: "Take the look of ..." a hero, or "As now". The design holds the
    style, the scale and the layout; the abbreviations and the kind of the rolls are one setting for all heroes, so they are the same anyway."""
    main = win.main.session
    found = heroes(main)
    if not found:
        return None
    now = next((did for did, _n, live, _u in main.designs_view()["designs"] if live), None)
    dlg = win.look_dialog = LookDialog(win, [who for who, _did in found])
    if win.quiet:
        dlg.pick(getattr(win, "answer_look", ""))
    else:
        dlg.exec()
    return dict(found).get(dlg.chosen(), now)


class LookDialog(SizedDialog, QDialog):
    """"As now" or one of the heroes; closed = as now."""

    def __init__(self, win, names):
        super().__init__(win)
        self.names = [""] + list(names)
        self.setWindowTitle(win.tr("creation.look_title"))
        lay = QVBoxLayout(self)
        lay.addWidget(cw.label(win.tr("creation.look_from")))
        self.list = QListWidget()
        self.list.addItems([win.tr("creation.look_now")] + list(names))
        self.list.setCurrentRow(0)
        self.list.itemDoubleClicked.connect(lambda _x=None: self.accept())
        lay.addWidget(self.list, 1)
        box = ok_box.buttons(win.tr, "create")
        box.accepted.connect(self.accept)
        box.rejected.connect(self.reject)
        lay.addWidget(box)
        self.setup_size(win, "creation_look")

    def pick(self, name):
        self.list.setCurrentRow(max(0, self.names.index(name) if name in self.names else 0))

    def chosen(self):
        return self.names[max(0, self.list.currentRow())]


def create(win):
    why = name_refusal(win)
    if why:
        win.message(why)
        win.focus_name()
        return False
    if not confirmed(win):
        return False
    main, name = win.main, win.draft["name"].strip()
    if not main.files._keep_changes():
        return False
    win.session.change(name=name)
    if win.look is None:
        win.look = ask_look(win)
    try:
        main.session.new(name, character(win), win.look)
    except CommandError as e:
        main.refusal(e)
        return False
    if win.draft.get("file"):
        dr.delete(main.session, win.draft["file"])
    win.created = True
    main.files._done(name)
    win.close()
    return True
