"""The RESOURCES block of the Classic window (package 33, Phase 5 step 2; UI_WISHES "Classic screen v2" points 3-6).

Top to bottom: HP, balance, spirit, mana (order: data/resources.json), then the class pools (the first three large,
the rest compact; app settings pool_order / pools_large), the rerolls and the group "Uchyot" (package 68,
wp/ui/account_block.py); a pool stands where its data says (the resources view "pool_info": where). The whole column
scrolls inside the block when it is too high for the window (package 70). The rows: wp/ui/resource_row.py. A click on a tube opens the value EDITOR (a correction: "+N" / "-N" /
a number -> adjust_value / set_value; HP: a second field = set_temp_hp, and the box of package 74 (Q507): not ticked =
a loss is an ordinary hit, take_hit). A click on the HP number opens it too, its sources by the right button. The mechanics are buttons: HP Take damage
(the damage window of package 73, damage_window.py -> take_hit) and Heal (restore), balance Damage to balance (damage_to_balance), spirit /
mana / pools -1 / +1 (adjust_value), mana overload - / + (adjust_value overload); the player's own buttons = the app
quick buttons of group "resource:<id>" (Session.run_quick). Refusals, warnings and reminders show as their i18n text
in the message line under the block (never blocking, no traceback).
Reads only session.view("resources") and the app settings; changes the character only through the Session (D25).
"""
from PySide6.QtWidgets import QLabel, QVBoxLayout, QWidget

from wp.app import bar_sizes as bs
from wp.app import hit_data as hd
from wp.app import number_tips as nt
from wp.app import pool_texts as pt
from wp.app import ui_data
from wp.i18n import i18n
from wp.i18n import numbers as num
from wp.theme import qss
from wp.ui import account_block as ab
from wp.ui import components as cp
from wp.ui import dialogs
from wp.ui import tube_logic as tl
from wp.ui.bar_tools import BarTools
from wp.ui.blocks import Block
from wp.ui.resource_row import BALANCE, ENERGY_BUTTON, HP, MANA, OVERLOAD, POOL, RES, Row

STEP = 1                               # the -1 / +1 buttons
MAX_OF = {"hp": "hp_max", "balance": "balance_max", "spirit": "spirit_max", "mana": "mana_max",   # sources (pkg 34)
          "comfort": "comfort_max"}                                   # package 59 (GP28): comfort has Sources now
NO_SOURCES = "no_sources"              # the one-time hint of a maximum 0 without sources (package 35 P1)
LEAST = 240                            # px at 100 %: the combat resources always shown, the rest scrolls


