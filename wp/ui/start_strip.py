"""The strip "A battle starts: use, if you can" (package 83 D3): at the top of the reminders block, in Lite else at the
top of the "Fight" panel. Stances, class abilities and special attacks ticked "show at the start of combat" and the
reminders of the start of combat; a pressed button stays marked. No window; it goes away by itself."""
from PySide6.QtWidgets import QFrame, QHBoxLayout, QLabel, QPushButton, QVBoxLayout, QWidget

from wp.app import attack_rows as ar
from wp.app import special_rows as sr
from wp.model import stance_price as stp
from wp.model import start_strip as sst
from wp.theme import qss
from wp.ui import components as cp
from wp.ui import roll_copy as rc
from wp.ui import run_action as act
from wp.ui import stance_pick
from wp.ui.flow_layout import FlowLayout

USED = "\u2713 "                     # the mark of a pressed button (colour is never the only sign)
CROSS = "\u2715"


class StartStrip(QFrame):
    def __init__(self, block):
        super().__init__()
        self.block = block
        self.setObjectName("start_strip")
        self.setFrameShape(QFrame.StyledPanel)
        lay = QVBoxLayout(self)
        head = QHBoxLayout()
        self.title = QLabel()
        self.title.setWordWrap(True)
        self.title.setObjectName("value")
        head.addWidget(self.title, 1)
        self.cross = QPushButton(CROSS)
        self.cross.setObjectName("small")
        side = qss.load_shell()["min_target"]
        self.cross.setMinimumSize(side, side)
        self.cross.clicked.connect(lambda _=False: self.block.run("close_start_strip"))
        head.addWidget(self.cross)
        lay.addLayout(head)
        holder = QWidget()
        self.flow = FlowLayout(holder)
        self.flow.setContentsMargins(0, 0, 0, 0)
        lay.addWidget(holder)
        self.notes = QVBoxLayout()
        lay.addLayout(self.notes)
        self.buttons = {}
        self.hide()

    def _button(self, key, text, press, used=False, tip="", on=True):
        b = QPushButton((USED if used else "") + text)
        b.setObjectName("small")
        b.setToolTip(tip)
        b.setEnabled(on)
        b.clicked.connect(lambda _=False: press())
        self.flow.addWidget(b)
        self.buttons[key] = b
        return b

    def _clear(self):
        for lay in (self.flow, self.notes):
            while lay.count():
                item = lay.takeAt(0)
                w = item.widget()
                if w is not None:
                    w.hide()
                    w.setParent(None)
                    w.deleteLater()
        self.buttons = {}

    def fill(self, tr, session):
        """Built anew from the character of now; True while there is something to show."""
        ch = session.character
        self._clear()
        if not sst.offered(ch):
            self.hide()
            return False
        self.title.setText(tr("start_strip.title"))
        self.cross.setToolTip(tr("start_strip.close"))
        self._stances(tr, ch)
        self._abilities(tr, session, ch)
        self._specials(tr, ch)
        self._notes(tr, session, ch)
        self.show()
        return True

    def _stances(self, tr, ch):
        for f in sst.stances(ch):
            price = stance_pick.price_words(tr, stp.options(ch, f))
            text = (f.title or f.fid) + (" (%s)" % price if price else "")
            fid = None if f.fid == ch.active_stance else f.fid
            self._button("stance:" + f.fid, text, lambda v=fid: stance_pick.take(self.block.win, self.block.run, v),
                         used=f.fid == ch.active_stance, tip=f.text)

    def _abilities(self, tr, session, ch):
        actives = {}
        for fid, aid, name, text, hover in session.reminders_view().get("actives", ()):
            actives.setdefault(fid, []).append((aid, name, text, hover))
        for f in sst.abilities(ch):
            title = f.title or f.fid
            for aid, name, text, hover in actives.get(f.fid, ()):
                key = "active:%s:%s" % (f.fid, aid)
                self._button(key, name, lambda f_=f.fid, a=aid, h=hover, n=name, k=key: self._active(f_, a, h, n, k),
                             used=key in ch.start_used, tip=text, on=not hover.get("refused"))
            if f.fid not in actives:
                key = "ability:" + f.fid
                self._button(key, title, lambda k=key: self.block.run("mark_start", key=k), used=key in ch.start_used,
                             tip=f.text)

    def _active(self, fid, aid, hover, name, key):
        r, text = act.use_active(self.block.win, self.block.run, fid, aid, hover, name)
        if text:
            cp.say(self.block.message, text, cp.SUCCESS)
            self.block.message.setVisible(True)
            self.block.win.messages.append(text)
        if r is not None and r.ok:
            self.block.run("mark_start", key=key)
        return r

    def _specials(self, tr, ch):
        for m, view in sst.specials(ch):
            row = ar.maneuver_row(ch, view)
            price = sr.price_text(tr, row)
            tip = "\n".join(x for x in (m.description, sr.reason_text(tr, row)) if x)
            self._button("special:" + m.mid, m.name + (" (%s)" % price if price else ""),
                         lambda k=m.mid: rc.copy_maneuver(self.block.win, k), tip=tip, on=row["available"])

    def _notes(self, tr, session, ch):
        for n in sst.notes(ch):
            row = QWidget()
            line = QHBoxLayout(row)
            line.setContentsMargins(0, 0, 0, 0)
            label = QLabel(tr(n.text, amount=n.amount, target=n.target, name=n.target, ended=""))
            label.setWordWrap(True)
            line.addWidget(label, 1)
            done = QPushButton(tr("trigger.handled"))
            done.setObjectName("small")
            done.clicked.connect(lambda _=False, i=n.nid: self.block.run("set_trigger_handled", nid=i, handled=True))
            line.addWidget(done)
            if n.action:
                go = QPushButton(tr("start_strip.do"))
                go.setObjectName("small")
                go.clicked.connect(lambda _=False, i=n.nid: self.block.run("run_trigger_action", nid=i))
                line.addWidget(go)
            self.notes.addWidget(row)
