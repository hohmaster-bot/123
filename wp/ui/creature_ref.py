"""A reference card (package 89A A5): the small card of a thing that lives shortly (a drone, a mine), under the button of its
ability and in the tab "Summons": its numbers of now, each number that is a roll throws; "3 pcs", "-1", the HP of one and
"Put away". No actions, no statuses, no window. refs(host, session, fid) -> the cards of one ability (None = all)."""
from PySide6.QtWidgets import QFrame, QLabel, QPushButton, QSpinBox, QVBoxLayout

from wp.app import creature_view as cv
from wp.ui import components as cp
from wp.ui import creature_play as play
from wp.ui import hover_card as hc
from wp.ui.creature_card import EMPTY, FULL, flow


class ReferenceCard(QFrame):
    def __init__(self, host, block):
        super().__init__()
        self.host, self.win, self.block, self.cid = host, host.win, block, block["head"]["id"]
        self.setObjectName("block")
        self.buttons = {}
        lay = QVBoxLayout(self)
        tr, h = self.win.tr, block["head"]
        box, row = flow()
        name = QLabel(tr("creature.ref_name", name=h["name"], n=h["count"]))
        name.setObjectName("row_label")
        row.addWidget(name)
        row.addWidget(self._button("less", tr("creature.less"), lambda: self.run("creature_count", delta=-1), tr("creature.less_tip")))
        row.addWidget(self._button("away", tr("creature.away"), lambda: self.run("creature_dismiss"), tr("creature.away_tip")))
        lay.addWidget(box)
        if block["notes"]:                         # package 90: whom a drone guards stands here (it was asked and not shown)
            self._words("%s: %s" % (tr("creature.f.notes"), block["notes"]), lay)
        if h["most"] is not None and h["count"] > h["most"]:      # package 89B: warned, never blocked
            self.over = QLabel()
            self.over.setWordWrap(True)
            cp.say(self.over, tr("creature.over_most", n=h["count"], most=h["most"]), cp.WARNING)
            lay.addWidget(self.over)
        if h["hp_max"]:
            box, row = flow()
            row.addWidget(QLabel(tr("resource.hp")))
            self.hp = QSpinBox()
            self.hp.setRange(-play.HP_MAX, h["hp_max"])
            self.hp.setValue(h["hp"])
            self.hp.setToolTip(tr("creature.ref_hp_tip", n=h["hp_max"]))
            self.hp.editingFinished.connect(self._hp)
            row.addWidget(self.hp)
            row.addWidget(QLabel("/ %d" % h["hp_max"]))
            lay.addWidget(box)
        if h["actions_max"]:                       # package 89B: a doll with two actions of its own
            box, row = flow()
            row.addWidget(QLabel(tr("creature.actions_word")))
            for i in range(h["actions_max"]):
                left = i if i < h["actions"] and i == h["actions"] - 1 else i + 1
                row.addWidget(self._button("dot:%d" % i, FULL if i < h["actions"] else EMPTY,
                                           lambda n=left: self.run("set_creature_actions", left=n), tr("creature.dot_tip")))
            lay.addWidget(box)
        self.line = QLabel(cv.SEP.join(x for x in cv.ac_words(tr, block) + [cv.speed_words(tr, block), cv.life_words(tr, h)] if x))
        self.line.setObjectName("muted")
        self.line.setWordWrap(True)
        self.line.setVisible(bool(self.line.text()))
        hc.attach(self.line, cv.ac_tip(tr, block), sides=hc.UNDER)
        lay.addWidget(self.line)
        for d in block["defence"]["other"] + block["attack"]["other"]:
            self._words("%s: %s" % (d[0], d[1]) if d[0] else d[1], lay)
        saves = cv.save_buttons(tr, block)
        if saves:
            box, row = flow()
            for k, word, n in saves:
                row.addWidget(self._button("save:" + k, "%s %s" % (word, n), lambda x=k: play.save(self.win, host.run, self.cid, x),
                                           tr("creature.throw_tip")))
            lay.addWidget(box)
        for i, word, hit, dmg, tip in cv.attack_buttons(tr, block):
            box, row = flow()
            card_hit, card_damage = cv.attack_cards(tr, self.win.session, block, i)
            row.addWidget(QLabel(word))
            row.itemAt(row.count() - 1).widget().setToolTip(tip)
            if hit:
                b_hit = self._button("hit:%d" % i, hit, lambda n=i: play.attack(self.win, host.run, self.cid, n), tip)
                hc.attach(b_hit, card_hit, sides=hc.UNDER)
                row.addWidget(b_hit)
                if h["count"] > 1:
                    row.addWidget(self._button("all:%d" % i, tr("creature.attack_all"), lambda n=i: play.attack(
                        self.win, host.run, self.cid, n, h["count"]), tr("creature.attack_all_tip", n=h["count"])))
            if dmg:
                b_damage = self._button("damage:%d" % i, tr("strike.damage", text=dmg),
                                        lambda n=i: play.damage(self.win, host.run, self.cid, n), tip)
                hc.attach(b_damage, card_damage, sides=hc.UNDER)
                row.addWidget(b_damage)
                if h["count"] > 1:
                    row.addWidget(self._button("damage_all:%d" % i, tr("creature.damage_all", n=h["count"]), lambda n=i: play.damage(
                        self.win, host.run, self.cid, n, h["count"]), tr("creature.damage_all_tip", n=h["count"])))
            if not hit and block["attack"]["attacks"][i]["spends"]:
                row.addWidget(self._button("worked:%d" % i, tr("creature.worked"), lambda n=i: play.worked(self.win, host.run, self.cid, n),
                                           tr("creature.worked_tip")))
            lay.addWidget(box)
        for iid, thing in h["things"]:             # package 89B: the weapon in its hands is the owner's
            self._words(tr("creature.things") + ": " + thing, lay)
        for a in block["abilities"]:
            self._words("%s. %s" % (a["name"], a["text"]) if a["text"] else a["name"], lay)

    def _words(self, text, lay):
        lab = QLabel(text)
        lab.setObjectName("muted")
        lab.setWordWrap(True)
        lay.addWidget(lab)

    def _button(self, key, text, do, tip=""):
        b = QPushButton(text)
        b.setObjectName("small")
        b.setToolTip(tip)
        b.clicked.connect(lambda _=False: do())
        self.buttons[key] = b
        return cp.kind(b, cp.kind_of(key))

    def run(self, command, **params):
        return self.host.run(command, cid=self.cid, **params)

    def _hp(self):
        if self.hp.value() != self.block["head"]["hp"]:
            self.run("set_creature_hp", value=self.hp.value())


def refs(host, session, fid=None):
    return [ReferenceCard(host, b) for b in cv.references(session, fid)]
