"""The abilities the player writes for a class (package 83 A8): the block on the card of every class in step 3 and
"Own entry" of the abilities tile in step 4. A row is a choice of the draft bound to its class (of = "class:<id>"): the
command add_own_ability, the same form as on the tab "Class" of the program."""
from wp.app.session import DispatchResult
from wp.i18n import i18n
from wp.ui import components as cp
from wp.ui import creation_widgets as cw
from wp.ui.own_ability_dialog import OwnAbilityDialog

COMMAND = "add_own_ability"


def open_form(win, step=None):
    """The form of a new ability of the chosen class, or of one already written (step)."""
    if not win.draft["class"].get("id"):
        win.message(win.tr("creation.pick_class"))
        return None
    dlg = win.ability_dialog = OwnAbilityDialog(win, win.tr, step["params"] if step else None)
    dlg.accepted.connect(lambda: save(win, dlg.params(), step))
    if not win.quiet:
        dlg.open()
    return dlg


def save(win, params, step=None):
    session = win.session
    if step is None:
        r = session.dispatch(COMMAND, of="class:" + win.draft["class"]["id"], **params)
    else:                              # changed in place; refused = the old one stays
        old, step["params"] = step["params"], dict(params)
        session.rebuild(tell=False)
        done = session.result(step["key"])
        r = DispatchResult(done.ok, reason=done.reason, params=done.params)
        if not done.ok:
            step["params"] = old
        session.rebuild()
    if not r.ok:
        win.message(i18n.text_for(r, win.lang()))
    return r


def block(page, lay, cid):
    """The block "Own abilities" of the class card."""
    tr, win, session = page.tr, page.win, page.session
    box, inner = cw.frame(tr("creation.own_abilities"))
    lay.addWidget(box)
    level = session.character.level
    for step in session.steps(COMMAND, of="class:" + cid):
        p, key = step["params"], step["key"]
        at = int(p.get("level") or 1)
        now = tr("creation.at_once") if at <= level else tr("creation.from_level", level=at)
        inner.addWidget(cw.label("%s - %s" % (p.get("title", ""), now), "row_label"))
        if p.get("text"):
            inner.addWidget(cw.label(p["text"], "muted"))
        done = session.result(key)
        if done is not None and not done.ok:
            why = i18n.text_for(DispatchResult(False, reason=done.reason, params=done.params), win.lang())
            inner.addWidget(cw.label("%s %s" % (cp.KINDS["signs"]["warning"], why), "warning"))
        inner.addWidget(cw.flow(
            cw.button(tr("creation.change"), lambda s=step: open_form(win, s), focus="own_change_%d" % key),
            cw.button(tr("creation.remove"), lambda k=key: session.remove(k), focus="own_remove_%d" % key)))
    inner.addWidget(cw.flow(cw.button(tr("creation.own_ability"), lambda: open_form(win), focus="own_ability")))
