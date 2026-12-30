"""The card "What to learn" of the row "Weapon" (package 102, A12 [OWNER]): three short questions, one after another in one card: my own weapon by
its name / a kind / a whole group or style, each with its price; which one; in which style, when it stands in several. The data: app/weapon_pick.py."""
from wp.app import mastery_data as md
from wp.app import weapon_pick as wp_
from wp.ui import ns_card as nc

PIDS = (wp_.GRADE, wp_.BASICS)


def ask(win, at, session, take):
    """take(node id) after the last answer."""
    tr, state = win.tr, {"scale": "", "thing": None}

    def to(**values):
        state.update(values)

    def scales(card):
        card.head(tr("weapon.what"))
        for s, (grade, basics) in wp_.base_prices(session.character).items():
            card.button(s, tr("weapon.scale." + s, grade=grade, basics=basics), lambda s=s: to(scale=s), keep=True)

    def which(card):
        card.head(tr("weapon.which." + state["scale"]))
        found = wp_.things(session, state["scale"])
        made = []
        for key, name, groups in found:
            if state["scale"] == wp_.GROUP:
                made.append(card._button(key, name, lambda k=key: take(k)))
            elif len(groups) == 1:
                made.append(card._button(key, name, lambda k=key, g=groups[0]: take(wp_.ways(session, k, (g,))[0][0]),
                                         tip=md.group_name(session, groups[0])))
            else:
                made.append(card._button(key, name, lambda k=key, n=name, g=groups: to(thing=(k, n, g)), keep=True))
        card.choices(made)
        card.button("back", tr("card.back"), lambda: to(scale=""), keep=True)

    def style(card):
        key, name, groups = state["thing"]
        card.head(tr("weapon.style", name=name))
        for wid, title, level, *prices in wp_.ways(session, key, groups):
            words = "%s \u00b7 %s" % (title, tr("mastery.level.%d" % level) if level else tr("mastery.not_learned"))
            for word, price in zip(("weapon.grade_for", "weapon.basics_for"), prices):
                words += "" if price is None else " \u00b7 " + tr(word, n=price)
            card.button(wid, words, lambda w=wid: take(w))
        card.button("back", tr("card.back"), lambda: to(thing=None), keep=True)

    def fill(card):
        (style if state["thing"] else which if state["scale"] else scales)(card)
    return nc.show(win, fill, at)
