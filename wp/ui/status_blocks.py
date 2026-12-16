"""The statuses, favourites and reminders blocks of the Classic window (package 34 part 2, Phase 5 step 5;
UI_WISHES "Classic screen v2" point 8).

StatusesBlock: the buffs / statuses / injuries of the statuses view (container entries) with the filter All / Active /
Favorites (combat_logic.filter_entries); each row: the name (a click opens its effects in the Sources dialog), the
duration / charges text, an On / Off button (activate_status / remove_status) and a star (set_status_favorite).
FavoritesBlock: the favourite statuses and abilities (statuses view "favorites"); a click on an ability star removes
it (set_favorite on=False). RemindersBlock: the standing reminders of the character and the one-shot reminders of
this Session (Session.reminders_view; a one-shot one has a dismiss button: Session.dismiss_note).
Every change is a Session command; the blocks read only views (D25).
Package 70 (stage 4): no favourites / no reminders = the block is not there; the reminders are one line "Reminders (n)"
that opens by itself where there is room and by a click where there is none.
"""
from PySide6.QtWidgets import QCheckBox, QHBoxLayout, QLabel, QPushButton, QVBoxLayout, QWidget

from wp.app import favorite_names as fn
from wp.i18n import i18n
from wp.ui import combat_logic as cl
from wp.ui import components as cp
from wp.ui.blocks import Block
from wp.ui.flow_layout import FlowLayout
from wp.ui.sources_dialog import open_sources

STATUS = "status"
ROWS_LEAST = 60                        # px at 100 %: the part of a list that is always there (two rows)
ONE_ROW = 30                           # px at 100 %: one row of favourites / the first reminder
OPEN, FOLDED = " \u25be", " \u25b8"     # the arrows of the reminders line

MANUAL = "manual:"


def manual_conditions(session, sid):
    """The texts of the manual conditions of a status's effects (package 36, decision 7)."""
    st = next((s for s in session.character.statuses if s.sid == sid), None) if session.character else None
    out = []
    for e in (st.effects if st is not None else ()):
        if e.condition.startswith(MANUAL) and e.condition[len(MANUAL):] not in out:
            out.append(e.condition[len(MANUAL):])
    return out


def _clear(lay):
    while lay.count():
        it = lay.takeAt(0)
        if it.widget() is not None:          # hidden and unparented first: a removed widget never paints again
            w = it.widget()
            w.hide()
            w.setParent(None)
            w.deleteLater()
        elif it.layout() is not None:
            _clear(it.layout())


class _Scroll(Block):
    """A block with a scrolling list area under the title (rows rebuilt on refresh)."""

    def __init__(self, pid, item, shell, vertical=True, least=ROWS_LEAST):
        super().__init__(pid, item, shell)
        inner = QWidget()
        inner.setObjectName("list_inner")
        self.list = QVBoxLayout(inner) if vertical else FlowLayout(inner)
        self.list.setContentsMargins(0, 0, 0, 0)
        self.box.addWidget(self.scrolling(inner, least), 1)
        self.message = QLabel()
        self.message.setObjectName("message")
        self.message.setWordWrap(True)
        self.message.hide()
        self.box.addWidget(self.message)
        self._tr, self.session = None, None

    def retranslate(self, tr):
        super().retranslate(tr)
        self._tr = tr
        self._show()

    def refresh(self, session):
        super().refresh(session)
        self.session = session
        self._read()
        self._show()

    def _read(self):
        pass

    def _show(self):
        pass

    def run(self, command, **params):
        r = self.session.dispatch(command, **params)
        if not r.ok:
            text = i18n.text_for(r, self.win.lang() if self.win is not None else i18n.BASE)
            cp.say(self.message, text, cp.ERROR)
            if self.win is not None:
                self.win.messages.append(text)
        else:
            cp.say(self.message, "")
        self.message.setVisible(bool(self.message.text()))
        self.changed()
        return r


