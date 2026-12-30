"""The exchanges of the downtime (package 87A R, [OWNER 2026-12-24]: "one clear button"): every exchange is one row with a
big button that says what it takes and gives ("1 attention -> OT -4"); a press = exactly 1. Behind it in the SAME row, in small
words (under it only where the width is not enough, package 87B), where the number comes from, and the number of now. What cannot be done is grey with the reason in the row. An
attention row has its own small "Improve the course". The rows wrap, so nothing is cut off at any width. One class for
the tabs "Downtime", "Injuries", "Base" and "Training"; the list is wp/app/data/downtime.json, the numbers a dry run of
the commands (wp/app/actions.py)."""
from PySide6.QtWidgets import QComboBox, QLabel, QPushButton, QVBoxLayout, QWidget

from wp.app import actions, injury_words
from wp.ui import components as cp
from wp.ui import popups
from wp.ui.action_table import reason, run_command
from wp.ui.flow_layout import FlowLayout, flow_policy

GROUPS = ("attention", "comfort", "cycle")
TENTHS = 10.0                          # base points are kept in tenths (training.md)
SEEN_LETTERS = 14                      # of the closed list of the injuries (UI)


def tenths(n):
    return ("%g" % (n / TENTHS)).replace(".", ",")


def signed_course(tr, n):
    return " + " + tr("downtime.why.course", n=n) if n else ""


def why_text(tr, act, p):
    """"3 Strength + 1 course"; "2 least (Strength +1) + 1 course"."""
    if p is None:
        return tr("downtime.why." + act["id"])
    stat, mod = tr("stat." + p["stat"]), "%+d" % p["mod"]
    course = signed_course(tr, p["course"])
    if not p["inside"]:
        head = tr("downtime.why.least", n=p["least"], stat=stat, mod=mod) if p["least"] else "%d %s" % (p["mod"], stat)
        return head + course
    body = "%d %s%s" % (p["mod"], stat, course)
    if act["exchange"] == "base":
        if p["least"]:
            return tr("downtime.why.base_least", n=tenths(p["tenths"]), body=body)
        return tr("downtime.why.base", n=tenths(p["per"]), body=body)
    comfort = ("%g" % p["comfort"]).replace(".", ",")
    if p["least"]:
        return tr("downtime.why.training_least", comfort=comfort, rate=p["rate"], body=body)
    return tr("downtime.why.training", comfort=comfort, rate=p["rate"], body=body, divisor=p["divisor"])


