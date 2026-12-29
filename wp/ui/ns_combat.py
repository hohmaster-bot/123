"""The actions of the new main screen (package 94 B.8), three rows on the four columns: movement, zero initiative, change of weapons,
Other; the squares of the actions and the reactions with "End the fight" far from them; the main mechanics that do not change an
attack (wp/app/main_rows.py combat_row). Outside a fight: Start, Rest, weapons, Other; the line of the last fight in the place of the
squares. What was a button of its own before and is pressed rarely stands in the card "Other". The commands and the menus are those
of combat_tab.py; the attacks are a block of their own (ns_attacks.py, attacks_block)."""
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QHBoxLayout, QWidget

from wp.app import gear_data
from wp.app import main_rows as mr
from wp.app import moving_rows
from wp.app import quick_cells as qc
from wp.app import rule_links as rl
from wp.i18n import numbers as num
from wp.ui import components as cp
from wp.ui import item_dialogs
from wp.ui import moving_menu
from wp.ui import ns_card as nc
from wp.ui import ns_kit as nk
from wp.ui import ns_look as lk
from wp.ui import quick_drag
from wp.ui import rule_links_ui as rlu
from wp.ui.combat_tab import COMBAT, HP, RESOURCES, CombatBlock
from wp.ui.ns_attacks import AttacksBlock

MOST = 4                               # main mechanics in one row; more = the last cell "More"
STEP = 1
SQUARES_AT = 66                        # px at 100 %: the word before the squares
LAST = 3                               # the last of the four columns


class Said(nk.Elided):
    """The message line inside the row of the squares: one line, the end goes, the hover says it whole."""

    def __init__(self):
        super().__init__("", "said")
        self.setObjectName("message")
        self.setTextFormat(Qt.PlainText)

    def setText(self, text):
        self.put(text)

    def text(self):
        return self.full

    def setVisible(self, on):
        super().setVisible(True)                 # it keeps its place: nothing moves

    def hide(self):
        self.put("")


