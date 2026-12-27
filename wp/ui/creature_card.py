"""The card of a creature (package 89A A2; the drawing the owner saw): the picture, the name, "HP 13 / 21 - AC 16 - actions: 3",
the tabs Defence / Attack / Skills / Abilities, its statuses. One widget for the main place, a window of its own and Lite
(small = the picture on the left, three tabs on the right). host = who runs the commands: .win, .run(command, **params).
Every number that is a roll is a button that throws (wp/ui/creature_play.py)."""
from PySide6.QtCore import Qt
from PySide6.QtGui import QPixmap
from PySide6.QtWidgets import (QBoxLayout, QFrame, QGridLayout, QHBoxLayout, QLabel, QMenu, QPushButton, QSpinBox, QVBoxLayout,
                               QWidget)

from wp.app import creature_view as cv
from wp.i18n import numbers as num
from wp.ui import components as cp
from wp.ui import creature_play as play
from wp.ui import hover_card as hc
from wp.ui.flow_layout import FlowLayout, flow_policy
from wp.ui.tube import FLAT, THIN, Tube

TABS = ("defence", "attack", "skills", "abilities")
SMALL_TABS = ("defence", "attack", "skills")           # the abilities stand under the skills there
PICTURE, PICTURE_SMALL, PICTURE_LARGE = 72, 56, 112    # px at 100 %
BAR_W, BAR_H = 220, 10
HEAD_W, GRID_W = 440, 420              # px at 100 %: the grid of the AC;                          # the head of the large card
FULL, EMPTY = "\u25cf", "\u25cb"
SIDE = 3                               # the grid of the AC
LARGE, SMALL, PLAIN = "large", "small", ""


def picture_label(session, block, size):
    """The picture, or the letters of the name in a frame."""
    lab = QLabel()
    lab.setFixedSize(size, size)
    lab.setAlignment(Qt.AlignCenter)
    path = cv.picture(session, block)
    pix = QPixmap(path) if path else QPixmap()
    if pix.isNull():
        lab.setObjectName("portrait")
        lab.setText(cv.letters(block["head"]["name"]))
    else:
        lab.setPixmap(pix.scaled(size, size, Qt.KeepAspectRatio, Qt.SmoothTransformation))
    return lab


def bar(win, h, width=BAR_W, height=BAR_H):
    """The thin HP bar with the colours of the theme."""
    scale = float(win.session.setting("ui_scale"))
    t = Tube("hp", "hp")
    t.set_look(FLAT, THIN if width >= BAR_W else "big", win.tokens, int(width * scale), int(height * scale))
    t.set_values(h["hp"], h["hp_max"], h["temp_hp"])
    return t


def flow():
    box = QWidget()
    lay = FlowLayout(box)
    flow_policy(box)
    return box, lay


