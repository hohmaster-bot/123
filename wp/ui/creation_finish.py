""""Create" of the creation window (package 82 E, RULES/creation.md): one question with what is still open, then the
character is saved, opened, the draft deleted and the window closed."""
from wp.app import creation as cr
from wp.app import creation_drafts as dr
from wp.app import creation_gm as gifts
from wp.app import creation_rows as rows
from wp.app import creation_view as cv
from wp.app import files
from wp.app.session import CommandError
from wp.commands import dispatch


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
    given = gifts.words(win.tr, win.session)
    if not found and not given:
        return True
    lines = [win.tr("creation.create_ask")] + ["- " + line for line in found] if found else []
    if given:                          # package 87A2 B4
        lines += [win.tr("creation.gm.list", list=", ".join(given))]
    text = "\n".join(lines)
    choices = (("back", win.tr("creation.return")), ("create", win.tr("creation.create")))
    return win.ask_choice(text, choices, "back") == "create"


def character(win):
    """The finished character: full resources, no training left, one journal line."""
    tr, draft, session = win.tr, win.draft, win.session
    ch, given = session.character, gifts.words(tr, session)
    if given:                          # package 87A2 B4: the GM sees it on the sheet
        ch = dispatch(ch, "add_note", kind=cr.NOTES_KIND, name=tr("creation.gm.note"), text="\n".join(given)).state
    return cr.finished(ch, rows.race_name(tr, session, draft), rows.class_name(tr, session, draft),
                       files.stamp(win.main.session.clock()))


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
