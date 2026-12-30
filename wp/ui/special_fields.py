"""The fields of a special attack (package 83 C4), shared by the window of a record of the character
(ui/special_dialog.py) and by the row of a style in the creation window (ui/group_boxes.py). Short first part: what
with, damage, price, text; the rest under "More". An empty field is "as the weapon". value() gives only the parts of a
record; what the player did not touch is not given back (a form never changes what it did not touch)."""
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (QCheckBox, QFormLayout, QLineEdit, QMenu, QPlainTextEdit, QSpinBox,
                               QToolButton, QWidget)

from wp.app import icons as ic
from wp.app import special_form as sf
from wp.ui import icons as ui_icons
from wp.ui import popups
from wp.ui.create_boxes import EffectsBox, Section
from wp.ui.flow_layout import FlowLayout

MANY = 100000                          # the spin box range (UI, not a rule)
TEXT_ROWS = 3                          # the height of a text box in lines (UI)
USUAL = -1                             # the spin box value of "as usual" (UI)


def _spin(value=0, low=0, high=MANY, special=""):
    box = QSpinBox()
    box.setRange(low, high)
    if special:
        box.setSpecialValueText(special)
    box.setValue(int(value))
    return box


def _combo(pairs, chosen):
    box = popups.Combo()
    for value, text in pairs:
        box.addItem(text, value)
    box.setCurrentIndex(max(0, box.findData(chosen)))
    return box


def _text(value):
    box = QPlainTextEdit(str(value or ""))
    box.setTabChangesFocus(True)
    box.setFixedHeight(box.fontMetrics().lineSpacing() * (TEXT_ROWS + 1))
    return box


def _row(*widgets):
    holder = QWidget()
    lay = FlowLayout(holder)
    lay.setContentsMargins(0, 0, 0, 0)
    for w in widgets:
        lay.addWidget(w)
    return holder


