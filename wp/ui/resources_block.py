"""The RESOURCES block of the Classic window (package 33, Phase 5 step 2; UI_WISHES "Classic screen v2" points 3-6).

Top to bottom: HP, balance, spirit, mana (order: data/resources.json), then the class pools (the first three large,
the rest compact in their own scroll area; app settings pool_order / pools_large), the rerolls and the group "Uchyot"
(package 68, wp/ui/account_block.py); a pool stands where its data says (the resources view "pool_info": where). Each row: the label (mana: the
overload chip), the value "cur / max" (over the max in the warning colour, never clamped), the horizontal tube
(wp/ui/tube.py) and the buttons under it. A click on a tube opens the value EDITOR (a correction: "+N" / "-N" /
a number -> adjust_value / set_value; HP: a second field = set_temp_hp). The mechanics are buttons: HP Take damage
(amount + damage type -> take_damage) and Heal (restore), balance Damage to balance (damage_to_balance), spirit /
mana / pools -1 / +1 (adjust_value), mana overload - / + (adjust_value overload); the player's own buttons = the app
quick buttons of group "resource:<id>" (Session.run_quick). Refusals, warnings and reminders show as their i18n text
in the message line under the block (never blocking, no traceback).
Reads only session.view("resources") and the app settings; changes the character only through the Session (D25).
"""
import io
import json
import os

from PySide6.QtCore import QSize, Qt, Signal
from PySide6.QtWidgets import QFrame, QHBoxLayout, QLabel, QPushButton, QScrollArea, QVBoxLayout, QWidget

from wp.app import number_tips as nt
from wp.app import pool_texts as pt
from wp.i18n import i18n
from wp.i18n import numbers as num
from wp.theme import qss
from wp.ui import account_block as ab
from wp.ui import components as cp
from wp.ui import dialogs
from wp.ui import tube_logic as tl
from wp.ui.blocks import Block
from wp.ui.tube import Tube

DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "resources.json")
POOL = "pool"
HP = "hp"
MANA = "mana"
OVERLOAD = "overload"
BALANCE = "balance"
ENERGY_BUTTON = "restore_energy"          # package 47: shown only where the rule set has the energy
STEP = 1                               # the -1 / +1 buttons
MAX_OF = {"hp": "hp_max", "balance": "balance_max", "spirit": "spirit_max", "mana": "mana_max",   # sources (pkg 34)
          "comfort": "comfort_max"}                                   # package 59 (GP28): comfort has Sources now
NO_SOURCES = "no_sources"              # the one-time hint of a maximum 0 without sources (package 35 P1)
VALUE_NAMES = {True: ("value_main", "over_main"), False: ("value", "over_max")}   # the HP number is the biggest (12.2)
TUBE_AIR = 4                           # px of the hit area kept above and under the tube together
ROW_GAP = 2                            # px between the label, the tube and the buttons of one row


def load(path=DATA):
    with io.open(path, encoding="utf-8") as f:
        return json.load(f)


RES = load()


class ClickLabel(QLabel):
    """A text that is clicked; never smaller than the least click area (package 67, addendum 7)."""
    clicked = Signal()
    LEAST = int(qss.load_shell()["min_target"])

    def minimumSizeHint(self):
        return super().minimumSizeHint().expandedTo(QSize(self.LEAST, self.LEAST))

    def sizeHint(self):
        return super().sizeHint().expandedTo(QSize(self.LEAST, self.LEAST))

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.clicked.emit()
        super().mouseReleaseEvent(event)


def _repolish(w, name):
    if w.objectName() != name:
        w.setObjectName(name)
        w.style().unpolish(w)
        w.style().polish(w)


