"""The resources of the new main screen (package 94 B.3): one style and one length for each resource the hero HAS: the row (the
colour, the name, arrows, "31 / 42"), the bar under it over the whole width. Under HP "Take damage" and "Heal". Below, in the part
that scrolls: the supplies (what is counted in the harness and on the doll), comfort, the rerolls and the own counters, one row
of 24 px each: the name, an arrow, the number, an arrow.

A press on a number = the card of the resource: a field with Spend / Give back / Set (HP: Damage / Heal / Set), what the former
buttons did (temporary HP, overload, the actions and the rules of a class resource, the own quick buttons), the sources of the
maximum. The commands and the messages are those of wp/ui/resources_block.py."""
from PySide6.QtWidgets import QHBoxLayout, QVBoxLayout, QWidget

from wp.app import class_row as cr
from wp.app import gear_data as gd
from wp.app import main_facts as mf
from wp.app import number_tips as nt
from wp.app import pool_texts as pt
from wp.app import quick_cells as qc
from wp.i18n import numbers as num
from wp.ui import account_block as ab
from wp.ui import ns_card as nc
from wp.ui import hero_memory as hm
from wp.ui import ns_kit as nk
from wp.ui import ns_left as nl
from wp.ui import ns_parts as np
from wp.ui import run_action
from wp.ui import tube_logic as tl
from wp.ui.ns_res_rows import ResRow, SupplyRow
from wp.ui.resource_row import BALANCE, HP, MANA, OVERLOAD, POOL, RES
from wp.ui.resources_block import MAX_OF, STEP, ResourcesBlock

BP, ENERGY, COMFORT, TRAINING = "bp", "energy", "comfort", "training"
FIELD_MOST = RES["damage_max"]
LEAST_COLUMN = 330                     # px at 100 %: the bars, some counters and the buttons at the bottom
LEAST_LOW = 60                         # px at 100 % of the scrolling part that is always there


