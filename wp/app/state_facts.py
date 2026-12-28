"""The state "Vulnerability" for the header of the new main screen (package 94B), without Qt."""
from wp.app import ui_data
from wp.commands import action_cmds, main_cmds
from wp.model import gauge
from wp.rules_data import rules as rd
from wp.settings import images

VULNERABLE = gauge.STATUS[gauge.VULNERABLE]


def status(ch):
    """The status of the sheet that is on now, or None."""
    return main_cmds.hanging(ch, VULNERABLE)


def stacks(ch):
    st = status(ch)
    return max(1, st.stacks) if st is not None else 0


def most(ch):
    return int(rd.const("effect.status_stacks_max", ch))


def can_shed(ch):
    """In a fight with an action left, while it hangs."""
    need = int(rd.const("effect.status_shed_actions", ch))
    return bool(ch.in_combat and status(ch) is not None and action_cmds.actions_current(ch) >= need)


def text(session):
    return ui_data.catalog_entry(session, "statuses", VULNERABLE)["text"]


def picture(session, iid):
    """The file of a picture of the program by its id, "" = there is none."""
    path, missing = images.resolve(session.app, iid, session.user_dir) if iid else ("", "none")
    return "" if missing else path
