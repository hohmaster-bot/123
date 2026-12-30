"""The tab "Downtime" of the new main screen (package 95.6; the drawing ergo_training_downtime.html): "Attention: a press spends 1" and
"Comfort" as groups that fold; an exchange = one row: the button that says what it gives, "12 -> 8" with where the number comes from, the
course of this exchange. Below the end of the mission and of the cycle, which ask once in the button itself. The list: downtime.json, the
numbers: a dry run (wp/app/actions.py)."""
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QHBoxLayout, QScrollArea, QVBoxLayout, QWidget

from wp.app import actions, injury_words
from wp.i18n import numbers as num
from wp.ui import action_rows as ar
from wp.ui import components as cp
from wp.ui import hero_memory as hm
from wp.ui import ns_amount as na
from wp.ui import ns_card as nc
from wp.ui import ns_kit as nk
from wp.ui import ns_look as lk
from wp.ui import ns_wide as nw
from wp.ui import ns_parts as np
from wp.ui.action_table import reason, run_command
from wp.ui.ns_confirm import Confirm
from wp.ui.tab_downtime import DowntimePage

FOLDED = "screen_downtime_folded"
WIDTHS = {"do": 158, "course": 88}     # px at 100 %
ROW, WIDE = 34, 560
ARROW = " \u2192 "
CYCLE, MISSION = "end_cycle", "end_mission"