class Row(QWidget):
    """One resource: label (+ chip), value text, tube, buttons."""

    def __init__(self, block, rid, kind, name="", compact=False):
        super().__init__()
        self.block, self.rid, self.kind, self.name, self.compact = block, rid, kind, name, compact
        self.data = {"current": 0, "max": 0, "over_max": False}
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(ROW_GAP)
        top = QHBoxLayout()
        self.label = QLabel(self)
        self.label.setObjectName("" if compact else "row_label")
        self.chip = QLabel(self)
        self.chip.setObjectName("chip")
        self.chip.setVisible(rid == MANA)
        self.value = ClickLabel(self)
        self.value.setObjectName("value")
        self.value.clicked.connect(lambda: block.open_sources(self.rid))     # the max: its sources (package 34)
        self.value.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        self.mark = QLabel(self)           # package 67: the pools and the pain look alike to a colour-blind eye: a sign
        self.mark.setObjectName("mark")
        self.mark.setText(cp.mark(POOL))
        self.mark.setVisible(kind == POOL)
        if not compact:
            top.addWidget(self.mark)
        top.addWidget(self.label)
        top.addWidget(self.chip)
        top.addStretch(1)
        top.addWidget(self.value)
        self.tube = Tube(rid, RES["tokens"].get(kind, POOL))
        self.tube.clicked.connect(block.open_editor)
        self.buttons = QHBoxLayout()
        if compact:                    # one line: name, thin bar with the number, -1 / +1, own buttons
            self.buttons.addWidget(self.mark)
            self.buttons.addWidget(self.label)
            self.buttons.addWidget(self.tube, 1)
        self.button_widgets = {}
        for b in RES["buttons"].get(kind, ()):
            w = cp.by_key(QPushButton(self), b)
            w.clicked.connect(lambda _=False, b=b: block.press(self.rid, b))
            self.button_widgets[b] = w
            self.buttons.addWidget(w)
        self.custom, self.actions, self.action_widgets = {}, (), []
        self.buttons.addStretch(1)
        if compact:
            lay.addLayout(self.buttons)
            self.value.hide()
            self.chip.hide()
        else:
            lay.addLayout(top)
            lay.addWidget(self.tube)
            lay.addLayout(self.buttons)
        self.hint = QFrame(self)          # "no sources - editor mode: click to add" (package 35 P1, hints system)
        self.hint.setObjectName("hint")
        hl = QHBoxLayout(self.hint)
        hl.setContentsMargins(0, 0, 0, 0)
        self.hint_text = ClickLabel(self.hint)
        self.hint_text.setWordWrap(True)
        self.hint_text.clicked.connect(lambda: block.open_sources(self.rid))
        self.hint_button = cp.by_key(QPushButton(self.hint), "understood")
        self.hint_button.clicked.connect(block.dismiss_hint)
        hl.addWidget(self.hint_text, 1)
        hl.addWidget(self.hint_button)
        self.hint.hide()
        lay.addWidget(self.hint)

    def set_custom(self, buttons, session):
        for bid in [b for b in self.custom if b not in dict(buttons)]:
            self.custom.pop(bid).deleteLater()
        for bid, label in buttons:
            if bid not in self.custom:
                w = QPushButton(self)
                w.setObjectName("small")
                w.clicked.connect(lambda _=False, bid=bid: self.block.quick(bid))
                self.custom[bid] = w
                self.buttons.insertWidget(self.buttons.count() - 1, w)
            self.custom[bid].setText(label)

    def set_actions(self, pid, acts):
        """Package 68: one button per action of the resource (two for a both-ways transfer)."""
        tr = self.block.tr
        want = ab.directions(acts)
        names = [pt.label(tr, a, back) for a, back in want]
        if [b.text() for b in self.action_widgets] != names:
            for b in self.action_widgets:
                b.hide()
                b.setParent(None)
                b.deleteLater()
            self.action_widgets = [ab.small_button(self, n, lambda i=i: self._act(pid, i)) for i, n in enumerate(names)]
            for b in self.action_widgets:
                self.buttons.insertWidget(self.buttons.count() - 1, b)
        self.actions = want
        for b, (a, back) in zip(self.action_widgets, want):
            b.setToolTip(pt.action_line(tr, a, back))

    def _act(self, pid, i):
        act, back = self.actions[i]
        return ab.press_action(self.block, pid, act, back)

    def show_data(self, data, tr, overload=0, temp=0, step=0, temp_step=0):
        self.data = dict(data)
        cur, mx = int(data["current"]), int(data["max"])
        self.label.setText(self.name or tr("resource." + self.rid))
        self.value.setText(num.of(cur, mx))
        _repolish(self.value, VALUE_NAMES[self.rid == HP][bool(tl.over_max(cur, mx))])
        if self.rid == MANA:
            self.chip.setText(tr("resources.overload", n=int(overload)))
        self.tube.set_values(cur, mx, temp, step, temp_step)
        for b, w in self.button_widgets.items():
            w.setText(tr("resources.button." + b))