class NewCombat(CombatBlock):
    def __init__(self, pid, item, shell):
        super().__init__(pid, item, shell)
        self.message.setParent(None)
        self.message = Said()
        self.old = nk.store(self)
        self.area = self.inner = None
        self.attacks_block = AttacksBlock(self)
        self.first, self.third = nk.Grid(), nk.Grid()
        self.second = QWidget()
        self.second.setObjectName("list_inner")
        self.line = QHBoxLayout(self.second)
        self.line.setContentsMargins(0, 0, 0, 0)
        self.scaled, self.main_buttons, self.main_rows = 1.0, {}, ()
        for w in (self.first, self.second, self.third):
            self.box.addWidget(w)
        self.box.addStretch(1)

    def attach(self, win):
        super().attach(win)
        self.attacks_block.attach(win)

    # ------------------------------------------------------------ the sizes
    def set_scale(self, scale, _tight=False):
        self.scaled = self.scale = scale
        nk.margins(self.box, scale)
        self.box.setSpacing(nk.px(scale, "between_y"))
        self.line.setSpacing(max(1, round(4 * scale)))
        for g in (self.first, self.third):
            g.set_scale(scale)
        side = nk.px(scale, "square")
        self.second.setFixedHeight(nk.px(scale, "button"))
        for b in self.squares + self.reaction_squares:
            b.setFixedSize(side, side)
        drop = self.main_buttons.get("ways")
        if drop is not None:
            drop.setFixedWidth(nk.px(scale, "drop"))
        self._end_width()
        self.stale = True

    def set_gap(self, _gap):
        self.set_scale(self.scaled)

    def set_fold(self, fold, one_row):
        pass

    def room(self, width):
        return super(CombatBlock, self).room(width)

    def want_height(self, width):
        return self.least_height(width)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self._end_width()

    def _end_width(self):
        """"End the fight" is as wide as its column in the rows above and below."""
        b = self.main_buttons.get("end")
        if b is not None:
            b.setFixedWidth(max(1, (self.room(self.width()) - 3 * nk.px(self.scaled, "between_x")) // 4))

    # ------------------------------------------------------------ show
    def _show(self):
        if self._tr is None or self.combat is None or self.session is None:
            return
        tr, c, ch = self._tr, self.combat, self.session.character
        self.attacks_block.show_rows(tr, self.session)
        for g in (self.first, self.third):
            g.clear()
        cp.drop_focus(self.second)
        nk.clear(self.line, keep=(self.message,))
        self.main_buttons, self.squares, self.reaction_squares = {}, [], []
        if ch is None or self.win is None:
            return
        fight = c["in_combat"]
        self.pressure.show(tr, c)
        self.defense_row.show(tr, c, self.session)
        self._first(tr, fight, ch)
        if fight:
            self._second(tr, c)
        elif ch.fight_ot is not None:
            self.line.addWidget(nk.Elided(tr("journal.cmd.end_combat").replace("[", "").replace("]", "").format(
                morale=num.signed(ch.fight_morale), ot=ch.fight_ot), "line"), 1)
            self.line.addWidget(self.message, 1)
        else:
            self.line.addWidget(self.message, 1)
        self.message.setVisible(bool(self.message.text()))
        self._third(tr, c)
        self.set_scale(self.scaled)

    def _put(self, grid, key, text, do, tip="", kind="", ask=None, ns="b", look=lk.ACT, **where):
        b = self.main_buttons[key] = nk.Button(text, ns, kind, look)
        b.setToolTip(tip)
        b.clicked.connect(lambda _=False: do())
        if ask is not None:
            b.asked.connect(ask)
        if key in qc.COMMANDS:                     # package 87B: a button of the block goes into the quick panel too
            quick_drag.source(self.win, b, lambda _pos, k=key: quick_drag.cells(self.win, qc.COMMAND, k))
        if grid is not None:
            grid.put(b, **where)
        return b

    def _first(self, tr, fight, ch):
        g = self.first
        if fight:
            holder = QWidget()
            holder.setObjectName("list_inner")
            pair = QHBoxLayout(holder)
            pair.setContentsMargins(0, 0, 0, 0)
            pair.setSpacing(max(1, round(4 * self.scaled)))
            tip = tr("move.tip", n=STEP) + "\n" + tr("move.count_tip", n=ch.moves_round, last=ch.moves_last_round)
            pair.addWidget(self._put(None, "move", "%s: %d" % (tr("move.button"), ch.moves_round), lambda: self.press("move"), tip,
                                     ask=self.moves_card), 1)
            self.main_buttons["move"].short = "%s: %d" % (tr("move.short"), ch.moves_round)
            pair.addWidget(self._put(None, "ways", "", self.moves_card, tr("moving.list_tip"), look=lk.OPEN))
            g.put(holder)
            self._put(g, "zero", tr("combat.zero"), lambda: self.press("zero"), tr("combat.zero_hint")).short = tr("combat.zero_short")
        else:
            self._put(g, "combat", tr("combat.start"), lambda: self.press("combat"), kind="primary")
            self._put(g, "rest", tr("tab.rest"), self.rest_card, look=lk.OPEN)
        self._put(g, "arms", tr("arms.button"), self.arms_card, tr("arms.tip"), look=lk.OPEN).short = tr("arms.short")
        self._put(g, "rare", tr("layout.act.rare").replace(nk.DOWN, "").strip(), self.other_card, tr("ns.other_tip"), look=lk.OPEN)

    def _second(self, tr, c):
        for kind, name, squares, spend, back in (
                ("action", tr("combat.actions"), c["action_squares"], "spend_actions", "return_action"),
                ("reaction", tr("combat.reactions"), c["reaction_squares"], "spend_reaction", "return_reaction")):
            if not squares:                # rule 5: 0 / 0 is not shown
                continue
            word = nk.label(name, "word")
            word.setMinimumWidth(round(SQUARES_AT * self.scaled))          # package 97: the squares stand at one place in every font
            self.line.addWidget(word)
            out = self.squares if kind == "action" else self.reaction_squares
            for n, spent in squares:
                b = nk.Button(str(n), "square", look=lk.COUNT)
                b.setObjectName("%s_spent" % kind if spent else "%s_square" % kind)
                b.setProperty("spent", bool(spent))
                b.setToolTip(tr("combat.square_return" if spent else "combat.square_spend"))
                if kind == "reaction" and not spent:
                    b.clicked.connect(lambda _=False, at=b: self.open_reaction(at))
                else:
                    b.clicked.connect(lambda _=False, s=spent, x=spend, y=back: self.run(y if s else x, n=STEP))
                out.append(b)
                self.line.addWidget(b)
            self.line.addSpacing(max(1, round(8 * self.scaled)))
        self.line.addWidget(self.message, 1)            # "copied: ..." has its place here: the block never grows (R8)
        self.line.addStretch(0)
        self.line.addWidget(self._put(None, "end", tr("combat.end"), lambda: self.press("combat")))

    def _third(self, tr, c):
        g = self.third
        below = int(c.get("hp_current", 0)) < 0 and not c.get("dead")
        if below or c.get("dead"):
            words = self.defense_row.state.text() if c.get("dead") else "%s %s" % (tr("defense_row.negative"), self.defense_row.negative.currentText())
            b = self._put(g, "negative", words, self.negative_card, tr("defense_row.tip_negative"),
                          kind="danger", span=nk.PX["grid"] // 2)
            b.setEnabled(below)
        self.main_rows = mr.combat_row(self.session, tr)
        away = [m for m in self.main_rows if self.attacks_block.hidden("mech:" + m.key)]
        there = [m for m in self.main_rows if m not in away]
        most = len(there) if len(there) <= MOST and not away else MOST - 1
        for m in there[:most]:
            self.attacks_block.mech_button(m, g)
        rest = there[most:]
        if rest or away:
            self._put(g, "more", tr("layout.block.more"), lambda: self.more_card(rest, away), look=lk.OPEN, place=LAST)
        g.setVisible(bool(g.things))

    # ------------------------------------------------------------ the cards
    def _at(self, key):
        return self.main_buttons.get(key, self)

    def more_card(self, rest, away):
        a = self.attacks_block
        entries = [("mech:" + m.key, m.name, lambda m=m: a.press_mech(m, self._at("more"))) for m in rest]
        entries += [("back:" + m.key, m.name + " \u21a9", lambda m=m: a.hide_it("mech:" + m.key, "", False)) for m in away]
        return nc.actions(self.win, self._at("more"), self._tr("ns.main_more"), entries)

    def moves_card(self):
        """The ways of moving with their actions; the ones that are only words with "+1"; the number of the round."""
        tr, session = self._tr, self.session

        def fill(card):
            card.head(tr("move.button"), str(session.character.moves_round))
            for row in moving_rows.rows(session, tr):
                if row["only_text"]:
                    card.button(row["id"], row["name"], lambda w=row["id"]: moving_menu.press(self.run, tr, w), tip=row["text"])
                else:
                    card.button(row["id"], moving_rows.line(tr, row), lambda w=row["id"]: moving_menu.press(self.run, tr, w),
                                tip=moving_rows.tip(tr, row))
            card.rule()
            card.button("set", tr("move.ask") + "\u2026", self.correct_moves)
        return nc.show(self.win, fill, self._at("move"))

    def rest_card(self):
        page = lambda key: self._rest_page().act(key)
        tr = self._tr
        return nc.actions(self.win, self._at("rest"), tr("tab.rest"),
                          (("short", tr("tabs_page.rest.short"), lambda: page("short")), ("long", tr("tabs_page.rest.long"), lambda: page("long")),
                           ("window", tr("ns.rest_window"), lambda: self.press("rest"))))

    def _rest_page(self):
        """The window of the rest opens too: it says what the rest gave."""
        from wp.ui.page_window import open_page
        return open_page(self.win, "rest").page

    def arms_card(self):
        from wp.ui import arms_menu
        at = self._at("arms")
        return arms_menu.open_menu(self.win, self.run, at.mapToGlobal(at.rect().bottomLeft()))

    def negative_card(self):
        d = self.defense_row
        entries = [("state:%s" % d.negative.itemData(i), d.negative.itemData(i, 3) or d.negative.itemText(i),
                    lambda s=d.negative.itemData(i): d.choose_negative(s)) for i in range(d.negative.count())]
        return nc.actions(self.win, self._at("negative"), self._tr("defense_row.negative"), entries, self._tr("defense_row.tip_negative"))

    def other_card(self):
        """Everything of the actions that is pressed rarely, in one place."""
        tr, c, win = self._tr, self.combat, self.win
        fight, m = c["in_combat"], c.get("morale") or {}

        def fill(card):
            card.head(tr("layout.act.rare").replace(nk.DOWN, "").strip())
            for lab in self.defense_row.labels:
                card.note(lab.text(), "line").setToolTip(lab.toolTip())
            if not self.defense_row.iterative.isHidden():
                card.note(self.defense_row.iterative.text(), "line").setToolTip(self.defense_row.iterative.toolTip())
            kept = bool(self.session.fight_lines())
            card.button("log", tr("fight.button"), lambda: self.press("log"), enabled=kept or fight,
                        tip=tr("fight.button_tip" if kept else "fight.button_off"))
            if RESOURCES in win.board_blocks():
                card.button("damage_to_balance", tr("resources.button.damage_to_balance"),
                            lambda: win.blocks[RESOURCES].press(HP, "damage_to_balance"))
            if fight:
                card.button("rest", tr("tab.rest") + "\u2026", lambda: self.press("rest"))
                card.button("restore_actions", tr("ns.restore_actions"), lambda: self.run("restore_actions"), tip=tr("combat.restore_hint"))
                card.button("restore_reactions", tr("ns.restore_reactions"), lambda: self.run("restore_reactions"), tip=tr("combat.restore_hint"))
            if m.get("active"):
                card.button("pressure", tr("ns.pressure", scale=num.signed(m["scale"]), bonus=num.signed(m["bonus"])), self.pressure.ask,
                            tip=self.pressure.tip(tr, m))
            for it in gear_data.parry_weapons(self.session):
                card.button("parried:" + it.iid, tr("combat.parried", name=it.name), lambda i=it: item_dialogs.parried(win, i),
                            tip=tr("combat.parried_tip"))
            card.rule()
            card.button("cycle", tr("combat.cycle"), lambda: self.press("cycle"))
            if c.get("mechanics", {}).get("wear"):
                card.button("mission", tr("combat.mission"), lambda: self.press("mission"), tip=tr("combat.mission_hint"))
            if RESOURCES in win.board_blocks():
                card.button("add_counter", tr("account.add") + "\u2026", lambda: win.blocks[RESOURCES].account.new_counter(), tip=tr("account.add_hint"))
            links = rl.links_for(COMBAT)
            for link in links:
                card.button("link:" + link.url, link.title, lambda u=link.url: rlu.open_url(u), tip=link.url)
        return nc.show(win, fill, self._at("rare"))

    def _popup(self, menu, button):
        """The menus of the former block open beside a button that is on the screen."""
        if not button.isVisible() and not self.win.quiet:
            button = self._at("rare")
        super()._popup(menu, button)