class NewDowntime(nw.WidePage, DowntimePage):
    def __init__(self, block):
        super().__init__(block)
        self.kept, self.injury = {}, ""
        self.away = QWidget(self)
        self.away.hide()
        for w in (self.top, self.rows_table, self.summary, self.table, self.empty):
            w.setParent(self.away)
        self.layout().takeAt(self.layout().count() - 1)          # the stretch of the former page
        self.inner = QWidget()
        self.inner.setObjectName("list_inner")
        self.lines = QVBoxLayout(self.inner)
        self.lines.setContentsMargins(0, 0, 0, 0)
        self.area = QScrollArea()
        self.area.setObjectName("list_area")
        self.area.setWidgetResizable(True)
        self.area.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.area.setWidget(self.inner)
        self.low = QHBoxLayout()
        self.ends = {MISSION: None, CYCLE: None}
        for aid in self.ends:
            self.ends[aid] = Confirm(lambda a=aid: self.press_act(actions.action(a)), lambda on, a=aid: self.alone(a, on))
            self.low.addWidget(self.ends[aid], 1)
        self.numbers = np.Numbers()
        self.layout().addLayout(self.numbers)
        self.layout().addWidget(self.area, 1)
        self.layout().addLayout(self.low)
        self.wide_button = nk.Button("", "b", look=lk.OPEN)
        self.wide_button.clicked.connect(lambda _=False: self.toggle_expand())
        if self.expand_button is not None:
            self.expand_button.setParent(self.away)
        self.layout().addWidget(self.wide_button)

    def ov_card(self, at):
        """Time points: how many and for what (the words stand in the journal)."""
        tr = self._tr

        def fill(card):
            have = self.session.character.ov
            card.head(tr("downtime.top.ov"), str(have))

            def spend():
                got = na.read(card.fields["n"].text())
                if got is None or got[1] < 1:
                    return card.say(tr("card.not_a_number", text=card.fields["n"].text()))
                r = self.session.dispatch("spend_ov", n=got[1], note=card.fields["what"].text().strip())
                if r.ok:
                    card.close()
                    return None
                return r
            card.named(tr("ns.down.ov_n"), card.field("n", "1", lambda: card.answer(spend())))
            card.named(tr("ns.down.ov_what"), card.field("what", "", lambda: card.answer(spend()), tr("ns.down.ov_hint")))
            card.button("spend", tr("card.spend"), spend, kind=cp.PRIMARY, keep=True)
        card = nc.show(self.block.win, fill, at)
        card.fields["n"].setFocus()
        card.fields["n"].selectAll()
        return card

    def alone(self, aid, on):
        """The question takes the whole row."""
        for other, b in self.ends.items():
            b.setVisible(not on or other == aid)

    # ------------------------------------------------------------ show
    def show_data(self, tr, s):
        if not hasattr(self, "wide_button"):
            return
        scale, ch = lk.INK["scale"], s.character
        cp.drop_focus(self.inner)
        nk.clear(self.lines)
        self.lines.setSpacing(max(1, nk.px(scale, "between_y") // 2))
        self.low.setSpacing(nk.px(scale, "between_x"))
        self.kept = {}
        most = s.view("training")["comfort"]["max"]
        one, some = nk.Button("\u22121", "b"), nk.Button(tr("ns.down.ov_spend"), "b", look=lk.OPEN)              # package 101, B7: the time points are spent here
        one.clicked.connect(lambda _=False: self.run("spend_ov", n=1))
        some.clicked.connect(lambda _=False: self.ov_card(some))
        one.wide = nk.px(scale, "square")
        for b in (one, some):
            b.setEnabled(ch.ov > 0)
            b.setToolTip("" if ch.ov else tr("ns.down.ov_none"))
        self.numbers.put([("attention", tr("downtime.top.attention"), ch.attention, "", ()),
                          ("comfort", tr("downtime.top.comfort"), num.of(ch.comfort_current, most), "bad" if ch.comfort_current > most else "", ()),
                          ("ov", tr("downtime.top.ov"), ch.ov, "", (one, some))]
                         + [("ov_craft", tr("ns.down.ov_craft"), ch.ov_craft, "", ())] * bool(ch.ov_craft)
                         + [("training", tr("downtime.top.training"), ch.training, "", ())])
        self.kept.update(ov_one=one, ov_some=some)
        for group, have in (("attention", str(ch.attention)), ("comfort", num.of(ch.comfort_current, most))):
            is_open = group not in (hm.get(s, FOLDED, ()) or ())
            self._head(tr, group, have, is_open)
            if not is_open:
                continue
            if group == "attention" and ch.attention_course:
                self._free(tr, ch.attention_course)
            for act in actions.of("downtime"):
                if act["group"] == group and not (act.get("exchange") == "heal" and not ch.injuries):
                    for craft in (False, True) if act.get("craft") else (False,):
                        self.lines.addWidget(self._row(tr, s, act, craft, scale))
        if self.expanded():
            nw.columns(self.lines, self.width(), scale, WIDE)
        self.lines.addStretch(1)
        nw.say(self.block, tr, self.wide_button)
        gain = actions.gain(s, actions.action(CYCLE))
        burn = ch.ov + ch.ov_craft
        self.ends[CYCLE].put(tr("ns.down.end_cycle", n=gain), tr("ns.down.ask_cycle", n=burn) if burn else tr("ns.down.ask"))
        self.ends[MISSION].put(tr("ns.down.end_mission"), tr("ns.down.ask"))
        for aid, b in self.ends.items():
            b.setToolTip(tr("downtime.why." + aid))

    def _head(self, tr, group, have, is_open):
        b = self.kept["group:" + group] = nk.Button(tr("ns.down.group." + group), "plain", look=lk.OPEN)
        b.setProperty("section", True)                        # package 101, B6
        b.setFixedHeight(nk.px(lk.INK["scale"], "button"))
        b.sign = lk.DOWN if is_open else lk.RIGHT
        b.tail, b.tail_strong = have, True
        nk.paint(b, "left", True)
        nk.paint(b, "shown", is_open or None)
        b.clicked.connect(lambda _=False: self.turn(group, is_open))
        self.lines.addWidget(b)

    def turn(self, group, fold):
        hm.turned(self.block.win, FOLDED, group, fold)
        self._show()

    def _free(self, tr, n):
        """The courses bought before each exchange had its own."""
        b = self.kept["free"] = nk.Button(tr("ns.down.free", n=n), "b", look=lk.OPEN)
        b.setToolTip(tr("downtime.share_tip"))
        b.clicked.connect(lambda _=False: nc.actions(self.block.win, b, tr("downtime.share"), [
            (x, tr("exchange." + x), lambda x=x: self.run("share_attention_course", exchange=x, n=1)) for x in ar.ActionRows.exchanges()]))
        self.lines.addWidget(b)

    def _row(self, tr, s, act, craft, scale):
        key = act["id"] + (":craft" if craft else "")
        kept, heal = self.kept.setdefault(key, {}), act.get("exchange") == "heal"
        if heal and self.injury not in [j.jid for j in s.character.injuries]:
            self.injury = s.character.injuries[0].jid
        why = reason(tr, self.block.win, actions.refusal(s, act, injury=self.injury, craft=craft))
        n = actions.gain(s, act, craft)
        n = ar.tenths(n) if act.get("exchange") == "base" else n
        w = QWidget()
        w.setObjectName("list_inner")
        w.setFixedHeight(round(ROW * scale))
        lay = QHBoxLayout(w)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(nk.px(scale, "between_x"))
        b = kept["do"] = nk.Button(tr("ns.down.do." + key.replace(":", "_"), n=n), "b")
        nk.paint(b, "left", True)
        b.setEnabled(not why)
        b.setToolTip(why or tr("downtime.press." + key.replace(":", "_"), n=n))
        b.setFixedWidth(round(WIDTHS["do"] * scale))
        b.clicked.connect(lambda _=False: self.press_act(act, craft))
        lay.addWidget(b)
        if heal and len(s.character.injuries) > 1:
            pick = kept["injury"] = nk.Button(self.injury_words(tr, s.character), "b", look=lk.OPEN)
            nk.paint(pick, "left", True)
            pick.clicked.connect(lambda _=False: nc.actions(self.block.win, pick, tr("ns.down.injury"), [
                (j.jid, tr("downtime.injury", name=injury_words.shown(tr, j.name) or j.jid, n=j.heal_rating), lambda j=j: self.pick(j.jid)) for j in s.character.injuries]))
            lay.addWidget(pick, 1)
        else:
            source = ar.why_text(tr, act, actions.parts(s, act))
            text = kept["text"] = nk.Elided(nk.DOT.join(x for x in (self.change(tr, s, act, craft, why), self.short_source(tr, s, act)) if x), "word")
            text.setToolTip("\n".join(x for x in (why, source[:1].upper() + source[1:]) if x))
            lay.addWidget(text, 1)
        course = QWidget()
        if act.get("exchange") and not craft:
            price, short = actions.course_price(s)
            course = kept["course"] = nk.Button(tr("ns.down.course", price=price), "b")
            course.setEnabled(not short)
            course.setToolTip(tr("ns.train.short", have=s.character.training, need=price) if short else tr("downtime.course_tip"))
            course.clicked.connect(lambda _=False: self.run("buy_attention_course", exchange=act["exchange"]))
        course.setFixedWidth(round(WIDTHS["course"] * scale))
        lay.addWidget(course)
        return w

    def injury_words(self, tr, ch):
        j = next(j for j in ch.injuries if j.jid == self.injury)
        return tr("downtime.injury", name=injury_words.shown(tr, j.name) or j.jid, n=j.heal_rating)

    def pick(self, jid):
        self.injury = jid
        self._show()

    def change(self, tr, s, act, craft, why):
        """"12 -> 8": the number of now and after one press (only now when it cannot be pressed)."""
        ch, field = s.character, "ov_craft" if craft else act["field"]
        if field == "heal":
            return self.injury_words(tr, ch)
        if not field:
            return ""
        show = ar.tenths if field == "base_points_tenths" else str
        now = show(getattr(ch, field))
        return now if why else now + ARROW + show(actions.after(s, act, field, self.injury, craft))

    @staticmethod
    def short_source(tr, s, act):
        """"Strength 3 + course 1"; the whole reckoning stands in the hover."""
        p = actions.parts(s, act)
        if p is None:
            return tr("ns.down.level", n=s.character.level) if act["id"] == "exchange_comfort" else ""
        said = "%s %s" % (tr("stat_short." + p["stat"]), num.plain(p["mod"]))
        if p["least"]:
            said = tr("ns.down.least_of", source=said) if p["inside"] else tr("ns.down.least", n=p["least"])
        return said + (" + " + tr("ns.down.with_course", n=p["course"]) if p["course"] else "")

    # ------------------------------------------------------------ the presses
    def press_act(self, act, craft=False):
        return run_command(self, act["cmd"], actions.params(act, self.injury, craft))