class StatusesBlock(_Scroll):
    def __init__(self, pid, item, shell):
        super().__init__(pid, item, shell)
        self.mode = cl.ALL
        self.box.removeWidget(self.title)
        bar = FlowLayout()
        bar.addWidget(self.title)
        self.filters = {}
        for m in cl.MODES:
            b = cp.by_key(QPushButton(), "filter")
            b.setCheckable(True)
            b.setProperty("mode", m)
            b.clicked.connect(self._filter_clicked)    # a bound method, no lambda: no cycle kept past a rebuild
            self.filters[m] = b
            bar.addWidget(b)
        self.add = cp.by_key(QPushButton(), "status_add")
        self.add.clicked.connect(self.open_window)
        bar.addWidget(self.add)
        self.box.insertLayout(0, bar)
        self.entries, self.rows, self.summons, self.summon_rows = (), {}, (), {}

    def _filter_clicked(self):
        return self.set_mode(self.sender().property("mode"))

    def open_window(self):
        """Every status of the catalog and the own ones: the status window (package 56)."""
        from wp.ui.page_window import open_page
        return None if self.win is None or self.session.character is None else open_page(self.win, "statuses")

    def set_mode(self, mode):
        self.mode = mode
        self._show()
        self.changed()

    def _read(self):
        if self.session.character is not None:
            st = self.session.view("statuses")
            self.entries = tuple(st["container"].entries)
            self.summons = tuple(st.get("summons", ()))

    def shown(self):
        return [e.eid for e in cl.filter_entries(self.entries, self.mode)]

    def _show(self):
        if self._tr is None:
            return
        tr = self._tr
        self.add.setText(tr("layout.status.add"))
        for m, b in self.filters.items():
            b.setText(tr("statuses.filter." + m))
            b.setChecked(m == self.mode)
        _clear(self.list)
        self.rows = {}
        if not self.entries and not any(s[3] for s in self.summons):      # one line invites (design 10.1)
            empty = QLabel(tr("layout.status.empty"))
            empty.setObjectName("muted")
            self.list.addWidget(empty)
        for e in cl.filter_entries(self.entries, self.mode):
            row = FlowLayout()
            name = QPushButton(e.name or e.eid)
            name.setObjectName("link")
            name.clicked.connect(lambda _=False, sid=e.eid: self.open_effects(sid))
            key, values = cl.entry_text(e)
            info = QLabel(tr(key, values=values) + (" %d/%d" % tuple(e.charges) if e.charges else ""))
            info.setObjectName("muted")
            row.addWidget(name)
            row.addWidget(info)
            widgets = {"name": name, "info": info}
            if e.kind == STATUS:
                on = QPushButton(tr("statuses.on") if not e.active else tr("statuses.end"))
                on.setObjectName("small")
                on.clicked.connect(lambda _=False, sid=e.eid, a=e.active: self.toggle(sid, a))
                star = QPushButton(tr("statuses.star_on") if e.favorite else tr("statuses.star_off"))
                star.setObjectName("fav_on" if e.favorite else "fav_off")
                star.clicked.connect(lambda _=False, sid=e.eid, f=e.favorite: self.favorite(sid, not f))
                row.addWidget(on)
                row.addWidget(star)
                widgets.update(on=on, star=star)
                if getattr(self.session, "editor_mode", False):   # package 40 P4 (decision 5): editor mode only
                    ed = QPushButton(tr("tabs_page.edit_record"))      # package 41 P2: the generic form
                    ed.setObjectName("small")
                    ed.clicked.connect(lambda _=False, sid=e.eid: self.edit(sid))
                    row.addWidget(ed)
                    widgets["edit"] = ed
                    rm = cp.by_key(QPushButton(tr("tabs_page.remove_taken")), "remove")
                    rm.clicked.connect(lambda _=False, sid=e.eid: self.remove(sid))
                    row.addWidget(rm)
                    widgets["remove"] = rm
                for text in manual_conditions(self.session, e.eid):      # package 36: the manual condition box
                    box = QCheckBox(text)
                    box.setChecked(text in self.session.character.manual_conditions)
                    box.toggled.connect(lambda on, t=text: self.run("set_manual_condition", text=t, on=bool(on)))
                    row.addWidget(box)
                    widgets.setdefault("conditions", {})[text] = box
            if e.kind == STATUS and self.session is not None and self.session.character is not None:
                from wp.ui import tab_logic as tlg            # package 37: the status links on hover
                win = self.win
                danger = cp.danger_color(self.session, win)
                base = tr("statuses.dice", values=(e.per_tick_dice,)) if e.per_tick_dice else ""   # package 44 P3
                base = cl.NL.join(x for x in (base, cl.nominal_tip(tr, e)) if x)            # package 58
                name.setToolTip(tlg.link_tooltip(self.session.view("links"), "status:" + e.eid, tr, danger, base))
            self.rows[e.eid] = widgets
            self.list.addLayout(row)
        self._summons(tr)
        self.list.addStretch(1)

    def _summons(self, tr):
        """Package 49 audit (owner 2026-11-26, RULES/summons.md): an ACTIVE creature in the statuses block: "Prizyv X
        (N raundov)" with rounds, else "Prizyv X"; HP 0 or below is shown red (never removed)."""
        self.summon_rows = {}
        for cid, name, left, active, down in self.summons:
            if not active:
                continue
            key = "statuses.summon_rounds" if left is not None else "statuses.summon"
            lab = QLabel(tr(key, name=name, n=left))
            lab.setObjectName("danger" if down else "muted")
            self.summon_rows[cid] = lab
            self.list.addWidget(lab)

    def toggle(self, sid, active):
        return self.run("remove_status" if active else "activate_status", sid=sid)

    def edit(self, sid):
        """Package 41 P2: the generic form of the status (editor mode only, D40)."""
        if self.win is None:
            return None
        from wp.ui.form_dialog import open_form
        return open_form(self.win, "statuses", sid, title=self._tr("tabs_page.edit_record"))

    def remove(self, sid):
        """Package 40 P4: remove the status with everything it brought (editor mode only, remove_taken)."""
        return self.run("remove_taken", collection="statuses", oid=sid)

    def favorite(self, sid, value):
        return self.run("set_status_favorite", sid=sid, value=bool(value))

    def open_effects(self, sid):
        if self.win is None or self.session.character is None:
            return None
        if not any(s.sid == sid for s in self.session.character.statuses):
            return None                # an injury: no effects view yet
        return open_sources(self.win, "status:" + sid)


