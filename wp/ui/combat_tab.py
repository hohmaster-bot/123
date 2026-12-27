"""The combat actions of the main window (package 34; package 70, stage 4: always on the screen, not a tab any more).

Row 1: combat on / off, the actions and the reactions as numbered squares, Zero initiative (tick: pressed when every
character has acted and the circle ends; not tied to the character's own turn), the round. There are as many squares as
the rules give now (combat view action_squares / reaction_squares: the base number, what was bought and every effect). A
click on a free one spends 1 (the core spends the SMALLEST free number first), on a spent one returns one, Restore = all.
Row 2: Take damage and Heal (the same buttons as under the HP flask), Rest (its own window), Other: the rare things in one
menu (the end of the cycle, the end of the mission, the rule documents; the owner, package 70).
Under them: the pressure (in combat), the defense line and the attacks (statuses view "active": a click = use_attack),
which scroll inside the block; in a small window they fold into the button "Attacks (n)". Every control is an existing
Session command (D25)."""
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QHBoxLayout, QLabel, QMenu, QPushButton, QVBoxLayout, QWidget

from wp.app import gear_data
from wp.app import quick_cells as qc
from wp.app import rule_links as rl
from wp.i18n import i18n
from wp.ui import components as cp
from wp.ui import item_dialogs
from wp.ui import roll_copy as rc
from wp.ui import arms_menu
from wp.ui import combat_gauge as cg
from wp.ui import quick_drag
from wp.ui import rule_links_ui as rlu
from wp.app import standard_rows as sdr
from wp.app import strikes as st
from wp.ui.attack_list import AttackList, split_key
from wp.ui.blocks import Block
from wp.ui.combat_defense import DefenseRow
from wp.ui.combat_pressure import PressureRow
from wp.ui.flow_layout import FlowLayout
from wp.ui import fight_log_window
from wp.ui import mission_window
from wp.ui import moving_menu
from wp.ui.status_blocks import _clear

COMBAT = "combat"
RESOURCES, HP = "resources", "hp"
STEP = 1                               # a square click spends / returns one action / reaction
CHUNK = 5                              # squares that stay together when the row wraps
SPACE = 4                              # px between the squares
ATTACKS_LEAST = 96                     # px at 100 %: the attacks always shown, the rest scrolls
FOLD = "attacks"                       # the step of layout_spec.json that folds the attacks
TWINS = "hits"                         # and the one that leaves the damage and the healing under the HP only (87A)
HITS = ("take_damage", "heal")
RARE = (("cycle", "combat.cycle", ""), ("mission", "combat.mission", "combat.mission_hint"))
COMMANDS = {"cycle": "end_cycle", "mission": "end_mission", "zero": "tick", "move": "move"}


class Group(QWidget):
    """Things that never part when the row wraps."""

    def __init__(self):
        super().__init__()
        self.row = QHBoxLayout(self)
        self.row.setContentsMargins(0, 0, 0, 0)
        self.row.setSpacing(SPACE)