class SpecialFields:
    """Adds its rows to the QFormLayout `form`; `more` is the folded section the caller places."""

    def __init__(self, win, form, data, choices):
        """data: the record as plain data (app/special_form.py); choices: what the lists offer."""
        tr = self.tr = win.tr
        self.win, self.data, self.choices = win, dict(data), choices
        sp = self.sp = dict(data.get("special") or {})
        self.with_what = _combo(choices["with"], data.get("with", sp.get("with_what", "")))
        self.kinds = QToolButton()
        self.kinds.setPopupMode(QToolButton.InstantPopup)
        menu = QMenu(self.kinds)
        self.kinds.setMenu(menu)
        self.kind_actions = {}
        for key, text in choices["kinds"]:
            act = menu.addAction(text)
            act.setCheckable(True)
            act.setChecked(key in sp.get("only_kinds", ()))
            act.toggled.connect(lambda _=False: self.sync())
            self.kind_actions[key] = act
        form.addRow(tr("special.form.with"), _row(self.with_what, self.kinds))
        self.damage_mode = _combo([(v, tr("special.damage." + (v or "weapon"))) for v in sf.DAMAGE_MODES],
                                  sp.get("damage_mode", ""))
        self.dice = QLineEdit(sf.words(tr, sp.get("extra_dice", "")))
        self.dice.setPlaceholderText(tr("special.form.dice_hint"))
        self.dtype = _combo([("", tr("special.form.no_type"))] + [(t, tr("damage_type." + t)) for t in choices["types"]],
                            sp.get("damage_type", ""))
        form.addRow(tr("special.form.damage"), _row(self.damage_mode, self.dice, self.dtype))
        self.balance = _spin(data.get("cost_balance", 0))
        self.balance_all = QCheckBox(tr("special.form.all"))
        self.balance_all.setChecked(bool(sp.get("balance_all")))
        form.addRow(tr("special.form.balance"), _row(self.balance, self.balance_all))
        self.pool = _combo([("", tr("special.form.none"))] + list(choices["pools"]), sp.get("cost_pool", ""))
        self.pool_amount = _spin(sp.get("cost_pool_amount", 0))
        self.pool_all = QCheckBox(tr("special.form.all"))
        self.pool_all.setChecked(bool(sp.get("pool_all")))
        form.addRow(tr("special.form.pool"), _row(self.pool, self.pool_amount, self.pool_all))
        actions = data.get("actions")
        old = int(data.get("cost_actions", 0) or 0)
        self.actions = _spin(actions if actions is not None else old if old > 0 else USUAL, USUAL,
                             special=tr("special.form.usual"))
        form.addRow(tr("special.form.actions"), self.actions)
        self.icon = _combo(sf.icons(tr), data.get("icon", ""))             # package 87B: the picture beside its name
        toks, side = ui_icons.tokens(None, win.session)
        for n in range(1, self.icon.count()):
            self.icon.setItemIcon(n, ui_icons.icon(ic.code_of(self.icon.itemData(n)), toks, side))
        self.icon.setIconSize(ui_icons.size(side))
        form.addRow(tr("special.form.icon"), self.icon)
        self.text = _text(data.get("description", ""))
        form.addRow(tr("special.form.text"), self.text)
        self.more = Section(tr("special.form.more"), False)
        self._more(tr, sp)
        for w in (self.with_what, self.damage_mode, self.pool):
            w.currentIndexChanged.connect(lambda _=0: self.sync())
        for w in (self.balance_all, self.pool_all):
            w.toggled.connect(lambda _=False: self.sync())
        self.sync()
        self.start = self.read()

    def _more(self, tr, sp):
        data, add = self.data, self.more.form.addRow
        self.roll = _combo([(v, tr("special.roll_kind." + (v or "attack"))) for v in sf.ROLLS], sp.get("roll", ""))
        self.to_hit = _spin(data.get("to_hit", 0), -MANY)
        self.damage = _spin(data.get("damage", 0), -MANY)
        self.die_steps = _spin(sp.get("die_steps", 0))
        self.add_str = QCheckBox(tr("special.form.add_str"))
        self.add_str.setChecked(bool(sp.get("add_str")))
        crit = "own" if sp.get("crit_own") else "wider" if sp.get("crit_wider") else ""
        self.crit = _combo([(v, tr("special.crit." + (v or "weapon"))) for v in ("", "wider", "own")], crit)
        self.crit_n = _spin(sp.get("crit_own") or sp.get("crit_wider") or 0)
        self.strikes = _spin(sp.get("strikes", 1), 1, self.choices["max_strikes"])
        self.per_natural = QCheckBox(tr("special.form.per_natural"))
        self.per_natural.setChecked(bool(sp.get("per_natural")))
        self.penalized = _spin(sp.get("strikes_penalized", 0), 0, self.choices["max_strikes"],
                               special=tr("special.form.same"))
        self.no_iterative = QCheckBox(tr("special.form.no_iterative"))
        self.no_iterative.setChecked(bool(sp.get("no_iterative")))
        self.no_advance = QCheckBox(tr("special.form.no_advance"))
        self.no_advance.setChecked(bool(sp.get("no_advance")))
        self.extra_strikes = _spin(sp.get("extra_strikes", 0), 0, self.choices["max_strikes"])
        self.extra_to_hit = _spin(sp.get("extra_to_hit", 0), -MANY)
        self.spirit = _spin(data.get("cost_spirit", 0))
        self.mana = _spin(sp.get("cost_mana", 0))
        self.reactions = _spin(data.get("cost_reactions", 0))
        self.stance = _combo([("", tr("special.form.none"))] + list(self.choices["stances"]), sp.get("stance", ""))
        self.stance_free = QCheckBox(tr("special.form.stance_free"))
        self.stance_free.setChecked(bool(sp.get("stance_free")))
        self.give_pool = _combo([("", tr("special.form.none"))] + list(self.choices["pools"]), sp.get("give_pool", ""))
        self.give_amount = _spin(sp.get("give_amount", 0))
        self.give_balance = _spin(sp.get("give_balance", 0))
        self.give_balance_max = _spin(sp.get("give_balance_max", 0))       # package 86 F2
        status = dict(sp.get("give_status") or {})
        self.statuses = dict(self.choices["statuses"])
        kind = ""
        if status:
            kind = status.get("id") if status.get("id") in self.statuses else sf.OWN_STATUS
        names = [("", tr("special.form.none"))] + [(k, v["name"]) for k, v in self.statuses.items()]
        self.status = _combo(names + [(sf.OWN_STATUS, tr("special.form.own_status"))], kind)
        own = status if kind == sf.OWN_STATUS else {}
        self.own_status = dict(own)
        self.status_name = QLineEdit(str(own.get("name", "")))
        self.status_whom = popups.Combo()                     # package 99: somebody else = the text and the timer
        for w in ("", "others"):
            self.status_whom.addItem(tr("press_status.whom." + (w or "self")), w)
        self.status_whom.setCurrentIndex(max(0, self.status_whom.findData(own.get("whom") or "")))
        self.status_name.setPlaceholderText(tr("special.form.status_name"))
        self.status_rounds = _spin(own.get("full_ticks", 0), 0, special=tr("special.form.until_ended"))
        self.status_attacks = _spin(own.get("attacks", 0), 0, special=tr("special.form.any_attacks"))
        self.status_attacks.setPrefix(tr("special.form.after_attacks"))
        self.status_scope = _combo([(v, tr("special.form.scope_" + (v or "group"))) for v in ("", "any")],
                                   own.get("attack_scope", ""))        # package 84: which attacks count
        self.status_round = QCheckBox(tr("special.form.this_round"))
        self.status_round.setChecked(bool(own.get("this_round")))
        self.status_effects = EffectsBox(self.win, "effects", own.get("effects", ()), tr("special.form.status"))
        self.save = _combo([(v, tr("number." + v) if v else tr("special.form.none")) for v in sf.SAVES],
                           sp.get("save_kind", ""))
        self.dc = QLineEdit(sf.words(tr, sp.get("save_dc", "")))
        self.dc.setPlaceholderText(tr("special.form.dc_hint"))
        self.text_hit = _text(sp.get("text_hit", ""))
        self.moves = QCheckBox(tr("special.form.moves"))                   # package 87A M3, M7
        self.moves.setChecked(bool(data.get("moves")))
        self.own_step = _spin(sp.get("iterative_step", 0), -MANY, 0, special="")
        self.first_free = QCheckBox(tr("special.form.first_free"))
        self.first_free.setChecked(bool(sp.get("first_free")))
        self.targets = QCheckBox(tr("special.form.targets"))
        self.targets.setChecked(bool(sp.get("targets")))
        self.per_hit, self.per_damage = _spin(sp.get("per_use_hit", 0)), _spin(sp.get("per_use_damage", 0))
        self.max_damage = QCheckBox(tr("special.form.max_damage"))
        self.max_damage.setChecked(bool(sp.get("max_damage")))
        self.heals = QCheckBox(tr("special.form.heals"))
        self.heals.setChecked(bool(sp.get("heals")))
        self.if_text = QLineEdit(str(sp.get("if_text", "")))
        self.if_text.setPlaceholderText(tr("special.form.if_hint"))
        self.if_hit, self.if_damage = _spin(sp.get("if_to_hit", 0), -MANY), _spin(sp.get("if_damage", 0), -MANY)
        self.status_moves = QCheckBox(tr("special.form.ends_on_move"))
        self.status_moves.setChecked(bool(own.get("ends_on_move")))
        self.at_start = QCheckBox(tr("special.form.at_start"))
        self.at_start.setChecked(bool(sp.get("at_start")))
        self.pair = QCheckBox(tr("special.form.pair"))                     # package 87B: two weapons of one kind
        self.pair.setChecked(bool(sp.get("pair_kinds")))
        self.pair.setToolTip(tr("special.form.pair_tip"))
        self.pair_less = _spin(sp.get("pair_less", 0))
        self.pair_free, self.pair_full = QCheckBox(tr("special.form.pair_free")), QCheckBox(tr("special.form.pair_full"))
        self.pair_free.setChecked(bool(sp.get("pair_free")))
        self.pair_full.setChecked(bool(sp.get("pair_full_str")))
        add("", self.pair)
        add(tr("special.form.pair_less"), _row(self.pair_less, self.pair_free, self.pair_full))
        add(tr("special.form.roll"), self.roll)
        add(tr("special.form.to_hit"), self.to_hit)
        add(tr("special.form.damage_number"), self.damage)
        add(tr("special.form.die_steps"), self.die_steps)
        add("", self.add_str)
        add(tr("special.form.crit"), _row(self.crit, self.crit_n))
        add(tr("special.form.strikes"), _row(self.strikes, self.per_natural))
        add(tr("special.form.penalized"), self.penalized)
        add("", self.no_iterative)
        add("", self.no_advance)
        add(tr("special.form.own_step"), self.own_step)
        add("", self.first_free)
        add("", self.targets)
        add(tr("special.form.per_use"), _row(self.per_hit, self.per_damage))
        add("", self.max_damage)
        add("", self.heals)
        add(tr("special.form.if"), _row(self.if_text, self.if_hit, self.if_damage))
        add("", self.moves)
        add(tr("special.form.extra"), _row(self.extra_strikes, self.extra_to_hit))
        add(tr("special.form.spirit"), self.spirit)
        add(tr("special.form.mana"), self.mana)
        add(tr("special.form.reactions"), self.reactions)
        add(tr("special.form.stance"), self.stance)
        add("", self.stance_free)
        add(tr("special.form.give_pool"), _row(self.give_pool, self.give_amount))
        add(tr("special.form.give_balance"), self.give_balance)
        add(tr("special.form.give_balance_max"), self.give_balance_max)
        add(tr("special.form.status"), _row(self.status, self.status_name, self.status_rounds, self.status_attacks))
        add(tr("press_status.whom"), self.status_whom)
        add(tr("special.form.scope"), self.status_scope)
        add("", self.status_round)
        add("", self.status_moves)
        add("", self.status_effects)
        add(tr("special.form.save"), _row(self.save, self.dc))
        add(tr("special.form.text_hit"), self.text_hit)
        add("", self.at_start)
        for w in (self.pair, self.pair_free):
            w.toggled.connect(lambda _=False: self.sync())
        for w in (self.crit, self.status, self.save):
            w.currentIndexChanged.connect(lambda _=0: self.sync())
        self.status_attacks.valueChanged.connect(lambda _=0: self.sync())

    def signals(self):
        """Every signal of a change, for the live line."""
        out = [w.currentIndexChanged for w in (self.with_what, self.damage_mode, self.dtype, self.pool, self.roll,
                                                self.crit, self.stance, self.give_pool, self.status, self.save,
                                                self.status_scope, self.icon)]
        out += [w.valueChanged for w in (self.balance, self.pool_amount, self.actions, self.to_hit, self.damage,
                                         self.die_steps, self.crit_n, self.strikes, self.penalized, self.extra_strikes,
                                         self.extra_to_hit, self.spirit, self.mana, self.reactions, self.give_amount,
                                         self.give_balance, self.give_balance_max, self.status_rounds,
                                         self.status_attacks, self.own_step, self.per_hit, self.per_damage,
                                         self.if_hit, self.if_damage, self.pair_less)]
        out += [w.toggled for w in (self.balance_all, self.pool_all, self.add_str, self.per_natural, self.no_iterative,
                                    self.no_advance, self.stance_free, self.at_start, self.status_round, self.moves,
                                    self.first_free, self.targets, self.max_damage, self.heals, self.status_moves, self.pair,
                                    self.pair_free, self.pair_full)]
        out += [w.textChanged for w in (self.dice, self.dc, self.text, self.text_hit, self.status_name, self.if_text)]
        return out + list(a.toggled for a in self.kind_actions.values())

    def sync(self):
        chosen = [self.kind_actions[k].text() for k in self.kind_actions if self.kind_actions[k].isChecked()]
        self.kinds.setText(self.tr("special.form.kinds", list=", ".join(chosen) or self.tr("special.form.all_kinds")))
        self.kinds.setVisible(bool(self.kind_actions) and self.with_what.currentData() not in ("unarmed", "natural"))
        mode = self.damage_mode.currentData()
        for w in (self.dice, self.dtype):
            w.setEnabled(mode in ("plus", "own"))
        self.balance.setEnabled(not self.balance_all.isChecked())
        self.pool_amount.setEnabled(bool(self.pool.currentData()) and not self.pool_all.isChecked())
        self.pool_all.setEnabled(bool(self.pool.currentData()))
        if hasattr(self, "crit"):
            for w in (self.pair_less, self.pair_free, self.pair_full):
                w.setEnabled(self.pair.isChecked() and (w is not self.pair_less or not self.pair_free.isChecked()))
            self.crit_n.setEnabled(bool(self.crit.currentData()))
            own = self.status.currentData() == sf.OWN_STATUS
            for w in (self.status_name, self.status_rounds, self.status_attacks, self.status_effects):
                w.setVisible(own)
            self.more.form.setRowVisible(self.status_scope, own and self.status_attacks.value() > 0)
            self.more.form.setRowVisible(self.status_whom, own)
            self.more.form.setRowVisible(self.status_round, own)
            self.more.form.setRowVisible(self.status_moves, own)
            self.dc.setEnabled(bool(self.save.currentData()))

    def _status(self):
        key = self.status.currentData()
        if not key:
            return {}
        if key != sf.OWN_STATUS:
            return dict(self.statuses[key])
        name = self.status_name.text().strip()
        if not name:
            return {}
        rounds = self.status_rounds.value()
        out = {k: v for k, v in self.own_status.items()      # what the form does not show stays (package 85)
               if k not in ("full_ticks", "attacks", "attack_scope", "this_round", "ends_on_move", "whom")}
        ends = out.get("duration", "")
        out.update(id=sf.OWN_STATUS, name=name, effects=self.status_effects.value()["effects"],
                   duration="ticks" if rounds else ends if ends not in ("", "ticks") else "infinite")
        if rounds:
            out["full_ticks"] = rounds
        if self.status_whom.currentData():
            out["whom"] = self.status_whom.currentData()
        if self.status_attacks.value():
            out["attacks"] = self.status_attacks.value()
            if self.status_scope.currentData():
                out["attack_scope"] = self.status_scope.currentData()
        if self.status_round.isChecked():
            out["this_round"] = True
        if self.status_moves.isChecked():
            out["ends_on_move"] = True
        return out

    def _pair_kinds(self):
        """The kinds of a paired technique: the ticked ones, bare hands, or any one kind."""
        if not self.pair.isChecked():
            return ()
        old = tuple(self.sp.get("pair_kinds") or ())
        ticked = tuple(k for k, a in self.kind_actions.items() if a.isChecked())
        return (sf.UNARMED,) if self.with_what.currentData() == sf.UNARMED else ticked or old or (sf.ANY,)

    def read(self):
        """Everything the fields say now: {record key: value, "special": {...}, "with": the choice of "what with"}."""
        crit = self.crit.currentData()
        special = {
            "only_kinds": tuple(k for k, a in self.kind_actions.items() if a.isChecked()),
            "damage_mode": self.damage_mode.currentData(), "extra_dice": sf.codes(self.tr, self.dice.text()),
            "damage_type": self.dtype.currentData(), "balance_all": self.balance_all.isChecked(),
            "cost_pool": self.pool.currentData(), "cost_pool_amount": self.pool_amount.value(),
            "pool_all": self.pool_all.isChecked(), "roll": self.roll.currentData(), "die_steps": self.die_steps.value(),
            "add_str": self.add_str.isChecked(), "crit_wider": self.crit_n.value() if crit == "wider" else 0,
            "crit_own": self.crit_n.value() if crit == "own" else 0, "strikes": self.strikes.value(),
            "per_natural": self.per_natural.isChecked(), "strikes_penalized": self.penalized.value(),
            "no_iterative": self.no_iterative.isChecked(), "no_advance": self.no_advance.isChecked(),
            "extra_strikes": self.extra_strikes.value(), "extra_to_hit": self.extra_to_hit.value(),
            "cost_mana": self.mana.value(), "stance": self.stance.currentData(),
            "stance_free": self.stance_free.isChecked(), "give_pool": self.give_pool.currentData(),
            "give_amount": self.give_amount.value(), "give_balance": self.give_balance.value(),
            "give_balance_max": self.give_balance_max.value(),
            "give_status": self._status(), "save_kind": self.save.currentData(),
            "save_dc": sf.codes(self.tr, self.dc.text()), "text_hit": self.text_hit.toPlainText().strip(),
            "iterative_step": self.own_step.value(), "first_free": self.first_free.isChecked(),
            "targets": self.targets.isChecked(), "per_use_hit": self.per_hit.value(),
            "per_use_damage": self.per_damage.value(), "max_damage": self.max_damage.isChecked(), "heals": self.heals.isChecked(),
            "if_text": self.if_text.text().strip(), "if_to_hit": self.if_hit.value(),
            "if_damage": self.if_damage.value(), "at_start": self.at_start.isChecked(),
            "pair_kinds": self._pair_kinds(), "pair_less": self.pair_less.value(),
            "pair_free": self.pair_free.isChecked(), "pair_full_str": self.pair_full.isChecked()}
        actions = self.actions.value()
        return {"with": self.with_what.currentData(), "special": special, "moves": self.moves.isChecked(),
                "icon": self.icon.currentData(), "to_hit": self.to_hit.value(),
                "damage": self.damage.value(), "cost_balance": self.balance.value(),
                "cost_spirit": self.spirit.value(), "cost_reactions": self.reactions.value(),
                "actions": None if actions == USUAL else actions, "description": self.text.toPlainText().strip()}

    def value(self):
        """The record keys: of a new record all of them, of an existing one only what was touched; "special" whole."""
        now = self.read()
        fresh = not self.data.get("mid") and not self.data.get("name")
        out = {k: v for k, v in now.items() if k not in ("special", "with") and (fresh or v != self.start[k])}
        if fresh or now["special"] != self.start["special"] or now["with"] != self.start["with"]:
            special = dict(self.sp)
            special.update({k: v for k, v in now["special"].items() if fresh or v != self.start["special"][k]})
            out["special"] = sf.lean(special)
        out["_with"] = now["with"] if fresh or now["with"] != self.start["with"] else None
        return out