class NewResources(ResourcesBlock):
    def __init__(self, pid, item, shell):
        super().__init__(pid, item, shell)
        self.message.setParent(None)
        self.old = nk.store(self)
        self.old_inner = self.inner
        self.lines, self.top, self.supply, self.signature = {}, QVBoxLayout(), {}, None
        self.hits = QWidget()
        lay = self.hits_line = QHBoxLayout(self.hits)
        lay.setContentsMargins(0, 0, 0, 0)
        self.take, self.heal = nk.Button("", "b", "danger"), nk.Button("", "b")
        self.take.clicked.connect(lambda _=False: self.open_damage())
        self.heal.clicked.connect(lambda _=False: self.open_card(HP, self.heal))
        lay.addWidget(self.take, 1)
        lay.addWidget(self.heal, 1)
        self.low = QWidget()
        self.low.setObjectName("list_inner")
        self.under = QVBoxLayout(self.low)
        self.under.setContentsMargins(0, 0, 0, 0)
        self.under.setSpacing(0)
        self.head = nk.label("", "title")
        self.switch = np.Strip(self.pick_part, "small")
        self.top_box = QWidget()
        self.top_box.setObjectName("list_inner")
        self.top_box.setLayout(self.top)
        self.top.setContentsMargins(0, 0, 0, 0)
        self.box.addWidget(self.head)
        self.box.addWidget(self.switch)
        self.box.addWidget(self.top_box)
        self.rule = nk.line()
        self.box.addWidget(self.rule)
        self.box.addWidget(self.scrolling(self.low, LEAST_LOW))
        self.log_rule, self.log = nk.line(), nl.FightLog(lambda: self.win.blocks["combat"].press("log"))
        self.box.addWidget(self.log_rule)
        self.box.addWidget(self.log, 1)
        self.gap = QWidget()
        self.gap.setObjectName("list_inner")
        self.box.addWidget(self.gap, 1)
        self.now = nl.NowPossible()
        self.box.addWidget(self.now)
        self.box.addWidget(self.message)
        self.reminders, self.kept = None, False        # kept = the row of the overload is there
        self.switch.hide()
        for w in (self.log_rule, self.log, self.now):
            w.hide()

    # ------------------------------------------------------------ the lower part (package 94B V5)
    def take_reminders(self, block):
        """"Now possible" stands at the bottom of this column; the block of the reminders stays its source."""
        self.reminders = block
        block.home = self

    def show_now(self, entries, open_list):
        self.now.fill(self._tr, entries, open_list)
        self.now.set_scale(self.scale)
        self.stale = True
        self.share_room()

    def pick_part(self, key):
        hm.put(self.win, "screen_left", key)
        self.share_room()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.share_room()

    def arranged(self):
        if self.in_header() != getattr(self, "comfort_away", None) and self._tr is not None and self.view is not None:
            self._show()                       # the header got narrow or wide: the comfort moves
        self.share_room()

    def least_height(self, width):
        return self.frame_height() + round(LEAST_COLUMN * self.scale)

    def want_height(self, width):
        return self.least_height(width)

    def share_room(self):
        """The bars, the counters, the log with what is left; under three lines the title is the switch "Resources / Log"."""
        if self._tr is None or self.session is None or self.session.character is None or self.view is None:
            return
        gap, s = self.box.spacing(), self.session
        fight = bool(s.character.in_combat and s.fight_lines())
        now = self.now.sizeHint().height() + gap if self.now.buttons else 0
        said = self.message.heightForWidth(self.room(self.width())) + gap if not self.message.isHidden() else 0
        free = self.height() - self.frame_height() - now - said
        rows = [r.sizeHint().height() for r in self.lines.values()] + [self.hits.sizeHint().height()]       # the hidden ones too: the switch must not undo itself
        bars = sum(rows) + (len(rows) - 1) * max(0, self.top.spacing()) + gap
        low = self.under.totalSizeHint().height() + gap * 2 + 1 if self.supply else 0
        title = nk.px(self.scale, "title") + gap
        line = nk.px(self.scale, "log_row")
        room = free - title - bars - low - gap * 2 - 1 - self.log.head_height()
        split = fight and room < nl.LEAST_LINES * line
        pick = hm.get(s, "screen_left", "resources") if split else ""
        self.switch.setVisible(split)
        self.head.setVisible(not split)
        self.head.setFixedHeight(nk.px(self.scale, "title"))
        if split:
            self.switch.put((("resources", self._tr("ns.left_resources")), ("log", self._tr("ns.left_log"))), pick)
        for rid, r in self.lines.items():
            r.setVisible(pick != "log" or rid == HP)
        there = bool(self.supply) and pick != "log"
        self.rule.setVisible(there)
        self.area.setVisible(there)
        shown = fight and pick != "resources"
        self.log.setVisible(shown)
        self.log_rule.setVisible(shown)
        self.gap.setVisible(not shown)
        if there:
            most = free - title - bars - gap * 2 - 1 - (self.log.head_height() + nl.LEAST_LINES * line + gap * 2 + 1 if shown else 0)
            self.area.setFixedHeight(max(1, min(self.under.totalSizeHint().height(), most)))

    def set_scale(self, scale, _tight=False):
        nk.margins(self.box, scale)
        self.box.setSpacing(nk.px(scale, "res_gap") - 1)
        self.top.setSpacing(nk.px(scale, "res_gap") - 1)
        self.hits_line.setSpacing(nk.px(scale, "between_x"))
        for r in self.lines.values():
            r.set_scale(scale)
        for w in (self.switch, self.log, self.now):
            w.set_scale(scale)
        self.stale = True

    def set_gap(self, _gap):
        self.set_scale(self.scale)

    # ------------------------------------------------------------ the content
    def _show(self):
        super()._show()
        if self._tr is None or self.view is None or self.session is None or self.session.character is None:
            return
        v, tr, s, scale = self.view, self._tr, self.session, self.scale
        want = self._rows(v)
        ids = tuple((rid, low) for rid, _k, _n, _d, low in want)
        if ids != self.signature:
            self._make(want, ids)
        style, seg = s.setting("resource_style"), dict(s.setting("resource_segments"))
        for rid, kind, name, data, low in want:
            if low:
                continue
            temp = v.get("temp_hp", 0) if rid == HP else 0
            self.lines[rid].show_data(data, name, self.colors, scale, style, self._mark(rid, v), temp,
                                      seg.get(kind, seg.get(POOL, 0)), seg.get("temp_hp", RES["temp_step"]))
            self._hover(rid, kind, name, data, v)
        self.head.setText(tr("layout.block.resources"))
        self.take.setText(tr("resources.button.take_damage"))
        self.heal.setText(tr("resources.button.heal"))
        self._low(want, v)
        self.log.show_data(tr, s)
        self.set_scale(scale)
        self.share_room()

    def _rows(self, v):
        self.comfort_away = self.in_header()
        return self._rows_of(v)

    def _rows_of(self, v):
        """((id, kind, name, data, in the lower part), ...): what the hero has. A maximum and a number of 0 = he has none."""
        tr, s, out = self._tr, self.session, []
        energy = bool(v.get("mechanics", {}).get(ENERGY))
        for rid in RES["order"]:
            d = v[rid]
            if rid == HP or int(d["max"]) or int(d["current"]):
                out.append((rid, rid, tr("resource.energy") if rid == BALANCE and energy else tr("resource." + rid), d, False))
        info = v["pool_info"]
        in_row = cr.pools(s)                       # one thing, one place: the row of the class has them
        pools = [p for p in v.get("pools", ()) if (int(p[2]["max"]) or int(p[2]["current"])) and p[0] not in in_row]
        mine = tuple(p for p in pools if info[p[0]]["where"] == pt.RESOURCES)
        big, small = tl.split_pools(mine, s.setting("pool_order"), s.setting("pools_large"), RES["large_pools"])
        out += [(POOL + ":" + p[0], POOL, p[1], p[2], True) for p in tuple(big) + tuple(small) + tuple(
            p for p in pools if info[p[0]]["where"] == pt.ACCOUNT)]
        for rid in RES["account"]:
            if (int(v[rid]["max"]) or int(v[rid]["current"])) and not (rid == COMFORT and self.in_header()):
                out.append((rid, rid, tr("resource." + rid), v[rid], True))
        return out

    def in_header(self):
        """The comfort stands in the header; a narrow one has no room for it (V4)."""
        head = self.win.blocks.get("identity") if self.win is not None else None
        return head is not None and not getattr(head, "tight", True)

    def _make(self, want, ids):
        nk.clear(self.top, keep=(self.hits,))
        self.lines, self.signature = {}, ids
        for rid, kind, name, _d, low in want:
            if not low:
                self.lines[rid] = r = ResRow(self, rid, kind, name)
                self.top.addWidget(r)
                if rid == HP:
                    self.top.addWidget(self.hits)
        self.hits.show()

    def _mark(self, rid, v):
        """The short mark in a row: temporary HP, the overload, the combat potential: only when not 0."""
        tr = self._tr
        if rid == HP and v.get("temp_hp"):
            return tr("mark.temp", n=v["temp_hp"])
        if rid == BALANCE and int(v[BP]["current"]):
            return tr("mark.bp", n=v[BP]["current"])
        return ""

    def _hover(self, rid, _kind, name, data, v):
        extra = []
        if rid.startswith(POOL + ":"):
            extra += pt.hover_lines(self._tr, v["pool_info"][rid[len(POOL) + 1:]])
        row = self.lines[rid]
        text = nt.tip(self._tr, self.session, MAX_OF.get(rid, rid), num.of(int(data["current"]), int(data["max"])), extra, name=name)
        row.head.setToolTip(text)
        row.tube.setToolTip(text)

    def _low(self, want, v):
        """The scrolling part, written anew only when its rows changed."""
        tr, scale = self._tr, self.scale
        rows = [("item:" + iid, name, now, most) for iid, name, now, most in mf.supplies(self.session.character)]
        rest = [(rid, name, int(d["current"]), int(d["max"])) for rid, _k, name, d, low in want if low]
        rolls = [("reroll:" + str(r[0]), tr("rerolls.resource", name=r[3]), r[4], r[5]) for r in self.reroll_data]
        own = [("count:" + str(cid), name, value, most) for cid, name, value, most in v["counters"]]
        place = cr.overload_place(self.session)
        fight = bool(self.session.character.in_combat)
        self.kept = bool(place == cr.LEFT or fight and self.kept and place != cr.ROW)         # nothing jumps before the end of the fight (V1.6)
        over = [("overload:", tr("class.overload"), int(v[OVERLOAD]), None)] * self.kept
        plain = [("number:" + k, tr("account.%s_word" % k), v["account"][k], None) for k in ab.NUMBERS if v["account"][k] and k != TRAINING]
        parts = [("", over + rest + rolls + own + plain), (tr("supply.title"), rows)]
        ids = tuple((t, tuple(r[0] for r in rs)) for t, rs in parts)
        if getattr(self, "low_ids", None) != ids:
            self.low_ids, self.supply = ids, {}
            nk.clear(self.under)
            first = True
            for title, some in parts:
                if not some:
                    continue
                if not first:
                    self.under.addWidget(nk.line())
                if title:
                    self.under.addWidget(nk.label(title, "title"))
                for key, *_x in some:
                    self.supply[key] = SupplyRow(key, lambda k=key: self.low_card(k), lambda n, k=key: self.low_step(k, n))
                    self.under.addWidget(self.supply[key])
                first = False
            self.under.addStretch(1)
        for _title, some in parts:
            for key, name, now, most in some:
                kind = key.split(":")[0]
                can = {"reroll": (now > 0, now < (most or 0)), "number": (False, False), "overload": (now > 0, True),
                       "item": (now > 0, most is None or now < most)}.get(kind, (True, True))
                self.supply[key].show_data(name, now if most is None else num.of(now, most), scale, can)

    # ------------------------------------------------------------ the lower rows
    def low_step(self, key, n):
        kind, _s, oid = key.partition(":")
        if kind == "item":
            return self.run("change_item_charges", iid=oid, delta=n)
        if kind == "overload":
            self.session.join_next("cell:overload")
            return self.press(MANA, "overload_plus" if n > 0 else "overload_minus")
        if kind == "count":
            return self.run("change_counter", cid=oid, delta=n)
        if kind == "reroll":
            return self.run("restore_reroll" if n > 0 else "spend_reroll", ref=self._ref(oid))
        return self.press(key, "plus" if n > 0 else "minus")

    def _ref(self, oid):
        return next(r[0] for r in self.reroll_data if str(r[0]) == oid)

    def low_card(self, key):
        kind, _s, oid = key.partition(":")
        at = self.supply[key]
        if kind == "overload":
            return self.win.blocks["combat"].attacks_block.overload_card(at)
        if kind == "count":
            return self.counter_card(oid, at)
        if kind == "item":
            return self.item_card(oid, at)
        if kind == "reroll":
            r = next(r for r in self.reroll_data if str(r[0]) == oid)
            tr = self._tr
            return nc.actions(self.win, at, tr("rerolls.resource", name=r[3]),
                              [("use", tr("rerolls.use"), lambda: self.low_step(key, -1))] * bool(r[4])
                              + [("back", tr("rerolls.restore"), lambda: self.low_step(key, 1))] * (r[4] < r[5] and r[6] == ab.MANUAL),
                              tr("rerolls.tip", name=r[3], left=r[4], max=r[5], source=r[2], rule=tr("rerolls.rule." + r[6])))
        if kind == "number":
            from wp.ui.sources_dialog import open_sources
            return open_sources(self.win, oid, at) if oid != "training" else self.win.blocks["tabs"].select("training")
        return self.open_card(key, at)

    def item_card(self, iid, at):
        """A thing that is counted: use it, set the number."""
        tr, win = self._tr, self.win

        def fill(card):
            it = win.session.character.item(iid)
            now, most = mf.counter_of(it)
            card.head(it.name, now if most is None else num.of(now, most))
            if it.note:
                card.note(it.note)
            card.outer.addWidget(card.field("amount", "", lambda: card.answer(self._set_item(card, iid)), str(now)))
            card.button("set", tr("card.set"), lambda: self._set_item(card, iid), keep=True)
            card.rule()
            card.button("use", tr("items.use"), lambda: run_action.use_item(self.run, win.session.character.item(iid), win), kind="primary", enabled=now > 0)
            card.button("open", tr("card.open_thing"), lambda: self.open_thing(iid))
        return nc.show(win, fill, at)

    def open_thing(self, iid):
        """The thing stands on the tab of the things: its row is chosen there."""
        tabs = self.win.blocks.get("tabs")
        if tabs is None:
            return None
        place = self.session.view("items")["gear"]["places"].get(iid)
        tab = {gd.POUCH: "pouch", gd.BASE: "base", gd.BAG: "inventory"}.get(place, "doll")
        tabs.select(tab)
        page = tabs.tab_page(tab)
        at = next((n for n, r in enumerate(getattr(page, "rows", ())) if r and r[0] == iid), None)
        if at is not None and hasattr(page, "select"):
            page.select(at)
        return page

    def _set_item(self, card, iid):
        n = self._number(card)
        return None if n is None else self.session.dispatch("set_item_charges", iid=iid, value=n)

    def _number(self, card, sign=False):
        text = card.fields["amount"].text().strip().replace("\u2212", "-")
        try:
            return int(text)
        except ValueError:
            card.say(self._tr("card.not_a_number", text=text))
            return None

    def counter_card(self, oid, at):
        tr = self._tr
        rows = self.view["counters"]
        cid = next(r[0] for r in rows if str(r[0]) == oid)
        i = [r[0] for r in rows].index(cid)
        _c, name, value, most = rows[i]
        box = self.account
        entries = [("type", tr("card.set"), lambda: box.type_number(cid, name, value, most)),
                   ("edit", tr("account.edit"), lambda: box.edit_counter(cid, name, value, most))]
        entries += [("up", tr("account.up"), lambda: self.run("move_counter", cid=cid, by=-1))] * (i > 0)
        entries += [("down", tr("account.down"), lambda: self.run("move_counter", cid=cid, by=1))] * (i < len(rows) - 1)
        entries += [("delete", tr("account.delete"), lambda: self.run("remove_counter", cid=cid)),
                    ("new", tr("account.add"), box.new_counter)]
        return nc.actions(self.win, at, name, entries)

    # ------------------------------------------------------------ the card of a resource
    def open_editor(self, rid):
        return self.open_card(rid)

    def press_value(self, rid):
        return self.open_card(rid)

    def open_card(self, rid, at=None, more=None):
        """more(card) = what stands under the rest (the way of a cell of the class row)."""
        if self.win is None or self.session is None or self.session.character is None or rid not in self.rows:
            return None
        at = at or (self.lines[rid].head if rid in self.lines else self.supply.get(rid, self))
        return nc.show(self.win, lambda card: (self.fill_card(card, rid), more(card) if more is not None else None), at)

    def fill_card(self, card, rid):
        tr, v = self._tr, self.session.view("resources")
        pid = rid[len(POOL) + 1:] if rid.startswith(POOL + ":") else ""
        data = next(d for p, _n, d in v["pools"] if p == pid) if pid else v[rid]
        name = self.rows[rid].label.text() if rid not in self.lines else self.lines[rid].name.full
        card.head(name, num.of(int(data["current"]), int(data["max"])))
        card.outer.addWidget(card.field("amount", "", lambda: card.answer(self.do_amount(card, rid, "less")), "0"))
        words = ("damage", "heal", "set") if rid == HP else ("spend", "put_back", "set")
        card.line(*[(k, tr("card." + w), lambda k=k: self.do_amount(card, rid, k),
                     {"keep": True, "kind": "primary" if k == "less" else ""})
                    for k, w in zip(("less", "more", "set"), words)])
        if rid == HP:
            temp = card.field("temp", str(v.get("temp_hp", 0)), lambda: card.answer(self._temp(card)))
            card.named(tr("mark.temp_word"), temp)
        if rid == MANA:
            card.line(("overload_minus", tr("resources.button.overload_minus"), lambda: self.press(rid, "overload_minus"), {"keep": True}),
                      ("overload_plus", tr("resources.button.overload_plus"), lambda: self.press(rid, "overload_plus"), {"keep": True}))
        if rid == BALANCE:
            card.row(tr("resource.bp"), num.of(int(v[BP]["current"]), int(v[BP]["max"])))
            card.button("damage_to_balance", tr("resources.button.damage_to_balance"), lambda: self.open_damage(where=BALANCE),
                        tip=tr("resources.hint.damage_to_balance"))
            if v.get("mechanics", {}).get(ENERGY):
                card.button("restore_energy", tr("resources.button.restore_energy"), lambda: self.press(rid, "restore_energy"))
        if pid:
            self._pool_buttons(card, pid, v["pool_info"][pid])
        custom = dict(v.get("buttons", {})).get(rid, ())
        for bid, label in custom:
            card.button("own:" + bid, label, lambda b=bid: self.quick(b), keep=True)
        if self.sources_of(rid) is not None:
            card.rule()
            card.button("sources", tr("card.sources"), lambda: self.open_sources(rid))
        if not self.win.quiet:
            card.fields["amount"].setFocus()

    def _pool_buttons(self, card, pid, info):
        tr = self._tr
        for i, (a, back) in enumerate(ab.directions(info["actions"])):
            card.button("act:%d" % i, pt.label(tr, a, back), lambda a=a, b=back: ab.press_action(self, pid, a, b), tip=pt.action_line(tr, a, back))
        for f, a in cr.in_card(self.session, pid):            # the other buttons of the mechanism (package 94B V1.9)
            hover = qc.active_hover(self.session, f, a)
            card.button("active:" + a.aid, a.name, lambda f=f, a=a, h=hover: run_action.use_active(self.win, self.run, f.fid, a.aid, h, a.name),
                        enabled=not hover.get("refused"), tip=a.text)
        for cause, on in info["auto"]:
            card.button("rule:" + cause, tr("pool.auto." + cause), checked=on, keep=True,
                        do=lambda c=cause, v=on: self.run("set_pool_rule", pid=pid, rule=c, on=not v))

    def sources_of(self, rid):
        try:
            return self.session.view("sources", number=MAX_OF.get(rid, rid))
        except Exception:              # noqa: BLE001 - a number without sources has no button
            return None

    def _temp(self, card):
        text = card.fields["temp"].text().strip()
        return self.run("set_temp_hp", value=int(text)) if text.isdigit() else card.say(self._tr("card.not_a_number", text=text))

    def do_amount(self, card, rid, how):
        """less = damage (HP) or spent, more = healed or given back, set."""
        n = self._number(card)
        if n is None:
            return None
        if how == "set":
            command, params = tl.edit_command(rid, tl.SET, n, self.rows[rid].data["current"])
            r = self.session.dispatch(command, **params)
        elif rid == HP:
            r = self.lose_hp(abs(n)) if how == "less" else self.run("restore", resource=HP, amount=abs(n))
        else:
            r = self.session.dispatch("adjust_value", resource=rid, delta=(-abs(n) if how == "less" else abs(n)) * STEP)
        if r.ok:
            self._result(r) if rid != HP or how == "set" else None
            card.close()
            return None
        return r

    def open_damage(self, rows=(), where=""):
        if self.win is None or self.session is None or self.session.character is None:
            return None
        from wp.ui.damage_window import open_damage
        self.dialog = open_damage(self.win, FIELD_MOST, self.hit_done, rows, where)
        return self.dialog

    def press(self, rid, button):
        if button == "damage_to_balance":
            return self.open_damage(where=BALANCE)
        return super().press(rid, button)
