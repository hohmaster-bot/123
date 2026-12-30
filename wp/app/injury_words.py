"""The name of an injury for a reader: one the program named itself carries its severity as the name ("light"): said in the language of the window
(package 95: the row "On the hero" showed the English word). A name of the player stays."""
from wp.core import injuries as inj
from wp.i18n import i18n


def price(severity):
    """The pain an injury of this severity takes away: so much has to be there."""
    return inj.SEVERITY[severity][0]


def shown(tr, name):
    return tr("injury_name." + name) if name in inj.SEVERITY else name


def said(session, name):
    return shown(lambda key: i18n.t(key, session.setting("language") or i18n.BASE), name)


def held(jid):
    """How a status hangs on an injury: no end of its own, it goes with the injury (package 101, B9)."""
    from wp.core.effects import INFINITE
    from wp.model.links import INJURY
    return {"end": INFINITE, "held_by": INJURY + jid}