class ResourcesBlock(Block):
    def __init__(self, pid, item, shell):
        super().__init__(pid, item, shell)
        self.win = None
        self.session = None
        self._tr = None
        self.view = None
        self.rows = {}
        self.inner = QWidget()
        self.inner.setObjectName("resources_inner")
        self.main = QVBoxLayout(self.inner)
        self.main.setContentsMargins(0, 0, 0, 0)
        for rid in RES["order"]:
            self.rows[rid] = Row(self, rid, rid)
            self.main.addWidget(self.rows[rid])
        self.large = QVBoxLayout()
        self.main.addLayout(self.large)
        self.compact_box = QWidget()
        self.compact = QVBoxLayout(self.compact_box)
        self.compact.setContentsMargins(0, 0, 0, 0)
        self.compact_scroll = QScrollArea()
        self.compact_scroll.setWidgetResizable(True)
        self.compact_scroll.setWidget(self.compact_box)
        self.compact_scroll.setObjectName("compact_pools")
        self.main.addWidget(self.compact_scroll)
        self.rerolls = ab.RerollRows(self)         # package 68 (Q461): rerolls are resource rows
        self.main.addWidget(self.rerolls)
        self.main.addStretch(1)
        self.account = ab.AccountBox(self)
        self.main.addWidget(self.account)
        for rid in RES["account"]:
            self.rows[rid] = Row(self, rid, rid, compact=True)
            self.account.rows.addWidget(self.rows[rid])
        self.box.addWidget(self.inner, 1)
        self.message = QLabel()
        self.message.setObjectName("message")
        self.message.setWordWrap(True)
        self.box.addWidget(self.message)
        self.pool_ids = ((), (), ())
        self.reroll_data = ()
        self.dialog = None             # the last dialog opened (tests fill it)
        self.colors, self.scale = {}, 1.0

    # ------------------------------------------------------------ wiring
    def attach(self, win):
        self.win = win

    def tr(self, key, **params):
        return self._tr(key, **params) if self._tr else key

    def retranslate(self, tr):
        super().retranslate(tr)
        self._tr = tr
        self._show()

    def refresh(self, session):
        super().refresh(session)
        self.session = session
        self.view = session.view("resources") if session.character is not None else None
        self.reroll_data = session.view("rerolls") if session.character is not None else ()
        self._show()

    def apply_look(self, colors, scale, session):
        """After a settings change: the look and the view again (own quick buttons are app settings)."""
        self.colors, self.scale, self.session = dict(colors), float(scale), session
        if session.character is not None:
            self.view = session.view("resources")
        self._show()

    # ------------------------------------------------------------ pools and the look
    def _pools(self):
        info = self.view["pool_info"]
        every = tuple(self.view.get("pools", ()))
        pools = tuple(p for p in every if info[p[0]]["where"] == pt.RESOURCES)
        account = tuple(p for p in every if info[p[0]]["where"] == pt.ACCOUNT)
        s = self.session
        big, small = tl.split_pools(pools, s.setting("pool_order"), s.setting("pools_large"), RES["large_pools"])
        ids = (tuple(p[0] for p in big), tuple(p[0] for p in small), tuple(p[0] for p in account))
        if ids != self.pool_ids:
            for rid in [r for r in self.rows if r.startswith(POOL + ":")]:
                self.rows.pop(rid).deleteLater()
            for pid, name, _ in big:
                self.rows[POOL + ":" + pid] = Row(self, POOL + ":" + pid, POOL, name)
                self.large.addWidget(self.rows[POOL + ":" + pid])
            for pid, name, _ in small:
                self.rows[POOL + ":" + pid] = Row(self, POOL + ":" + pid, POOL, name, compact=True)
                self.compact.addWidget(self.rows[POOL + ":" + pid])
            for pid, name, _ in account:
                self.rows[POOL + ":" + pid] = Row(self, POOL + ":" + pid, POOL, name, compact=True)
                self.account.rows.addWidget(self.rows[POOL + ":" + pid])
            self.pool_ids = ids
        self.compact_scroll.setVisible(bool(small))
        for pid, name, _ in every:         # a renamed resource and its actions (package 68)
            row = self.rows.get(POOL + ":" + pid)
            if row is not None:
                row.name = name
                row.set_actions(pid, info[pid]["actions"])
        return {POOL + ":" + pid: data for pid, _, data in pools + account}

    def tube_height(self, kind, n_rows):
        """The tube height in px and the mode: resource_size times the scale, shrunk to fit the block when the
        auto-switch is on (big -> medium -> thin bar with the number)."""
        s = self.session
        size = dict(s.setting("resource_size"))
        h = float((size.get(kind) or size.get(POOL))[1]) * self.scale
        w = float((size.get(kind) or size.get(POOL))[0]) * self.scale
        auto = bool(s.setting("resource_autoswitch"))
        if auto and n_rows:
            fit = (self.saved.height() - RES["block_overhead"] * self.scale) / n_rows - RES["row_overhead"] * self.scale
            # package 67: the hit area of the tube takes its height anyway, so the tube is not cut below it
            h = min(h, max(fit, float(self.colors.get("target", 0)) - TUBE_AIR))
        mode = tl.pick_mode(h / self.scale, auto, RES["modes"])
        if mode == "thin":
            h = max(h, RES["thin_min"] * self.scale)
        return w, h, mode

    def _show(self):
        if self._tr is None or self.view is None or self.session is None:
            return
        v, s, tr = self.view, self.session, self._tr
        pools = self._pools()
        style = s.setting("resource_style")
        seg = dict(s.setting("resource_segments"))
        buttons = dict(v.get("buttons", {}))
        n_rows = len(RES["order"]) + len(self.pool_ids[0])
        for rid, row in self.rows.items():
            kind = row.kind
            data = pools.get(rid) if kind == POOL else v[rid]
            if data is None:
                continue
            w, h, mode = self.tube_height(kind, 0 if row.compact else n_rows)
            if row.compact:
                mode = "thin"
            temp = v.get("temp_hp", 0) if rid == HP else tl.above_max(data["current"], data["max"]) \
                if rid in RES["overflow_strip"] else 0
            row.tube.set_look(style, mode, self.colors, w, h)
            row.show_data(data, tr, v.get(OVERLOAD, 0), temp, seg.get(kind, seg.get(POOL, 0)),
                          seg.get("temp_hp", RES["temp_step"]))
            row.value.setVisible(mode != "thin" and not row.compact)
            row.set_custom(buttons.get(rid, ()), s)
            energy = bool(v.get("mechanics", {}).get("energy"))   # package 47: Ranniag shows the balance as energy
            if rid == BALANCE and energy:
                row.label.setText(tr("resource.energy"))
            if ENERGY_BUTTON in row.button_widgets:
                row.button_widgets[ENERGY_BUTTON].setVisible(energy)
            self._empty_hint(row, data)
            self._tip(row, data, v)
        self.rerolls.show_rows(self.reroll_data, tr)
        self.account.show_data(v, tr)
        self.fit_content()

    def fit_content(self):
        """Package 68: a long name (a reroll, a counter) wraps: the block is as high as its content at this width."""
        super().fit_content()
        need = self.layout().totalHeightForWidth(self.width())
        if need > self.height():
            self.setFixedHeight(need)

    def _tip(self, row, data, v):
        """Package 59 (GP28): the hover of a row: the name, "cur / max", the rule, the sources of the maximum."""
        tr = self._tr
        extra = []
        if row.rid == MANA and v.get(OVERLOAD):
            extra.append(tr("tip.overload", n=int(v[OVERLOAD])))
        if row.kind == POOL:               # package 68: the source, when it comes back, the actions
            extra += pt.hover_lines(tr, v["pool_info"][row.rid[len(POOL) + 1:]])
        text = nt.tip(tr, self.session, MAX_OF.get(row.rid, row.rid),
                      num.of(int(data["current"]), int(data["max"])), extra, name=row.label.text())
        for w in (row, row.label, row.value):
            w.setToolTip(text)
        row.chip.setToolTip(tr("tip.overload", n=int(v.get(OVERLOAD, 0))) if row.rid == MANA else "")

    def no_sources(self, rid, data):
        """A maximum of 0 that has no source giving it a value (package 35 P1, owner review 7)."""
        if int(data["max"]) != 0 or self.session is None:
            return False
        number = MAX_OF.get(rid, "pool:" + rid)
        try:
            rows = self.session.view("sources", number=number)["rows"]
        except Exception:              # noqa: BLE001 - a number without a sources view shows no hint
            return False
        return not any(r["value"] for r in rows if r["counted"])

    def _empty_hint(self, row, data):
        show = self.no_sources(row.rid, data) and self.session.hint_visible(NO_SOURCES)
        row.hint_text.setText(self._tr("hint." + NO_SOURCES))
        row.hint_button.setText(self._tr("hint.understood"))
        row.hint.setVisible(show)

    def dismiss_hint(self):
        if self.win is not None:
            return self.win.session_settings("hint_dismiss", hint_id=NO_SOURCES)
        return None

    # ------------------------------------------------------------ commands (only through the Session)
    def say(self, text, state=""):
        cp.say(self.message, text, state)
        if self.win is not None:
            self.win.messages.append(text)

    def _result(self, r):
        lang = self.win.lang() if self.win is not None else i18n.BASE
        if not r.ok:
            self.say(i18n.text_for(r, lang), cp.ERROR)
            return r
        info = dict(r.info or {})
        lines = [self.tr(k, values=tuple(vals)) for k, vals in info.get("reminders", ())]
        lines += [self.tr("warning." + w) for w in info.get("warnings", ())]
        self.say("; ".join(lines), cp.WARNING if info.get("warnings") else "")
        return r

    def run(self, command, **params):
        return self._result(self.session.dispatch(command, **params))

    def quick(self, bid):
        return self._result(self.session.run_quick(bid))

    def press(self, rid, button):
        if button in ("minus", "plus"):
            return self.run("adjust_value", resource=rid, delta=STEP if button == "plus" else -STEP)
        if button == "restore_energy":                 # package 47 (Ranniag exhaustion): 1 BP -> the energy to max
            return self.run("restore_energy")
        if button in ("overload_minus", "overload_plus"):
            return self.run("adjust_value", resource=OVERLOAD, delta=STEP if button == "overload_plus" else -STEP)
        types = tuple(self.view.get("damage_types", ())) if button == "take_damage" else ()
        if types:                      # package 62 (owner 2026-12-14): + ability damage / drain, as points
            from wp.app import ability_hits as ah
            types += tuple(ah.choices(self.tr))
        dlg = dialogs.AmountDialog(self.win, self.tr, self.tr("resources.button." + button), RES["damage_max"], types,
                                   with_note=bool(types))
        dlg.accepted.connect(lambda: self._amount(button, dlg))
        return self._open(dlg)

    def _amount(self, button, dlg):
        amount, dtype = dlg.values()
        from wp.app import ability_hits as ah
        hit = ah.parse(dtype) if button == "take_damage" else None
        if hit is not None:            # package 62: points to the ability (edit_ability), never HP
            return self.ability_hit(hit[1], amount, hit[0], dlg.note_text())
        if button == "take_damage":
            return self.run("take_damage", amount=amount, dtype=dtype)
        if button == "heal":
            return self.run("restore", resource=HP, amount=amount)
        return self.run("damage_to_balance", amount=amount)

    def ability_hit(self, ability, points, kind, note=""):
        """Package 62: ability damage / drain / restore / undrain through edit_ability; the message names it."""
        from wp.app import ability_hits as ah
        if self.session is None or self.session.character is None:
            return None
        r = self.session.dispatch("edit_ability", **ah.params(self.session.character, ability, points, kind, note))
        if not r.ok:
            return self._result(r)
        self.say(ah.hit_text(self.tr, r.info))
        return r

    def open_sources(self, rid):
        """The sources of the resource's maximum (package 34)."""
        from wp.ui.sources_dialog import open_sources
        number = MAX_OF.get(rid, rid)
        if self.win is None or self.session is None or self.session.character is None:
            return None
        try:                            # package 50 (GP10): comfort has no Sources number: the click does nothing
            self.session.view("sources", number=number)
        except Exception:               # noqa: BLE001 - a number without a sources view opens nothing
            return None
        return open_sources(self.win, number)

    def open_editor(self, rid):
        row = self.rows[rid]
        cur = num.of(int(row.data["current"]), int(row.data["max"]))
        temp = str(self.view.get("temp_hp", 0)) if rid == HP else ""
        dlg = dialogs.EditPopup(self.win, self.tr, row.label.text(), cur, rid == HP, temp)
        dlg.accepted.connect(lambda: self.apply_edit(rid, *dlg.texts()))
        return self._open(dlg)

    def apply_edit(self, rid, text, temp_text=""):
        """The editor's texts -> commands: the value field (if typed), then the temp HP field (a plain number)."""
        r = None
        try:
            if text:
                kind, n = tl.parse_edit(text)
                command, params = tl.edit_command(rid, kind, n, self.rows[rid].data["current"])
                r = self.run(command, **params)
                if not r.ok:
                    return r
            if temp_text:
                kind, n = tl.parse_edit(temp_text)
                if kind != tl.SET:
                    raise tl.EditError(temp_text)
                r = self.run("set_temp_hp", value=n)
        except tl.EditError as e:
            self.say(self.tr(e.key, text=e.text), cp.ERROR)
        return r

    def _open(self, dlg):
        self.dialog = dlg
        if self.win is None or not self.win.quiet:
            dlg.open()
        return dlg