class FavoritesBlock(_Scroll):
    def __init__(self, pid, item, shell):
        super().__init__(pid, item, shell, vertical=False, least=ONE_ROW)
        self.favs, self.chips = {"statuses": (), "abilities": ()}, []

    def here(self):
        return bool(self.favs.get("statuses") or self.favs.get("abilities"))

    def _read(self):
        if self.session.character is not None:
            self.favs = dict(self.session.view("statuses")["favorites"])

    def _show(self):
        if self._tr is None:
            return
        _clear(self.list)
        self.chips = []
        for sid in self.favs.get("statuses", ()):
            chip = QLabel(fn.name(self.session, self._tr, "status", sid))
            chip.setObjectName("fav_chip")
            self.list.addWidget(chip)
            self.chips.append(chip.text())
        for key in self.favs.get("abilities", ()):
            kind, _, oid = key.partition(":")
            b = QPushButton(fn.name(self.session, self._tr, kind, oid) + " " + self._tr("statuses.star_on"))
            b.setObjectName("small")
            b.clicked.connect(lambda _=False, k=kind, o=oid: self.run("set_favorite", kind=k, oid=o, on=False))
            self.list.addWidget(b)
            self.chips.append(fn.name(self.session, self._tr, kind, oid))


def action_label(tr, action, target, amount):
    """The button text of a trigger action; a run_command with its own text key trigger.command.<name> uses it."""
    if action == "run_command":
        key = "trigger.command." + str(target)
        own = tr(key, amount=amount, target=target)
        if own != key:
            return own
    return tr("trigger.action." + action, target=target, amount=amount)


