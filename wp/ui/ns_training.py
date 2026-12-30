"""The tab "Training" of the new main screen (package 95.6; the drawings ergo_training_downtime.html, ux_feats.html): groups that fold, one
purchase = one row of 30: what, its choice, "14 -> 15", the PRICE is the button. The name opens the card (what it gives, what is left). Over the
whole window it takes the arrangement of the catalog: the groups as buttons above, the list, at the right the card with one main button. The
numbers: wp/app/training_lines.py. The former table stays for the former screen."""
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QHBoxLayout, QLineEdit, QScrollArea, QVBoxLayout, QWidget

from wp.app import training_lines as tln
from wp.ui import components as cp
from wp.ui import hero_memory as hm
from wp.ui import ns_card as nc
from wp.ui import ns_kit as nk
from wp.ui import ns_look as lk
from wp.ui import ns_wide as wide
from wp.ui import tab_logic as tl
from wp.ui import weapon_card
from wp.ui.action_table import reason
from wp.ui.flow_layout import FlowLayout
from wp.ui import ns_width as nw
from wp.ui.ns_side import SideCard
from wp.ui.tab_pages import EDIT, REMOVE
from wp.ui.tab_training import TrainingPage

ARROW = "\u2192"
FOLDED, ALL, MASTERY = "screen_training_folded", "", "mastery"
WIDTHS = {"name": 112, "choice": 124, "price": 58, "wide_choice": 260, "choice_most": 200}     # px at 100 %
ROW, SIDE, WIDE = 30, 336, 600
FIRST_FOLDED = (MASTERY,)              # the table of all weapon groups is long: it begins folded


