"""The buttons beside a weapon that come only when there is something to press (package 94 B.7): reload, both hands, what comes after a hit,
which of several strikes hit; and the row of a last attack that was no weapon of the list. A part of the block of the attacks."""
from PySide6.QtCore import Qt
from PySide6.QtGui import QIntValidator
from PySide6.QtWidgets import QHBoxLayout, QLineEdit

from wp.app import number_cards as nc
from wp.app import roll_read as rr
from wp.app import strikes as st
from wp.i18n import abbreviations as ab
from wp.ui import attack_list as al
from wp.ui import hover_card as hc
from wp.ui import ns_kit as nk
from wp.ui import ns_look as lk
from wp.ui import ns_techniques as nt
from wp.ui import roll_copy as rc
from wp.ui import spell_damage_ui as spd
from wp.ui import weapon_ask

COL, HIT, EXTRA, READ = "col", "hit", "extra", "read"
READ_W = 58                            # px at 100 %: "Hit" / "Missed" beside the number of the throw
MOST_AC = 999                          # the field (UI, not a rule)


class AfterStrike:
    """Needs of the block: _tr, session, moment, run, win, lay, scaled, widgets, _size."""

    # ------------------------------------------------------------ the number of the throw (package 95R B4, C2)
    def ac_field(self):
        """"Enemy AC" in the head of the block: only while the own throws are read; empty = the player says it himself."""
        f = self.enemy = QLineEdit()
        f.setProperty("ns", "field")
        f.setValidator(QIntValidator(0, MOST_AC, f))
        f.setAlignment(Qt.AlignRight)
        f.textEdited.connect(lambda text: rr.set_ac(self.session, int(text) if text.strip().isdigit() else None))
        f.editingFinished.connect(self._ac_said)
        f.hide()
        return f

    def _ac_said(self):
        if self.session is not None and self.session.character is not None:
            self.show_rows(self._tr, self.session)
            self.changed()

    def show_ac(self):
        on = rr.on(self.session)
        self.enemy.setVisible(on)
        if not on:
            return
        ac = rr.of(self.session).ac
        self.enemy.setPlaceholderText(ab.shown(self._tr("roll_read.ac")))
        self.enemy.setToolTip(ab.shown(self._tr("roll_read.ac_tip")))
        text = "" if ac is None else str(ac)
        if self.enemy.text() != text:
            self.enemy.setText(text)

    def ac_width(self):
        """What the field takes of the head (0 = it is not there)."""
        if self.enemy.isHidden():
            return 0
        w = self.enemy.fontMetrics().horizontalAdvance(self.enemy.placeholderText()) + 2 * nk.px(self.scaled, "pad_x")
        self.enemy.setFixedWidth(w)
        return w + self.head.spacing()

    def read_mark(self, rid, crit=None):
        """The number of the last throw of this weapon stands before its crit; {key: button} "Hit" / "Missed" while nobody has said it."""
        key, tr, out = (rr.ATTACK, rid), self._tr, {}
        m = rr.mark(self.session, key)
        if m is None:
            return out
        if crit is not None:
            crit.parts.insert(0, (rr.short(tr, m), True))
            crit.brief = "/".join(str(s.total) for s in m.strikes)
            crit.setToolTip(rr.text_of(tr, m))
            crit.update()
        if rr.asks(self.session, m):
            for hit in (rr.HIT, rr.MISSED):
                b = out["read:" + hit] = nk.Button(tr("roll_read." + hit), "small")
                b.setToolTip(tr("roll_read.%s_tip" % hit))
                b.clicked.connect(lambda _=False, h=hit: self._said_hit(key, h))
        return out

    def _said_hit(self, key, hit):
        m = rr.say_hit(self.session, key, hit)
        if m is not None and m.lid:
            self.session.note_line(m.lid, self._tr("roll_read.said", name=m.name, sum=rr.text_of(self._tr, m)))
        self.win.character_changed()

    def _extras(self, r, off, rid):
        """Small buttons in the row of their weapon, only when there is something to press."""
        tr, out = self._tr, {}
        small = lambda w: nk.paint(w, "ns", "small")
        if r["reload"] and self.session.character.in_combat:
            out["reload"] = small(weapon_ask.reload_button(tr, self.run, r))
        if r["twf"] is not None and not off:
            b = out["twf"] = nk.Button(tr("ns.both"), "small", look=lk.LAMP)
            b.setCheckable(True)
            b.setChecked(r["twf"])
            b.setToolTip("\n".join(x for x in (al.pair_words(tr, r), tr("attack.twf_tip")) if x))
            b.clicked.connect(lambda on: self.run("set_twf", rid=rid, on=bool(on)))
        if self.moment is not None and not off and self.moment.record in (rid, "") and self.moment.kind in ("attack", "maneuver") \
                and (self.moment.kind == "maneuver" or self.moment.oid == rid):
            out.update(self._after())
        return out

    def _after(self):
        """The buttons under the last attack: what comes after a hit, and which of several strikes hit."""
        tr, session, moment, out = self._tr, self.session, self.moment, {}
        for a in st.after_buttons(session, moment):
            b = out["after:" + a["aid"]] = nk.Button(a["name"], "small")
            b.setEnabled(not a["done"])
            b.setToolTip(a["name"] + "\n" + tr("after.done" if a["done"] else "after.tip"))
            b.clicked.connect(lambda _=False, x=a: rc.after_press(self.win, self.run, moment, x))
        if len(moment.hits) > 1:
            missed = st.state(session, moment)["missed"]
            n = len(moment.hits)
            b = out["hits"] = nk.Button(tr("ns.hits", n=n - len(missed), of=n), "small", look=lk.OPEN)
            b.setToolTip(tr("strike.hits_tip"))
            b.clicked.connect(lambda _=False: nt.hits_card(self, moment, b))
        return out

    def _other_moment(self):
        """The last attack was no weapon of the list (a spell, an ability): its name and its damage in a row of its own."""
        tr, moment = self._tr, self.moment
        line = QHBoxLayout()
        line.setSpacing(nk.px(self.scaled, "between_x"))
        name = self._size(nk.Elided(moment.name, "title", Qt.ElideMiddle), COL)
        said = st.named(tr, moment, st.button_text(tr, self.session, moment))
        b = self._size(nk.Button(said, "b", "primary"), COL)
        hc.attach(b, nc.of_moment(tr, self.session, moment), sides=hc.UNDER)
        b.clicked.connect(lambda _=False: rc.throw_damage(self.win, self.run, moment))
        m = rr.mark(self.session, (rr.ATTACK, moment.oid))
        number = nk.label("" if m is None else "/".join(str(s.total) for s in m.strikes))
        number.setToolTip("" if m is None else rr.text_of(tr, m))
        for w in (name, self._size(number, HIT), b):
            line.addWidget(w)
        more = dict(self.read_mark(moment.oid), **spd.others(self.win, self.run, moment), **self._after())
        for w in more.values():
            line.addWidget(self._size(nk.paint(w, "ns", "small"), READ if w.text() in (tr("roll_read.hit"), tr("roll_read.miss")) else EXTRA))
        line.addStretch(1)
        self.lay.addLayout(line)
        self.widgets[("strip", "")] = dict({"title": name, "damage": b}, **more)