class CombatBlock(Block):
    def __init__(self, pid, item, shell):
        super().__init__(pid, item, shell)
        self.title.hide()                      # the main button says what the block is
        self.buttons = {}
        self.top, self.low, self.spend_row = FlowLayout(), FlowLayout(), FlowLayout()
        self.box.addLayout(self.top)
        self.box.addLayout(self.spend_row)     # package 88 B2: what is paid from the resource of the fight
        self.box.addLayout(self.low)
        self.round = QLabel()
        self.round.setObjectName("muted")
        self.actions_label, self.reactions_label = QLabel(), QLabel()
        self._button("combat", self.top)
        self.groups = {"action": [], "reaction": []}
        self.moves = Group()                   # package 87A M2: the movement stands with the actions
        self._button("move", self.moves.row)
        self.move_count = cp.kind(QPushButton(), "segment")
        self.move_count.clicked.connect(lambda _=False: self.correct_moves())
        self._button("ways", self.moves.row)   # package 87A2 D1: the other ways of moving
        self.moves.row.addWidget(self.move_count)
        self.spenders, self.spender_rows = {}, ()
        self.gauge = cp.kind(QPushButton(), "segment")      # package 88 B1: a resource the fight itself changes stands with the movement
        self.gauge.clicked.connect(lambda _=False: self.open_gauge())
        self.moves.row.addWidget(self.gauge)
        self.top.addWidget(self.moves)
        self._button("zero", self.top)
        self._button("log", self.top)          # package 84 L: the combat log
        self.top.addWidget(self.round)
        for key in HITS:
            self._button(key, self.low)
        for key in ("arms", "rest", "rare", FOLD):
            self._button(key, self.low)
        self.buttons[FOLD].hide()
        self.pressure = PressureRow(self)      # package 58 (GP20): the pressure, only in combat
        self.box.addWidget(self.pressure)
        self.defense_row = DefenseRow(self)    # package 59 (P6): DR, resistances, SR, iterative, stance
        self.box.addWidget(self.defense_row)
        self.holder = QWidget()                # package 80: the list of attacks, may leave for the middle column
        self.holder.setObjectName("list_inner")
        place = QVBoxLayout(self.holder)
        place.setContentsMargins(0, 0, 0, 0)
        self.attacks_title = QLabel()
        self.attacks_title.setObjectName("block_title")
        place.addWidget(self.attacks_title)
        inner = QWidget()
        inner.setObjectName("list_inner")
        lay = QVBoxLayout(inner)
        lay.setContentsMargins(0, 0, 0, 0)
        self.attack_list = AttackList(self)    # package 58 (P6, GP27): the attack and maneuver list
        lay.addWidget(self.attack_list)
        lay.addStretch(1)
        attacks = QHBoxLayout()
        self.scroll_area = self.scrolling(inner, ATTACKS_LEAST)
        attacks.addWidget(self.scroll_area, 1)
        attacks.addWidget(self.attack_list.side, 0, Qt.AlignTop)
        place.addLayout(attacks, 1)
        self.box.addWidget(self.holder, 1)
        self.message = QLabel()
        self.message.setObjectName("message")
        self.message.setWordWrap(True)
        self.message.hide()
        self.box.addWidget(self.message)
        self.reads = tuple(self.reads) + ("combat", "defense", "statuses", "attacks", "maneuvers", "sheet", "resources",
                                          "items")
        self._tr = self.session = self.combat = self.menu = None
        self.squares, self.reaction_squares, self.folded, self.tight = [], [], False, False

    def _button(self, key, lay):
        b = self.buttons[key] = cp.by_key(QPushButton(), key)
        b.clicked.connect(lambda _=False, k=key: self.press(k))
        lay.addWidget(b)

    # the four buttons of the series stand beside the scrolling list (package 79b): it has that much less width, and
    # the block is never lower than the column
    def _side(self):
        side = self.attack_list.side
        return (0, 0) if side.isHidden() else (side.minimumSizeHint().width(), side.minimumSizeHint().height())

    def side_width(self):
        return self._side()[0]

    def side_height(self):
        return self._side()[1]

    def room(self, width):
        side = 0 if self.area is None else self._side()[0]     # package 80: the list may be elsewhere
        return max(1, super().room(width) - (side + max(0, self.box.spacing()) if side else 0))

    def want_height(self, width):
        least = self.least_height(width)
        if self.area is None or self.area.isHidden():
            return least
        return least + max(0, self.content_height(self.room(width)) - max(self.area.minimumHeight(), self._side()[1]))

    def set_fold(self, fold, one_row):
        if (FOLD in fold, TWINS in fold) != (self.folded, self.tight):
            self.folded, self.tight = FOLD in fold, TWINS in fold
            self._show()

    # ------------------------------------------------------------ show
    def retranslate(self, tr):
        super().retranslate(tr)
        self._tr = tr
        self._show()

    def refresh(self, session):
        super().refresh(session)
        if getattr(self, "shown_name", session.name) != session.name:       # package 87B: the words of the hero before
            cp.say(self.message, "")
            self.message.hide()
        self.session, self.shown_name = session, session.name
        cp.outdated(self.message, session.character)
        if session.character is not None:
            self.combat = session.view("combat")
        self._show()

    def _show(self):
        if self._tr is None or self.combat is None or self.session is None:
            return
        tr, c = self._tr, self.combat
        texts = {"combat": tr("combat.end") if c["in_combat"] else tr("combat.start"), "zero": tr("combat.zero"),
                 "rest": tr("tab.rest"), "rare": tr("layout.act.rare")}
        texts.update({k: tr("resources.button." + k) for k in HITS})
        for key, text in texts.items():
            self.buttons[key].setText(text)
        self.buttons["zero"].setToolTip(tr("combat.zero_hint"))
        self.buttons["log"].setText(tr("fight.button"))
        self.buttons["arms"].setText(tr("arms.button"))
        self.buttons["arms"].setToolTip(tr("arms.tip"))
        for key in qc.COMMANDS if self.win is not None else ():
            if key in self.buttons:            # package 87B: a button of the block goes into the quick panel too
                quick_drag.source(self.win, self.buttons[key], lambda _pos, k=key: quick_drag.cells(self.win, qc.COMMAND, k))
        kept = bool(self.session.fight_lines())
        self.buttons["log"].setEnabled(kept or c["in_combat"])
        self.buttons["log"].setToolTip(tr("fight.button_tip" if kept else "fight.button_off"))
        self.buttons["rare"].setToolTip(tr("combat.rare_hint"))
        for key in HITS:                       # they work through the resources block (its dialogs and messages)
            self.buttons[key].setVisible(self.win is None or not self.tight and RESOURCES in self.win.board_blocks())
        self.round.setText(tr("combat.round", n=c["round"]) if c["in_combat"] else tr("combat.out"))
        self.round.setVisible(not c["in_combat"])      # package 84: in a fight it stands with the large numbers
        self.pressure.show(tr, c)
        self.defense_row.show(tr, c, self.session)
        self._show_moves(tr, c["in_combat"])
        self.actions_label.setText(tr("combat.actions"))
        self.reactions_label.setText(tr("combat.reactions"))
        self.squares = self._squares("action", c["action_squares"], self.actions_label, "spend_actions",
                                     "return_action", "restore_actions")
        self.reaction_squares = self._squares("reaction", c["reaction_squares"], self.reactions_label,
                                              "spend_reaction", "return_reaction", "restore_reactions")
        self.attack_list.show_rows(tr, self.session)
        n = len(self.attack_list.rows)
        self.attacks_title.setText(tr("combat.attacks"))
        self.buttons[FOLD].setText(tr("layout.act.attacks", n=n))
        self.attacks_title.setVisible(bool(n) and not self.folded)
        self.holder.setVisible(bool(n) and not self.folded)
        self.scroll_area.setVisible(bool(n) and not self.folded)
        self.attack_list.side.setVisible(bool(n) and not self.folded)
        self.buttons[FOLD].setVisible(bool(n) and self.folded)
        self.stale = True

    def _show_moves(self, tr, fight):
        ch = self.session.character
        self.buttons["move"].setText(tr("move.button"))
        self.buttons["ways"].setText("\u25be")
        self.buttons["ways"].setMinimumWidth(self.buttons["ways"].sizeHint().height())     # one sign: a square, not a strip
        self.buttons["ways"].setToolTip(tr("moving.list_tip"))
        if ch is None:                         # its character was just deleted
            self.move_count.hide()
            self.gauge.hide()
            return
        self.buttons["move"].setToolTip(tr("move.tip", n=STEP) + ("" if fight else "\n" + tr("move.no_combat")))
        cg.show(self, tr, fight)
        self.move_count.setVisible(fight)
        self.move_count.setText(tr("move.count", n=ch.moves_round))
        self.move_count.setObjectName("" if ch.moves_round else "muted")
        self.move_count.setToolTip(tr("move.count_tip", n=ch.moves_round, last=ch.moves_last_round))

    def open_gauge(self):
        return cg.menu(self)

    def correct_moves(self):
        ch = self.session.character
        n = self.win.ask_int(self._tr("move.button"), self._tr("move.ask"), ch.moves_round, lo=0)
        return None if n is None else self.run("set_moves", n=n)

    def _squares(self, kind, squares, label, spend, give_back, restore):
        """The squares in groups of CHUNK: the caption stays with the first ones, "Restore" with the last ones."""
        label.setParent(None)
        for g in self.groups[kind]:
            cp.drop_focus(g)
            self.top.removeWidget(g)
            _clear(g.row)
            g.hide()
            g.hide()
            g.setParent(None)
            g.deleteLater()
        out, groups = [], [Group()]
        groups[0].row.addWidget(label)
        label.show()
        for i, (n, spent) in enumerate(squares):
            if i and i % CHUNK == 0:
                groups.append(Group())
            b = QPushButton(str(n))
            b.setObjectName("%s_spent" % kind if spent else "%s_square" % kind)
            b.setProperty("spent", bool(spent))
            b.setToolTip(self._tr("combat.square_return" if spent else "combat.square_spend"))
            if kind == "reaction" and not spent:      # package 79b F: spend, or a free attack
                b.clicked.connect(lambda _=False, at=b: self.open_reaction(at))
            else:
                b.clicked.connect(lambda _=False, s=spent: self.run(give_back if s else spend, n=STEP))
            groups[-1].row.addWidget(b)
            out.append(b)
        r = QPushButton(self._tr("combat.restore"))
        r.setToolTip(self._tr("combat.restore_hint"))
        r.setObjectName("small")
        r.clicked.connect(lambda _=False: self.run(restore))
        groups[-1].row.addWidget(r)
        self.groups[kind] = groups
        at = 2 + (len(self.groups["action"]) if kind == "reaction" else 0)      # after the main button and the movement
        for k, g in enumerate(groups):
            self.top.insertWidget(at + k, g)
            g.show()
        return out

    def open_reaction(self, button):
        """A free reaction square: {"spend": action, record id: action of a free attack with it}."""
        tr, menu = self._tr, self._menu()
        acts = {"spend": menu.addAction(tr("combat.react.spend"))}
        acts["spend"].triggered.connect(lambda _=False: self.run("spend_reaction", n=STEP))
        for rid, name, may, why in rc.free_choices(tr, self.session):
            text = tr("combat.react.free", name=name)
            a = acts[rid] = menu.addAction(text if may else "%s - %s" % (text, why))
            a.setEnabled(may)
            a.setToolTip(why or tr("combat.react.free_tip"))
            a.triggered.connect(lambda _=False, r=rid: rc.free_attack(self.win, self.run, r))
        self.reaction_acts = acts
        self._popup(menu, button)
        return acts

    # ------------------------------------------------------------ commands
    def _result(self, r):
        if not r.ok:
            text = i18n.text_for(r, self.win.lang() if self.win is not None else i18n.BASE)
            cp.say(self.message, text, cp.ERROR)
            if self.win is not None:
                self.win.messages.append(text)
        else:                          # package 52: the warnings of a command (warn, never block) in the message line
            warns = (getattr(r, "info", None) or {}).get("warnings", ())
            from wp.app import ui_data         # package 58 (P8, GP30): the class view warnings too, by names
            cp.say(self.message, "; ".join(ui_data.warning_texts(self.session, self.win.tr, warns))
                   if warns and self.win is not None else "", cp.WARNING)
        self.message.setVisible(bool(self.message.text()))
        cp.outdated(self.message, self.session.character)
        self.changed()
        return r

    def run(self, command, **params):
        return self._result(self.session.dispatch(command, **params))

    def press(self, key):
        if key in HITS:
            return self.win.blocks[RESOURCES].press(HP, key)
        if key == "rest":
            from wp.ui.page_window import open_page
            return None if self.win is None else open_page(self.win, "rest")
        if key == "rare":
            return self.open_rare()
        if key == "arms":                      # package 87B B-1.12
            at = self.buttons[key]
            return arms_menu.open_menu(self.win, self.run, at.mapToGlobal(at.rect().bottomLeft()))
        if key == "ways":
            return self.open_moves()
        if key == FOLD:
            return self.open_attacks()
        if key == "combat":
            return self.run("end_combat" if self.combat["in_combat"] else "start_combat")
        if key == "log":
            return None if self.win is None else fight_log_window.open_log(self.win, self.window())
        r = self.run(COMMANDS[key])
        if key == "mission" and r.ok and self.win is not None:      # package 84 B: what happened to the things
            mission_window.show_result(self.win, r.info, self.window())
        return r

    # ------------------------------------------------------------ the menus
    def _popup(self, menu, button):
        self.menu = menu
        if self.win is not None and not self.win.quiet:
            menu.popup(button.mapToGlobal(button.rect().bottomLeft()))

    def _menu(self):
        menu = QMenu(self)
        menu.setAttribute(Qt.WA_DeleteOnClose)
        menu.setToolTipsVisible(True)
        return menu

    def open_rare(self):
        """The rare things (the owner, package 70): {key: action}; the mission only where the rule set has its wear."""
        if self._tr is None or self.combat is None:
            return {}
        tr, menu, acts = self._tr, self._menu(), {}
        for key, name, tip in RARE:
            if key == "mission" and not self.combat.get("mechanics", {}).get("wear"):
                continue
            acts[key] = menu.addAction(tr(name))
            acts[key].setToolTip(tr(tip) if tip else tr(name))
            acts[key].triggered.connect(lambda _=False, k=key: self.press(k))
        for it in gear_data.parry_weapons(self.session):      # package 93 4.2: a parry with a weapon is a hit on the weapon
            a = acts["parried:" + it.iid] = menu.addAction(tr("combat.parried", name=it.name))
            a.setToolTip(tr("combat.parried_tip"))
            a.triggered.connect(lambda _=False, i=it: item_dialogs.parried(self.win, self.run, i))
        links = rl.links_for(COMBAT)
        if links:
            menu.addSeparator()
        for link in links:                     # package 61: the owner's combat rule document
            a = acts[link.url] = menu.addAction(link.title.replace("&", "&&"))
            a.setProperty(rlu.URL, link.url)
            a.triggered.connect(lambda _=False, u=link.url: rlu.open_url(u))
        rlu.retranslate([a for a in acts.values() if a.property(rlu.URL)], tr)
        self._popup(menu, self.buttons["rare"])
        return acts

    def open_moves(self):
        """The arrow beside "Movement": {id of the way: its action}."""
        if self._tr is None or self.session is None or self.session.character is None:
            return {}
        menu = self._menu()
        acts = moving_menu.fill(menu, self._tr, self.session, self.run)
        self._popup(menu, self.buttons["ways"])
        return acts

    def open_attacks(self):
        """The folded attacks of a small window: {record id: action}, a click = the attack button (use_attack, the roll copied)."""
        if self._tr is None:
            return {}
        menu, acts = self._menu(), {}
        tr_series = self._tr("attack.series") + " %s"
        moment = self.attack_list.moment           # package 87A: the damage of the last attack is here too
        if moment is not None:
            said = "%s: %s" % (moment.name, self._tr("strike.damage", text=st.button_text(self._tr, self.session, moment)))
            acts["damage"] = menu.addAction(said)
            acts["damage"].triggered.connect(lambda _=False: rc.last_damage(self.win, self.run))
            menu.addSeparator()
        for (kind, rid), w in self.attack_list.widgets.items():
            if kind in ("standard", "strip"):      # package 83 E4: a submenu of its own, below; 87A: the ticks
                continue
            texts = [x.text() for k, x in w.items() if k != "copy"]
            a = menu.addAction("  ".join(texts))
            a.setToolTip(next(iter(w.values())).toolTip())
            if kind == "attack":
                acts[rid] = a
                a.setEnabled(w["button"].isEnabled())
                a.triggered.connect(lambda _=False, r=rid: rc.press_attack(self.win, self.run, r))
            else:                                  # package 79b E: a maneuver is copied
                a.setEnabled(w["copy"].isEnabled())
                mid, record = split_key(rid)
                a.triggered.connect(lambda _=False, m=mid, r=record: rc.copy_maneuver(self.win, m, record=r))
        found = sdr.rows(self.session, self._tr)
        if found:
            sub = menu.addMenu(self._tr("std.folded"))
            for row in found:
                a = acts["standard:" + row["id"]] = sub.addAction("%s %+d" % (row["name"], row["number"]))
                a.triggered.connect(lambda _=False, m=row["id"]: rc.copy_standard(self.win, m))
        for i, b in enumerate(self.attack_list.series_buttons):   # the number of the next attack, folded too
            a = acts["series:%d" % i] = menu.addAction(tr_series % b.text())
            a.setCheckable(True)
            a.setChecked(b.isChecked())
            a.triggered.connect(lambda _=False, w=b: w.click())
        self._popup(menu, self.buttons[FOLD])
        return acts