class ResourcesBlock(Block):
    THIN = True                        # the lesser rows are one thin line each (the Lite mode: full rows)

    def __init__(self, pid, item, shell):
        super().__init__(pid, item, shell)
        self.win = None
        self.session = None
        self._tr = None
        self.view = None
        self.rows = {}
        inner = QWidget()
        inner.setObjectName("list_inner")
        self.main = QVBoxLayout(inner)
        self.main.setContentsMargins(0, 0, 0, 0)
        self.bars = BarTools(self)         # the thickness of the bars: the editor mode only (package 75)
        self.main.addWidget(self.bars)
        for rid in RES["order"]:
            self.rows[rid] = Row(self, rid, rid)
            self.main.addWidget(self.rows[rid])
        self.large = QVBoxLayout()
        self.main.addLayout(self.large)
        self.compact_box = QWidget()
        self.compact = QVBoxLayout(self.compact_box)
        self.compact.setContentsMargins(0, 0, 0, 0)
        self.main.addWidget(self.compact_box)
        self.rerolls = ab.RerollRows(self)         # package 68 (Q461): rerolls are resource rows
        self.main.addWidget(self.rerolls)
        self.account = ab.AccountBox(self)
        self.main.addWidget(self.account)
        self.main.addStretch(1)
        for rid in RES["account"]:
            self.rows[rid] = Row(self, rid, rid, compact=self.THIN)
            self.account.rows.addWidget(self.rows[rid])
        self.box.addWidget(self.scrolling(inner, LEAST), 1)
        self.message = QLabel()
        self.message.setObjectName("message")
        self.message.setWordWrap(True)
        self.message.hide()
        self.box.addWidget(self.message)
        self.pool_ids = ((), (), ())
        self.reroll_data = ()
        self.dialog = None             # the last dialog opened (tests fill it)
        self.colors = {}

    # ------------------------------------------------------------ wiring
    def set_gap(self, gap):
        super().set_gap(gap)
        for lay in (self.main, self.large, self.compact):
            lay.setSpacing(gap)

    def tr(self, key, **params):
        return self._tr(key, **params) if self._tr else key

    def retranslate(self, tr):
        super().retranslate(tr)
        self._tr = tr
        self._show()

    def refresh(self, session):
        super().refresh(session)
        self.session = session
        cp.outdated(self.message, session.character)      # package 90: "Damage taken" stood through two rests
        self.view = session.view("resources") if session.character is not None else None
        self.reroll_data = session.view("rerolls") if session.character is not None else ()
        self._show()

    def apply_look(self, colors, scale, session):
        """After a settings change: the look and the view again (own quick buttons are app settings)."""
        self.colors, self.session = dict(colors), session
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
                self.rows[POOL + ":" + pid] = Row(self, POOL + ":" + pid, POOL, name, compact=self.THIN)
                self.compact.addWidget(self.rows[POOL + ":" + pid])
            for pid, name, _ in account:
                self.rows[POOL + ":" + pid] = Row(self, POOL + ":" + pid, POOL, name, compact=self.THIN)
                self.account.rows.addWidget(self.rows[POOL + ":" + pid])
            self.pool_ids = ids
        self.compact_box.setVisible(bool(small))
        for pid, name, _ in every:         # a renamed resource and its actions (package 68)
            row = self.rows.get(POOL + ":" + pid)
            if row is not None:
                row.name = name
                row.set_actions(pid, info[pid]["actions"])
                row.set_auto(pid, info[pid]["auto"])
        return {POOL + ":" + pid: data for pid, _, data in pools + account}

    def flask(self, kind):
        """The size of a flask in px: the setting resource_size times the scale. It never shrinks by itself (package 70,
        the owner's answer to Q484); the width is the most a flask takes in a wide column."""
        w, h = bs.size(self.session, kind)
        return float(w) * self.scale, max(1.0, float(h) * self.scale)

    def _show(self):
        if self._tr is None or self.view is None or self.session is None:
            return
        v, s, tr = self.view, self.session, self._tr
        pools = self._pools()
        account = {POOL + ":" + pid for pid in self.pool_ids[-1]}
        self.bars.show_data(tr, s)
        style = s.setting("resource_style")
        seg = dict(s.setting("resource_segments"))
        buttons = dict(v.get("buttons", {}))
        loud = self.win is not None and not qss.is_light(self.win.theme())
        for rid, row in self.rows.items():
            kind = row.kind
            data = pools.get(rid) if kind == POOL else v[rid]
            if data is None:
                continue
            w, h = self.flask(bs.ACCOUNT if rid in RES["account"] or rid in account else kind)
            mode = "thin" if row.compact else "big"
            temp = v.get("temp_hp", 0) if rid == HP else tl.above_max(data["current"], data["max"]) \
                if rid in RES["overflow_strip"] else 0
            row.tube.set_look(style, mode, self.colors, w, h)
            row.set_loud(loud, self.colors, self.scale)
            row.show_data(data, tr, v.get(OVERLOAD, 0), temp, seg.get(kind, seg.get(POOL, 0)),
                          seg.get("temp_hp", RES["temp_step"]))
            row.set_custom(buttons.get(rid, ()), s)
            energy = bool(v.get("mechanics", {}).get("energy"))   # package 47: Ranniag shows the balance as energy
            if rid == BALANCE and energy:
                row.label.setText(tr("resource.energy"))
            if ENERGY_BUTTON in row.button_widgets:
                row.button_widgets[ENERGY_BUTTON].setVisible(energy)
                row.show_under()
            self._empty_hint(row, data)
            self._tip(row, data, v)
        self.rerolls.show_rows(self.reroll_data, tr)
        self.account.show_data(v, tr)
        self.stale = True

    def _tip(self, row, data, v):
        """Package 59 (GP28): the hover of a row: the name, "cur / max", the rule, the sources of the maximum."""
        tr = self._tr
        extra = []
        if row.rid == HP:
            extra.append(tr("tip.hp_click"))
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
        self.message.setVisible(bool(text))
        cp.outdated(self.message, self.session.character if self.session is not None else None)      # package 90
        self.changed()
        if self.win is not None:
            self.win.messages.append(text)

    def _result(self, r):
        lang = self.win.lang() if self.win is not None else i18n.BASE
        if not r.ok:
            self.say(i18n.text_for(r, lang), cp.ERROR)
            return r
        info = dict(r.info or {})
        lines = [self.tr(k, values=tuple(vals)) for k, vals in info.get("reminders", ())]
        lines += ui_data.warning_texts(self.session, self.tr, info.get("warnings", ()))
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
        if button == "take_damage":                    # package 73 (DESIGN_SYSTEM 10.3): the one damage window
            return self.open_damage()
        dlg = dialogs.AmountDialog(self.win, self.tr, self.tr("resources.button." + button), RES["damage_max"])
        dlg.accepted.connect(lambda: self._amount(button, dlg))
        return self._open(dlg)

    def _amount(self, button, dlg):
        amount, _dtype = dlg.values()
        if button == "heal":
            return self.run("restore", resource=HP, amount=amount)
        return self.run("damage_to_balance", amount=amount)

    def open_damage(self, rows=(), where=""):
        from wp.ui.damage_window import open_damage
        if self.win is None or self.session is None or self.session.character is None:
            return None
        self.dialog = open_damage(self.win, RES["damage_max"], self.hit_done, rows, where)
        return self.dialog

    def hit_done(self, r, rows):
        """A hit of the damage window: what it did in words, the warnings after it."""
        text = hd.hit_text(self.tr, rows, vars(r.info["report"]))
        self._result(r)
        warned = self.message.text()
        self.say("; ".join(x for x in (text, warned) if x), cp.WARNING if r.info.get("warnings") else "")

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
        dlg.accepted.connect(lambda: self.apply_edit(rid, *dlg.texts(), as_hit=dlg.as_hit()))
        return self._open(dlg)

    def press_value(self, rid):
        """A click on "current / max": HP -> the editor (package 74, Q507), any other -> the sources of the maximum."""
        return self.open_editor(rid) if rid == HP else self.open_sources(rid)

    def lose_hp(self, n):
        """A loss of n HP by the ordinary rules = the simple hit of the damage window, without a type."""
        rows = ((int(n),),)
        r = self.session.dispatch(hd.COMMAND, rows=rows)
        if r.ok:
            self.hit_done(r, rows)
            return r
        return self._result(r)

    def apply_edit(self, rid, text, temp_text="", as_hit=False):
        """The editor's texts -> commands: the value field (if typed), then the temp HP field (a plain number).
        as_hit (HP, package 74): a loss is an ordinary hit of that number."""
        r = None
        try:
            if text:
                kind, n = tl.parse_edit(text)
                lost = tl.loss(kind, n, self.rows[rid].data["current"]) if as_hit and rid == HP else 0
                command, params = tl.edit_command(rid, kind, n, self.rows[rid].data["current"])
                r = self.lose_hp(lost) if lost else self.run(command, **params)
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
