"""The actions and the reactions of a creature as dots (packages 89A, 93): on its card, its small card and a reference card. A press
on a full dot takes one action, on an empty one gives one back; a free dot of a reaction asks like the square of the character: spend it, or a free
attack; a spent one is given back. card = a widget with .run, ._button, .buttons."""
from PySide6.QtWidgets import QLabel, QMenu

from wp.app import creature_view as cv
from wp.ui import creature_play as play
from wp.ui import popups

FULL, EMPTY = "\u25cf", "\u25cb"


def fill(card, tr, row, block):
    """The two groups into the flow row; without actions of its own the words that the owner pays."""
    h = block["head"]
    if h["actions_max"]:
        row.addWidget(QLabel(tr("creature.actions_word")))
        for i in range(h["actions_max"]):
            left = h["actions"] + (-1 if i < h["actions"] else 1)               # package 101, A6: any full one takes ONE, any empty one gives ONE back
            row.addWidget(card._button("dot:%d" % i, FULL if i < h["actions"] else EMPTY,
                                       lambda n=left: card.run("set_creature_actions", cid=card.cid, left=n), tr("creature.dot_tip")))
    else:
        lab = QLabel(tr("creature.owner_actions"))
        lab.setObjectName("muted")
        row.addWidget(lab)
    if h["reactions_max"]:
        row.addWidget(QLabel(tr("creature.reactions_word")))
    for i in range(h["reactions_max"]):
        key = "react:%d" % i
        if i < h["reactions"]:
            do = lambda k=key: ask(card, tr, k)
        else:
            do = lambda n=h["reactions"] + 1: card.run("set_creature_reactions", cid=card.cid, left=n)
        row.addWidget(card._button(key, FULL if i < h["reactions"] else EMPTY, do, tr("creature.react_tip")))


def ask(card, tr, key):
    """Spend the reaction, or a free attack with one of its attacks."""
    block, at = cv.card(card.win.session, card.cid), card.buttons[key]
    menu = card.react_menu = QMenu(at.window())
    acts = card.react_acts = {"spend": menu.addAction(tr("combat.react.spend"))}
    left = block["head"]["reactions"] - 1
    acts["spend"].triggered.connect(lambda _=False: card.run("set_creature_reactions", cid=card.cid, left=left))
    for i, name, hit, _damage, _tip in cv.attack_buttons(tr, block):
        if hit:
            a = acts[i] = menu.addAction(tr("combat.react.free", name=name))
            a.setToolTip(tr("combat.react.free_tip"))
            a.triggered.connect(lambda _=False, n=i: play.free_attack(card.win, card.host.run, card.cid, n))
    if getattr(card.win, "quiet", False):
        return
    popups.menu(menu, at)