class CreatureCard(QFrame):
    def __init__(self, host, cid, size=PLAIN):
        super().__init__()
        self.host, self.win, self.session, self.cid, self.size_ = host, host.win, host.win.session, cid, size
        self.setObjectName("block")
        self.tab, self.amount_was = "attack", 0
        self.small = size == SMALL
        self.root = QBoxLayout(QBoxLayout.LeftToRight if self.small else QBoxLayout.TopToBottom, self)
        self.body = None
        self.buttons = {}
        self.refresh()

    def tr_(self, key, **params):
        return self.win.tr(key, **params)

    def run(self, command, **params):
        return self.host.run(command, **params)

    def data(self):
        return cv.card(self.session, self.cid)

    # ------------------------------------------------------------ drawing
    def refresh(self, *_):
        """Drawn anew from the view; the open tab and the typed amount stay."""
        if self.body is not None:
            self.amount_was = self.amount.value() if self.amount is not None else 0
            cp.drop_focus(self)
            self.body.hide()
            self.root.removeWidget(self.body)
            self.body.setParent(None)
            self.body.deleteLater()
        self.buttons, self.amount = {}, None
        self.body = QWidget()
        self.root.addWidget(self.body)
        b = self.data()
        if b is None:                          # taken away meanwhile
            QVBoxLayout(self.body).addWidget(QLabel(self.tr_("creature.gone")))
            return
        out = QVBoxLayout(self.body)
        out.setContentsMargins(0, 0, 0, 0)
        lay = QBoxLayout(QBoxLayout.LeftToRight if self.size_ else QBoxLayout.TopToBottom)
        out.addLayout(lay, 1)
        head = self._head(b)
        if self.size_ == LARGE:                # the head on the left, the tabs on the right: the whole width is used
            head.setFixedWidth(int(HEAD_W * float(self.session.setting("ui_scale"))))
        lay.addWidget(head, 0, Qt.AlignTop)
        lay.addWidget(self._tabs(b), 1)
        if not self.small:
            out.addWidget(self._foot(b))

    def _button(self, key, text, do, tip="", kind=None):
        b = QPushButton(text)
        b.setObjectName("small")
        if kind is not None:
            cp.kind(b, kind)
        else:
            cp.kind(b, cp.kind_of(key))
        b.setToolTip(tip)
        b.clicked.connect(lambda _=False: do())
        self.buttons[key] = b
        return b

    def _head(self, b):
        h, box = b["head"], QWidget()
        lay = QBoxLayout(QBoxLayout.TopToBottom if self.small else QBoxLayout.LeftToRight, box)
        lay.setContentsMargins(0, 0, 0, 0)
        size = {SMALL: PICTURE_SMALL, LARGE: PICTURE_LARGE}.get(self.size_, PICTURE)
        self.picture = picture_label(self.session, b, int(size * float(self.session.setting("ui_scale"))))
        self.picture.setToolTip(self.tr_("creature.picture_tip"))
        self.picture.setCursor(Qt.PointingHandCursor)
        self.picture.mouseReleaseEvent = lambda _e: play.pick_picture(self.win, self.run, self.cid)
        lay.addWidget(self.picture, 0, Qt.AlignTop)
        words = QVBoxLayout()
        lay.addLayout(words, 1)
        self.name = QLabel(h["name"])
        self.name.setObjectName("big" if self.size_ == LARGE else "block_title")
        self.name.setWordWrap(True)
        words.addWidget(self.name)
        self.line = QLabel(cv.SEP.join(x for x in [cv.hp_words(self.tr_, h)] + cv.ac_words(self.tr_, b) + [cv.life_words(self.tr_, h)] if x))
        self.line.setObjectName("danger" if h["down"] else "muted")
        hc.attach(self.line, cv.ac_tip(self.tr_, b), sides=hc.UNDER)
        self.line.setWordWrap(True)
        words.addWidget(self.line)
        self.bar = bar(self.win, h, BAR_W if not self.small else BAR_W // 2)
        self.bar.setToolTip(self.tr_("creature.bar_tip"))
        self.bar.clicked.connect(lambda _r="": play.set_hp(self.win, self.run, self.cid))
        words.addWidget(self.bar, 0, Qt.AlignLeft)
        if h["bond"]:                          # package 88 C2
            lab = QLabel(self.tr_("bond.card", name=h["bond"]))
            lab.setObjectName("muted")
            lab.setToolTip(self.tr_("bond.tip"))
            lab.setWordWrap(True)
            words.addWidget(lab)
        if h["balance_max"]:
            lab = QLabel("%s %d / %d" % (self.tr_("resource.balance"), h["balance"], h["balance_max"]))
            lab.setObjectName("muted")
            words.addWidget(lab)
        words.addWidget(self._hp_row())
        words.addWidget(self._actions(h))
        words.addWidget(self._statuses(b))
        return box

    def _hp_row(self):
        box, row = flow()
        self.amount = QSpinBox()
        self.amount.setRange(0, play.HP_MAX)
        self.amount.setValue(self.amount_was)
        self.amount.setToolTip(self.tr_("creature.amount_tip"))
        row.addWidget(self.amount)
        for key, command in (("damage", "creature_damage"), ("heal", "creature_heal")):
            row.addWidget(self._button("hp_" + key, self.tr_("creature." + key), lambda c=command: self._hp(c),
                                       kind=cp.PRIMARY if key == "damage" else ""))
        return box

    def _hp(self, command):
        n = self.amount.value()
        if not n:
            return None
        self.amount.setValue(0)
        return self.run(command, cid=self.cid, amount=n)

    def _actions(self, h):
        """Its own actions as dots (a press on a dot = so many are left), its row of attacks."""
        box, row = flow()
        if not h["actions_max"]:
            lab = QLabel(self.tr_("creature.owner_actions"))
            lab.setObjectName("muted")
            row.addWidget(lab)
        else:
            row.addWidget(QLabel(self.tr_("creature.actions_word")))
            for i in range(h["actions_max"]):
                left = i if i < h["actions"] and i == h["actions"] - 1 else i + 1
                row.addWidget(self._button("dot:%d" % i, FULL if i < h["actions"] else EMPTY,
                                           lambda n=left: self.run("set_creature_actions", cid=self.cid, left=n),
                                           self.tr_("creature.dot_tip"), kind=cp.SEGMENT))
        if h["attacks_made"]:
            row.addWidget(self._button("row", self.tr_("creature.row", n=h["attacks_made"], penalty=h["penalty"]),
                                       lambda: self.run("set_creature_row", cid=self.cid, count=0), self.tr_("creature.row_tip")))
        return box

    def _statuses(self, b):
        box, row = flow()
        for s in b["statuses"]:
            text = s["name"] + s["mark"] + ("" if s["rounds"] is None else " \u00b7 %d" % s["rounds"])
            btn = self._button("status:" + s["id"], text if s["active"] else self.tr_("creature.status_off", name=text),
                               lambda x=s: self.status_menu(x), s["note"], kind=cp.SEGMENT)
            row.addWidget(btn)
        row.addWidget(self._button("status_add", self.tr_("creature.status_add"), self.add_status))
        return box

    def status_menu(self, s):
        menu, tr = QMenu(self), self.tr_
        rows = [("creature.status_rounds", lambda: self._rounds(s))] if s["rounds"] is not None else []
        rows += [("creature.status_end", lambda: self.run("creature_end_status", cid=self.cid, sid=s["id"]))] if s["active"] else [
            ("creature.status_start", lambda: self.run("creature_start_status", cid=self.cid, sid=s["id"]))]
        rows += [("creature.status_drop", lambda: self.run("creature_drop_status", cid=self.cid, sid=s["id"]))]
        self.menu, self.menu_acts = menu, {}
        for key, do in rows:
            a = self.menu_acts[key] = menu.addAction(tr(key))
            a.triggered.connect(lambda _=False, f=do: f())
        if not self.win.quiet:
            b = self.buttons["status:" + s["id"]]
            menu.popup(b.mapToGlobal(b.rect().bottomLeft()))
        return menu

    def _rounds(self, s):
        n = self.win.ask_int(s["name"], self.tr_("creature.ask_rounds"), s["rounds"])
        return None if n is None else self.run("creature_status_rounds", cid=self.cid, sid=s["id"], rounds=n)

    def add_status(self):
        from wp.ui.status_add import open_status_add
        return open_status_add(self.win, cid=self.cid)

    # ------------------------------------------------------------ the tabs
    def _tabs(self, b):
        box = QWidget()
        lay = QVBoxLayout(box)
        lay.setContentsMargins(0, 0, 0, 0)
        bar_, row = flow()
        names = SMALL_TABS if self.small else TABS
        self.tab = self.tab if self.tab in names else names[0]
        for t in names:
            btn = self._button("tab:" + t, self.tr_("creature.tab." + t), lambda k=t: self.show_tab(k), kind=cp.SEGMENT)
            btn.setCheckable(True)
            btn.setChecked(t == self.tab)
            row.addWidget(btn)
        lay.addWidget(bar_)
        page = QWidget()
        inner = QVBoxLayout(page)
        inner.setContentsMargins(0, 0, 0, 0)
        getattr(self, "_" + self.tab)(b, inner)
        if self.small and self.tab == "skills":
            self._abilities(b, inner)
        inner.addStretch(1)
        lay.addWidget(page, 1)
        return box

    def show_tab(self, tab):
        self.tab = tab
        self.refresh()

    def _note(self, lay, text, name="muted"):
        if not text:
            return None
        lab = QLabel(text)
        lab.setObjectName(name)
        lab.setWordWrap(True)
        lab.setTextInteractionFlags(Qt.TextSelectableByMouse)
        lay.addWidget(lab)
        return lab

    def _defence(self, b, lay):
        d, tr = b["defence"], self.tr_
        sides = QWidget()
        sides.setMaximumWidth(int(GRID_W * float(self.session.setting("ui_scale"))))
        grid = QGridLayout(sides)
        grid.setContentsMargins(0, 0, 0, 0)
        self.cells = {}
        for n in range(SIDE * SIDE):
            cell = str(n + 1)
            own = cell in d["ac_cells"]
            box = QFrame()
            box.setObjectName("cell")
            col = QVBoxLayout(box)
            col.setContentsMargins(0, 0, 0, 0)
            word = QLabel(tr("ac_cell." + cell) if own else tr("creature.f.ac"))
            word.setObjectName("muted")
            lab = self.cells[cell] = QLabel(num.plain(d["ac_cells"][cell]) if own and d["ac_cells"][cell] is not None else "\u2014")
            lab.setObjectName("row_label")
            for x in (word, lab):
                x.setAlignment(Qt.AlignCenter)
                col.addWidget(x)
            lab.setVisible(own)
            hc.attach(box, cv.side_tip(tr, b, cell) if own else None, sides)
            grid.addWidget(box, n // SIDE, n % SIDE)
        lay.addWidget(sides)
        more = cv.ac_words(tr, b)[1:] + ([tr("creature.cmd", n=d["cmd"])] if d["cmd"] is not None else [])
        said = self.ac_line = self._note(lay, cv.SEP.join(more), "row_label")
        if said is not None:
            hc.attach(said, cv.ac_tip(tr, b), sides=hc.UNDER)
        box, row = flow()
        for key, name, n in cv.save_buttons(tr, b):
            row.addWidget(self._button("save:" + key, "%s %s" % (name, n), lambda k=key: play.save(self.win, self.run, self.cid, k),
                                       tr("creature.throw_tip")))
        lay.addWidget(box)
        self._note(lay, cv.held_words(tr, b), "row_label")
        for name, value in d["other"]:
            self._note(lay, "%s: %s" % (name, value) if name else value)

    def _attack(self, b, lay):
        tr = self.tr_
        for i, name, hit, dmg, tip in cv.attack_buttons(tr, b):
            box, row = flow()
            lab = QLabel(name)
            lab.setObjectName("row_label")
            lab.setToolTip(tip)
            row.addWidget(lab)
            card_hit, card_damage = cv.attack_cards(tr, self.session, b, i)
            if hit:
                b_hit = self._button("hit:%d" % i, hit, lambda n=i: play.attack(self.win, self.run, self.cid, n), tip, kind=cp.PRIMARY)
                hc.attach(b_hit, card_hit, sides=hc.UNDER)
                row.addWidget(b_hit)
            if dmg:
                b_damage = self._button("damage:%d" % i, tr("strike.damage", text=dmg),
                                        lambda n=i: play.damage(self.win, self.run, self.cid, n), tr("creature.throw_tip"))
                hc.attach(b_damage, card_damage, sides=hc.UNDER)
                row.addWidget(b_damage)
            if b["attack"]["attacks"][i]["spends"] and not hit:
                row.addWidget(self._button("worked:%d" % i, tr("creature.worked"), lambda n=i: play.worked(self.win, self.run, self.cid, n),
                                           tr("creature.worked_tip")))
            lay.addWidget(box)
            if not hit and not dmg:
                self._note(lay, tip)
        if b["head"]["presses"]:               # package 89B: the buttons of the owner's mode
            self._note(lay, tr("creature.presses"))
            box, row = flow()
            for p in b["head"]["presses"]:
                row.addWidget(self._button("press:%s/%s" % (p["fid"], p["aid"]), cv.press_words(p),
                                           lambda x=p: play.press(self.win, self.run, self.cid, x), p["text"]))
            lay.addWidget(box)
        if not b["attack"]["attacks"]:
            self._note(lay, tr("creature.no_attacks"))
        if b["attack"]["cmb"] is not None:
            box, row = flow()
            row.addWidget(self._button("cmb", "%s %s" % (tr("creature.cmb"), num.signed(b["attack"]["cmb"])),
                                       lambda: play.cmb(self.win, self.run, self.cid), tr("creature.throw_tip")))
            lay.addWidget(box)
        self._note(lay, cv.speed_words(tr, b))
        for name, value in b["attack"]["other"]:
            self._note(lay, "%s: %s" % (name, value) if name else value)

    def _skills(self, b, lay):
        box, row = flow()
        for i, (name, n) in enumerate(b["skills"]):
            row.addWidget(self._button("skill:%d" % i, "%s %s" % (name, num.signed(n)), lambda k=i: play.skill(self.win, self.run, self.cid, k),
                                       self.tr_("creature.throw_tip")))
        lay.addWidget(box)
        if not b["skills"]:
            self._note(lay, self.tr_("creature.no_skills"))

    def _abilities(self, b, lay):
        for a in b["abilities"]:
            self._note(lay, a["name"], "row_label")
            self._note(lay, a["text"])
            if a["charges"] is not None:
                have, most = a["charges"]
                box, row = flow()
                use = self._button("use:" + a["id"], self.tr_("creature.use", n=have, most=most), lambda x=a: self.run(
                    "creature_charge", cid=self.cid, fid=x["id"], value=x["charges"][0] - 1))
                use.setEnabled(have > 0)
                row.addWidget(use)
                row.addWidget(self._button("give:" + a["id"], self.tr_("creature.charges_back"), lambda x=a: self.run(
                    "creature_charge", cid=self.cid, fid=x["id"], value=x["charges"][1])))
                lay.addWidget(box)
        if b["head"]["gear"] or b["head"]["things"]:
            self._things(b, lay)
        if b["companion"] is not None:
            things = "" if b["head"]["gear"] else ", ".join(name for _i, name, on in b["companion"]["inventory"] if on)
            self._note(lay, self.tr_("creature.wears", things=things) if things else "")
            self._note(lay, b["companion"]["proficiency"])
        if not b["abilities"] and not self.small:
            self._note(lay, self.tr_("creature.no_abilities"))
        self._note(lay, b["notes"])

    def _things(self, b, lay):
        """What the owner gave it (package 89B): a press takes a thing back."""
        box, row = flow()
        lab = QLabel(self.tr_("creature.things"))
        lab.setObjectName("row_label")
        row.addWidget(lab)
        for iid, name in b["head"]["things"]:
            row.addWidget(self._button("take:" + iid, self.tr_("creature.take", name=name), lambda i=iid: self.run(
                "creature_take", cid=self.cid, iid=i), self.tr_("creature.take_tip")))
        if b["head"]["gear"]:
            row.addWidget(self._button("give_thing", self.tr_("creature.give"), lambda: play.give(self.win, self.run, self.cid)))
        lay.addWidget(box)

    # ------------------------------------------------------------ the buttons under it
    def _foot(self, b):
        h, tr = b["head"], self.tr_
        box, row = flow()
        row.addWidget(self._button("edit", tr("creature.edit"), self.edit))
        row.addWidget(self._button("template", tr("creature.template"), self.save_template, tr("creature.template_tip")))
        row.addWidget(self._button("switch", tr("creature.switch_off" if h["active"] else "creature.switch_on"),
                                   lambda: self.run("creature_toggle_active", cid=self.cid)))
        if self.size_ == LARGE:
            row.addWidget(self._button("apart", tr("creature.apart"), self.apart))
        if h["changed"]:
            row.addWidget(self._button("follow", tr("creature.follow"), lambda: self.run("creature_follow", cid=self.cid),
                                       tr("creature.follow_tip", names=", ".join(tr("creature.f." + n) for n in h["changed"]))))
        if self.session.editor_mode:
            row.addWidget(self._button("remove", tr("creature.remove"), self.remove))
        return box

    def edit(self):
        from wp.ui.creature_form import open_creature_form
        return open_creature_form(self.win, self.run, self.cid)

    def save_template(self):
        r = self.session.save_as_template(self.cid)
        if r.ok:
            self.win.status(self.tr_("creature.template_saved", name=self.data()["head"]["name"]))
        else:
            self.win.refusal(r)
        return r

    def apart(self):
        from wp.ui.creature_strip import open_creature
        return open_creature(self.win, self.cid)

    def remove(self):
        if not self.win.ask(self.tr_("creature.remove_ask", name=self.data()["head"]["name"])):
            return None
        return self.run("remove_creature", cid=self.cid)