class ActionRows(QWidget):
    def __init__(self, page, where):
        super().__init__()
        self.page, self.where, self.injury = page, where, ""
        self.box = QVBoxLayout(self)
        self.box.setContentsMargins(0, 0, 0, 0)
        self.keys, self.buttons, self.courses, self.texts, self.share, self.to = [], {}, {}, {}, None, None

    def _clear(self):
        cp.drop_focus(self)
        while self.box.count():
            item = self.box.takeAt(0)
            w = item.widget()
            if w is not None:
                w.hide()
                w.setParent(None)
                w.deleteLater()

    def run(self, command, params):
        return run_command(self.page, command, params)

    # ------------------------------------------------------------ show
    def show_data(self, tr, s):
        self._clear()
        self.keys, self.buttons, self.courses, self.texts, self.share, self.to = [], {}, {}, {}, None, None
        if s.character is None:
            return
        found = actions.of(self.where)
        for group in GROUPS:
            rows = [a for a in found if a["group"] == group]
            if not rows:
                continue
            title = QLabel(tr("downtime.group." + group))
            title.setObjectName("block_title")
            self.box.addWidget(title)
            if group == "attention":
                self._top(tr, s)
            for act in rows:
                self._row(tr, s, act)

    def _note(self, text, name="muted"):
        lab = QLabel(text)
        lab.setObjectName(name)
        lab.setWordWrap(True)
        self.box.addWidget(lab)
        return lab

    def _top(self, tr, s):
        """The courses bought before each exchange had its own, and what is missing for one more course."""
        left = s.character.attention_course
        if left:
            holder, line = self._line()
            label = QLabel(tr("downtime.free_courses", n=left))
            self.to = popups.Combo()
            self.to.setSizeAdjustPolicy(QComboBox.AdjustToMinimumContentsLengthWithIcon)
            self.to.setMinimumContentsLength(SEEN_LETTERS)
            for x in self.exchanges():
                self.to.addItem(tr("exchange." + x), x)
            self.share = QPushButton(tr("downtime.share"))
            self.share.setToolTip(tr("downtime.share_tip"))
            self.share.clicked.connect(lambda _=False: self.run("share_attention_course",
                                                                {"exchange": self.to.currentData(), "n": 1}))
            for w in (label, self.to, self.share):
                line.addWidget(w)
            self.box.addWidget(holder)
        price, short = actions.course_price(s)
        if short:
            self._note(tr("downtime.course_short", price=price, n=short))

    @staticmethod
    def exchanges():
        return tuple(a["exchange"] for a in actions.ACTIONS if a.get("exchange"))

    def _line(self):
        holder = QWidget()
        line = FlowLayout(holder)
        flow_policy(holder)
        return holder, line

    def _injuries(self, tr, s):
        box = popups.Combo()
        box.setSizeAdjustPolicy(QComboBox.AdjustToMinimumContentsLengthWithIcon)
        box.setMinimumContentsLength(SEEN_LETTERS)
        for j in s.character.injuries:
            box.addItem(tr("downtime.injury", name=injury_words.shown(tr, j.name) or j.jid, n=j.heal_rating), j.jid)
        at = max(0, box.findData(self.injury))
        box.setCurrentIndex(at)
        self.injury = box.currentData() or ""
        box.activated.connect(lambda _=0: self._pick(box.currentData()))
        box.setVisible(box.count() > 0)
        return box

    def _pick(self, jid):
        self.injury = jid

    def _row(self, tr, s, act):
        aid, ch = act["id"], s.character
        holder, line = self._line()
        choice = self._injuries(tr, s) if act.get("exchange") == "heal" else None
        no = actions.refusal(s, act, injury=self.injury) if choice is not None else actions.refusal(s, act)
        why = reason(tr, self.page.block.win, no)
        if choice is not None and not ch.injuries:
            why = tr("downtime.no_injury")
        kinds = (False, True) if act.get("craft") else (False,)
        for craft in kinds:
            n = actions.gain(s, act, craft)
            n = tenths(n) if act.get("exchange") == "base" else n
            key = aid + (":craft" if craft else "")
            b = cp.by_key(QPushButton(), "buy")
            b.setText(tr("downtime.press." + key.replace(":", "_"), n=n))
            b.setEnabled(not why)
            b.clicked.connect(lambda _=False, a=act, c=craft: self.press(a, c))
            line.addWidget(b)
            self.buttons[key] = b
        if choice is not None:
            line.addWidget(choice)
        now = self._now(tr, ch, act)
        if now:
            line.addWidget(QLabel(now))
        if act.get("exchange"):
            line.addWidget(self._course(tr, s, act["exchange"]))
        note = QLabel(". ".join(x[:1].upper() + x[1:] for x in (why, why_text(tr, act, actions.parts(s, act))) if x))
        note.setObjectName("muted")
        note.setWordWrap(True)
        line.addWidget(note)                       # package 87B B-1.1 [OWNER]: behind the button, not under it
        line.tail = self.texts[aid] = note
        self.box.addWidget(holder)
        self.keys.append(aid)

    def _now(self, tr, ch, act):
        field = act["field"]
        if not field or field == "heal":
            return ""
        value = getattr(ch, field)
        if field == "base_points_tenths":
            value = tenths(value)
        if act.get("craft"):
            return tr("downtime.now_ov", n=value, craft=ch.ov_craft)
        return tr("downtime.now." + field, n=value)

    def _course(self, tr, s, exchange):
        price, short = actions.course_price(s)
        b = QPushButton(tr("downtime.course", price=price))
        b.setObjectName("small")
        b.setEnabled(not short)
        b.setToolTip(tr("downtime.course_short", price=price, n=short) if short else tr("downtime.course_tip"))
        b.clicked.connect(lambda _=False: self.run("buy_attention_course", {"exchange": exchange}))
        self.courses[exchange] = b
        return b

    def press(self, act, craft=False):
        return self.run(act["cmd"], actions.params(act, self.injury, craft))