class NewTraining(TrainingPage):
    MASTERY_PART = True                # the table of all weapon groups under the part "Weapons and armour"

    def __init__(self, block):
        super().__init__(block)
        self.picks, self.kept, self.shown_lines, self.part, self.picked, self.finding = {}, {}, {}, ALL, "", ""
        self.away = QWidget(self)
        self.away.hide()
        self.mastery.setParent(self.away)
        for w in (self.left, self.right, self.summary, self.table, self.empty, self.expand_button):
            w.setParent(self.away)
        self.title, self.points = nk.label("", "framed_word"), nk.framed("")
        self.find = QLineEdit()
        self.find.setProperty("ns", "field")
        self.find.textChanged.connect(self.look_for)
        head = QHBoxLayout()
        head.addWidget(self.title)
        head.addWidget(self.points)
        head.addStretch(1)
        head.addWidget(self.find, 1)
        self.chips = QWidget()
        self.chip_row = FlowLayout()
        self.chip_row.setContentsMargins(0, 0, 0, 0)
        self.chips.setLayout(self.chip_row)
        self.chip_buttons = {}
        self.inner = QWidget()
        self.inner.setObjectName("list_inner")
        self.lines = QVBoxLayout(self.inner)
        self.lines.setContentsMargins(0, 0, 0, 0)
        self.area = QScrollArea()
        self.area.setObjectName("list_area")
        self.area.setWidgetResizable(True)
        self.area.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.area.setWidget(self.inner)
        self.side = SideCard()
        self.middle = QHBoxLayout()
        self.middle.addWidget(self.area, 1)
        self.middle.addWidget(self.side)
        self.locked_button = nk.Button("", "b", look=lk.LAMP)
        self.locked_button.setCheckable(True)
        self.locked_button.clicked.connect(lambda _=False: self._show())
        self.wide_button = nk.Button("", "b", look=lk.OPEN)
        self.wide_button.sign = lk.RIGHT
        self.wide_button.clicked.connect(lambda _=False: self.toggle_expand())
        low = self.low = QHBoxLayout()
        low.addWidget(self.locked_button, 1)
        self.feats_button = nk.Button("", "b")
        self.feats_button.clicked.connect(lambda _=False: self.open_feats())
        low.addWidget(self.feats_button, 1)
        low.addWidget(self.wide_button, 1)
        self.layout().addLayout(head)
        self.layout().addWidget(self.chips)
        self.layout().addLayout(self.middle, 1)
        self.layout().addLayout(low)

    def open_feats(self):
        from wp.ui.ns_feats import open_tree
        return open_tree(self.block.win)

    def arrange_columns(self):
        """The two columns of the former table are out of sight."""

    def _height(self):
        """The rows scroll inside of their own place."""

    def look_for(self, text):
        self.finding = text.strip()
        self._show()

    # ------------------------------------------------------------ show
    def whole(self):
        """The arrangement of the whole window: the parts as buttons above, the card at the right."""
        return self.expanded()

    def found_lines(self, tr, s):
        return tln.lines(s, tr, self.picks, self.words, self.locked_button.isChecked())

    def is_open(self, group):
        """The hero remembers the groups that were turned: a common one is folded then, the long table unfolded."""
        return (group in (hm.get(self.session, FOLDED, ()) or ())) == (group in FIRST_FOLDED)

    def turn(self, group):
        hm.turned(self.block.win, FOLDED, group, group not in (hm.get(self.session, FOLDED, ()) or ()))
        self._show()

    def choose_part(self, part):
        self.part = part
        self._show()
        self.area.verticalScrollBar().setValue(0)

    def words(self, refusal):
        return reason(self._tr, self.block.win, refusal)

    def show_data(self, tr, s):
        if not hasattr(self, "wide_button"):
            return
        scale, whole = lk.INK["scale"], self.whole()
        self.title.setText(tr("ns.train.title"))
        self.points.setText(str(s.character.training))
        self.find.setPlaceholderText(tr("ns.find"))
        self.locked_button.setText(tr("tabs_page.training.show_locked"))
        self.feats_button.setText(tr("ns.feats.title"))
        wide.say(self.block, tr, self.wide_button)
        for lay in (self.low, self.middle):
            lay.setSpacing(nk.px(scale, "between_x"))
        found = self.found_lines(tr, s)
        if not whole:
            self.part = ALL
        self._chips(tr, [g for g, _l in found], whole)
        self._rows(tr, s, found, scale)
        self.side.setVisible(whole)
        self.side.setFixedWidth(round(SIDE * scale))
        if whole:
            line = self.shown_lines.get(self.picked) or next(iter(self.shown_lines.values()), None)
            self.picked = line.key if line is not None else ""
            self._mark()
            self.side.show_card(self.block.win, None if line is None else lambda card: self.fill_card(card, line.key))

    def _chips(self, tr, groups, whole):
        if list(self.chip_buttons) != [ALL] + groups:
            cp.drop_focus(self.chips)
            nk.clear(self.chip_row)
            self.chip_buttons = {}
            for g in [ALL] + groups:
                b = self.chip_buttons[g] = nk.Button(tr("training.group." + g) if g else tr("ns.train.all"), "b", look=lk.TAB)
                b.setCheckable(True)
                b.clicked.connect(lambda _=False, x=g: self.choose_part(x))
                self.chip_row.addWidget(b)
        for g, b in self.chip_buttons.items():
            b.setText(tr("training.group." + g) if g else tr("ns.train.all"))
            b.setChecked(g == self.part)
            b.ensurePolished()
            b.setFixedWidth(nw.natural(b, 0))
        self.chips.setVisible(whole)

    def _rows(self, tr, s, found, scale):
        cp.drop_focus(self.inner)
        self.lines.removeWidget(self.mastery)
        self.mastery.setParent(self.away)
        nk.clear(self.lines)
        self.lines.setSpacing(max(1, nk.px(scale, "between_y") // 2))
        self.kept, self.shown_lines = {}, {}
        for group, lines in found:
            here = [x for x in lines if tl.name_found(x.name, self.finding)]
            if not here or self.part not in (ALL, group):
                continue
            is_open = bool(self.finding or self.part) or self.is_open(group)
            self._head(group, self.group_title(tr, group), len(here), is_open)
            for line in here if is_open else ():
                self.shown_lines[line.key] = line
                self.lines.addWidget(self._row(tr, line, scale))
            if group == "gear" and is_open and not self.finding and self.MASTERY_PART:
                self._head(MASTERY, tr("ns.train.mastery"), 0, self.is_open(MASTERY))
                if self.is_open(MASTERY):
                    self.lines.addWidget(self.mastery)
                    self.mastery.show_data(tr, s)
                    self.mastery.show()
        if not self.kept:
            self.lines.addWidget(nk.label(tr("tabs_page.nothing_found"), "word"))
        elif self.whole():                    # package 101, B8: two columns beside the card
            wide.columns(self.lines, self.width() - round(SIDE * scale), scale, WIDE)
        self.lines.addStretch(1)

    def group_title(self, tr, group):
        name = tln.race_of(self.session) if group == tln.RACE else ""
        return tr("training.group." + group) + (": " + name if name else "")

    def _head(self, key, text, count, is_open):
        b = self.kept["group:" + key] = nk.Button(text if is_open or not count else "%s%s%d" % (text, nk.DOT, count), "plain", look=lk.OPEN)      # package 97, C2: a head has no frame
        b.setProperty("section", True)                                                       # package 101, B6: a filled strip
        b.setFixedHeight(nk.px(lk.INK["scale"], "button"))
        b.sign = lk.UP if is_open else lk.RIGHT
        nk.paint(b, "left", True)
        b.clicked.connect(lambda _=False: self.turn(key))
        self.lines.addWidget(b)

    def _row(self, tr, line, scale):
        w, kept = QWidget(), self.kept.setdefault(line.key, {})
        w.setObjectName("list_inner")
        w.setFixedHeight(round(ROW * scale))
        lay = QHBoxLayout(w)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(nk.px(scale, "between_x"))
        name = kept["name"] = nk.paint(nk.Button(line.name, "flat"), "bare", True)          # words, no frame: the row is bought at its right end; a press opens the card
        nk.paint(name, "left", True)
        name.setToolTip("\n".join(["%s: %s" % f for f in line.facts] + [x for x in (line.why, line.rule) if x]))
        for signal in (name.clicked, name.asked):
            signal.connect(lambda *_a, k=line.key: self.open_card(k))
        choice = None
        if line.kind:
            words = dict(line.choices).get(line.value, line.value) or tr("ns.train.choose")
            choice = kept["choice"] = nk.Button(words, "b", look=lk.OPEN)
            nk.paint(choice, "left", True)
            choice.clicked.connect(lambda _=False, k=line.key: self.ask_choice(k))
        if choice is not None or line.change:
            name.setFixedWidth(max(round(WIDTHS["name"] * scale), 0 if self.whole() else nw.natural(name, 0)) if choice is None else round(WIDTHS["name"] * scale))
        lay.addWidget(name, 0 if choice is not None or line.change else 1)
        if choice is not None:
            choice.ensurePolished()
            least = round(WIDTHS["wide_choice" if self.whole() else "choice"] * scale)
            choice.setFixedWidth(max(least, min(nw.natural(choice, 0), round(WIDTHS["choice_most"] * scale))))      # C1: as wide as its word
            lay.addWidget(choice)
        if choice is not None or line.change:
            kept["change"] = nk.Elided(line.change, "line")
            if ARROW in line.change:                                  # no room for both: what it becomes
                kept["change"].short = line.change.rpartition(ARROW)[2].strip()
                kept["change"].put(line.change)
            lay.addWidget(kept["change"], 1)
        b = kept["buy"] = nk.Button(self.price_words(tr, line), "b")
        b.setEnabled(not line.why)
        b.setToolTip(line.why or self.main_words(tr, line))
        b.setAccessibleName("%s, %s" % (line.name, b.text()))
        b.clicked.connect(lambda _=False, k=line.key: self.buy_line(k))
        b.asked.connect(lambda k=line.key: self.open_card(k))
        b.ensurePolished()
        b.setFixedWidth(max(round(WIDTHS["price"] * scale), nw.natural(b, 0)))              # C1: as wide as its word
        lay.addWidget(b)
        return w

    @staticmethod
    def price_words(tr, line):
        return tr("ns.train.pick") if line.window else "\u2014" if line.price is None else str(line.price)

    @staticmethod
    def main_words(tr, line):
        return tr("ns.train.pick_long") if line.window or line.price is None else tr("ns.train.buy", n=line.price)

    # ------------------------------------------------------------ the presses
    def ask_choice(self, key):
        line, at, win, tr = self.shown_lines[key], self.kept[key]["choice"], self.block.win, self._tr

        def choose(value):
            self.picks[key] = value
            self._show()
        if line.command in weapon_card.PIDS:

            def learn(wid):                       # the grade and the basics speak of one weapon
                self.picks.update({p: wid for p in weapon_card.PIDS})
                self._show()
            return weapon_card.ask(win, at, self.session, learn)
        if line.kind == tln.LIST:
            return nc.actions(win, at, line.name, [(str(v), t, lambda v=v: choose(v)) for v, t in line.choices])

        def fill(card):
            take = lambda: choose(field.text().strip())                 # noqa: E731
            card.head(line.name)
            field = card.field("name", line.value, lambda: card.press(take), tr("purchase.name"))
            card.line(field)
            card.button("ok", tr("ns.train.take_name"), take, kind=cp.PRIMARY)
        card = nc.show(win, fill, at)
        card.fields["name"].setFocus()
        return card

    def buy_line(self, key):
        line = self.shown_lines[key]
        if line.window:
            return self.open_window(line.command)
        r = self.run(line.command, **line.params)
        if r is not None and r.ok and line.kind == tln.TEXT:
            self.picks.pop(key, None)                  # the next language has another name
            self._show()
        return r

    def open_card(self, key):
        self.picked = key
        if self.whole():
            self._show()
            return self.side
        return nc.show(self.block.win, lambda card: self.fill_card(card, key), self.kept[key]["name"])

    def _mark(self):
        for key, parts in self.kept.items():
            if isinstance(parts, dict):
                nk.paint(parts["name"], "shown", True if key == self.picked else None)

    def fill_card(self, card, key):
        """What it gives, what is left; ONE main button."""
        tr, line = self._tr, self.shown_lines.get(key)
        if line is None:
            return
        self.picked = key
        chosen = dict(line.choices).get(line.value, line.value)
        card.head(line.name if not chosen else "%s: %s" % (line.name, chosen), "" if line.price is None else str(line.price))
        if line.change:
            card.row(tr("ns.train.change"), line.change)
        for name, value in line.facts:
            card.row(name, value)
        if line.why:
            card.note(line.why)
        if line.rule:
            card.note(line.rule, "line")
        card.button("buy", self.main_words(tr, line), lambda: self.buy_line(key), kind=cp.PRIMARY, enabled=not line.why, tip=line.why)
        if line.command == "buy_base_slot":
            card.button("sources", tr("tabs_page.base.slots_button"), self.open_slot_sources)
        if line.taken and self.session.editor_mode:
            card.line((EDIT, tr("tabs_page." + EDIT), lambda: self.press(EDIT)), (REMOVE, tr("tabs_page." + REMOVE), lambda: self.press(REMOVE)))

    def removable(self):
        """The taken training whose card is open (editor mode)."""
        line = self.shown_lines.get(self.picked)
        return ("trainings", line.tid) if line is not None and line.tid and line.taken else None

    def sync_expand(self):
        super().sync_expand()
        if hasattr(self, "wide_button") and self._tr is not None and self.session is not None and self.session.character is not None:
            self._show()
