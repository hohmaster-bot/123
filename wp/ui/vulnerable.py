"""The cell "Vulnerability" in the header of the new main screen (package 94B R5): the stacks of the status of this name. An arrow up = one
more; an arrow down in a fight = "take one off (1 action)"; without an action left, or outside a fight, it goes without a price."""
from wp.app import state_facts as sf
from wp.ui import ns_card as nc
from wp.ui import ns_kit as nk


def count(session):
    return sf.stacks(session.character)


def most(session):
    return sf.most(session.character)


def step(block, n):
    s = block.session
    if n < 0 and sf.can_shed(s.character):
        return block.run("shed_status", sid=sf.status(s.character).sid)
    return block.run("step_status", aid=sf.VULNERABLE, delta=n)


def card(block, at):
    win, s = block.win, block.session
    tr = win.tr

    def fill(card):
        now = count(s)
        card.head(tr("state.vulnerability"), now)
        g = nk.Grid(most(s))
        g.lay.setHorizontalSpacing(2)
        for n in range(1, most(s) + 1):
            b = card._button("stack:%d" % n, str(n), lambda n=n: block.run("step_status", aid=sf.VULNERABLE, delta=n - count(s)), keep=True, checked=n == now)
            nk.paint(b, "ns", "small")
            g.put(b)
        card.outer.addWidget(g)
        if now:
            card.button("free", tr("ns.shed_free"), lambda: block.run("step_status", aid=sf.VULNERABLE, delta=-1), keep=True)
            card.button("off", tr("statuses.end"), lambda: block.run("step_status", aid=sf.VULNERABLE, delta=-count(s)), keep=True)
        card.note(sf.text(s), "line")
    return nc.show(win, fill, at)