def active_tip(tr, hover):
    """Package 49 (owner D-C3: "navesti myshkoj i uvidet' KS, uron tekushchij"): the live numbers of an active."""
    lines = ["%s: %s" % (name, value) for name, value in hover.get("numbers", ())]
    if hover.get("charges") is not None:
        left, mx = hover["charges"]
        lines.append(tr("actives.charges", left=left, max=mx))
    if hover.get("ask"):                       # package 55: what the button launches ("krug N + uyazvimosti")
        base = hover.get("ask_number") or ("", 0)
        lines.append(tr("actives.launch." + hover["ask"], base=base[1]))
    if hover.get("refused"):
        lines.append(tr("reason." + hover["refused"], values=tuple(hover.get("values", ()))))
    return "\n".join(lines)


def ask_label(tr, hover):
    """Package 55: the prompt of an enemy-side number ("Skol'ko uyazvimostej u celi?") with the base number."""
    name, value = hover.get("ask_number") or ("", 0)
    return tr("actives.ask." + hover["ask"], name=name, base=value)


class RemindersBlock(_Scroll):
    def __init__(self, pid, item, shell):
        super().__init__(pid, item, shell, least=ONE_ROW)
        self.box.removeWidget(self.title)
        self.title.hide()
        self.head = QPushButton()              # "Reminders (3)" with an arrow: the whole block folded (design 10.11)
        self.head.setObjectName("link")
        self.head.clicked.connect(self.toggle)
        self.box.insertWidget(0, self.head)
        self.opened = None                     # None = by the room; True / False = the player's click
        self.reads = tuple(self.reads) + ("reminders", "statuses")
        self.data = {"standing": (), "notes": (), "triggers": (), "actives": ()}
        self.trigger_rows = {}
        self.active_buttons = {}

    def _read(self):
        if self.session.character is not None:
            self.data = self.session.reminders_view()

    # ------------------------------------------------------------ the folded line
    def count(self):
        return sum(len(self.data.get(k) or ()) for k in ("standing", "notes", "triggers", "actives"))

    def here(self):
        return bool(self.count() or self.message.text())

    def toggle(self):
        self.opened = self.area.isHidden()
        self.changed()

    def _head_height(self, width):
        words = 0
        if self.message.text():
            words = self.message.heightForWidth(self.room(width)) + self.box.spacing()
        return self.frame_height() + self.head.sizeHint().height() + words

    def least_height(self, width):
        self.measure()
        more = self.least_content(self.room(width)) + self.box.spacing() if self.opened else 0
        return self._head_height(width) + more

    def want_height(self, width):
        if self.opened is False:
            return self._head_height(width)
        return self._head_height(width) + self.box.spacing() + self.content_height(self.room(width))

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self._fold()

    def _fold(self):
        """The list is there when it was opened, or when the block got the room for at least its first line."""
        free = self.height() - self._head_height(self.width()) - self.box.spacing()
        shown = self.opened if self.opened is not None else free >= self.least_content(self.room(self.width()))
        self.area.setMinimumHeight(1)
        self.area.setVisible(bool(shown))
        if self._tr is not None:
            self.head.setText(self._tr("layout.block.reminders") + " (%d)" % self.count() + (OPEN if shown else FOLDED))

    def _status_name(self, sid):
        """Package 56: the name of a status of the sheet (the aftermath reminder names both statuses)."""
        ch = self.session.character if self.session is not None else None
        st = next((s for s in ch.statuses if s.sid == sid), None) if ch is not None else None
        return st.name if st is not None else sid

    def texts(self):
        tr = self._tr
        return [tr(k, values=tuple(v)) for k, v in self.data["standing"] + self.data["notes"]]

    def _show(self):
        if self._tr is None:
            return
        tr = self._tr
        _clear(self.list)
        for k, v in self.data["standing"]:
            lab = QLabel(tr(k, values=tuple(v)))
            lab.setWordWrap(True)
            self.list.addWidget(lab)
        for i, (k, v) in enumerate(self.data["notes"]):
            row = QHBoxLayout()
            lab = QLabel(tr(k, values=tuple(v)))
            lab.setWordWrap(True)
            x = QPushButton(tr("reminders.dismiss"))
            x.setObjectName("small")
            x.clicked.connect(lambda _=False, i=i: self.session.dismiss_note(i))
            row.addWidget(lab, 1)
            row.addWidget(x)
            self.list.addLayout(row)
        self.trigger_rows = {}
        for nid, src, text, action, target, amount, _handled in self.data.get("triggers", ()):
            row = QWidget()                    # a trigger reminder: text, the optional action button, Handled
            hl = QHBoxLayout(row)
            hl.setContentsMargins(0, 0, 0, 0)
            name, ended = self._status_name(target), self._status_name(src.split(":", 1)[-1])   # package 56
            lab = QLabel(tr(text, amount=amount, target=target, name=name, ended=ended))   # a text key or a plain text
            lab.setWordWrap(True)
            hl.addWidget(lab, 1)
            widgets = {"text": lab}
            if action:
                b = QPushButton(action_label(tr, action, name if action == "add_status" else target, amount))
                b.setObjectName("small")
                b.clicked.connect(lambda _=False, n=nid: self.run("run_trigger_action", nid=n))
                hl.addWidget(b)
                widgets["action"] = b
            done = QPushButton(tr("trigger.handled"))
            done.setObjectName("small")
            done.clicked.connect(lambda _=False, n=nid: self.run("set_trigger_handled", nid=n, handled=True))
            hl.addWidget(done)
            widgets["handled"] = done
            drop = cp.by_key(QPushButton(tr("trigger.delete")), "trigger_delete")      # package 58 (GP26)
            drop.clicked.connect(lambda _=False, n=nid: self.run("delete_trigger_note", nid=n))
            hl.addWidget(drop)
            widgets["delete"] = drop
            from wp.app import ui_data
            who = ui_data.note_source(self.session, src)
            lab.setToolTip(tr("trigger.source", name=who) if who else "")
            self.trigger_rows[nid] = widgets
            self.list.addWidget(row)
        self._actives(tr)
        if not (self.data["standing"] or self.data["notes"] or self.data.get("triggers") or self.data.get("actives")):
            lab = QLabel(tr("reminders.empty"))
            lab.setObjectName("muted")
            self.list.addWidget(lab)
        self.list.addStretch(1)
        self._fold()

    def press_active(self, fid, aid, hover, name):
        """Package 55 (owner, Dozhd' magii): an active that depends on an enemy-side number asks it first (a number,
        default 0; closing the prompt cancels); the result line shows "krug N + uyazvimosti V = X"."""
        params = {"fid": fid, "aid": aid}
        ask = hover.get("ask")
        if ask:
            if self.win is None:
                return None
            n = self.win.ask_int(name, ask_label(self.win.tr, hover), 0)
            if n is None:
                return None
            params["asked"] = n
        r = self.run("use_active", **params)
        info = getattr(r, "info", None) or {}
        if r.ok and ask and "asked" in info:
            base, typed, total = info["asked"]
            text = self.win.tr("actives.asked." + ask, base=base, asked=typed, total=total)
            cp.say(self.message, text, cp.ERROR)
            self.message.setVisible(True)
            self.win.messages.append(text)
            self.changed()
        return r

    def _actives(self, tr):
        """Package 49 (D-C3): one button per class ability active; the hover shows its live numbers."""
        self.active_buttons = {}
        for fid, aid, name, text, hover in self.data.get("actives", ()):
            b = QPushButton(name)
            b.setObjectName("small")
            tip = active_tip(tr, hover)
            b.setToolTip((text + "\n" + tip).strip() if text else tip)
            b.setEnabled(not hover.get("refused"))
            b.clicked.connect(lambda _=False, f=fid, a=aid, h=hover, n=name: self.press_active(f, a, h, n))
            self.active_buttons[(fid, aid)] = b
            self.list.addWidget(b)
