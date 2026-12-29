"""The favourites and reminders blocks of the Classic window (package 34 part 2, Phase 5 step 5; UI_WISHES "Classic
screen v2" point 8) and what they share with the statuses block (_Scroll, _clear; that block: status_list.py, pkg 72).

FavoritesBlock: the favourite statuses and abilities (statuses view "favorites"); a click on an ability star removes
it (set_favorite on=False). RemindersBlock: the standing reminders of the character and the one-shot reminders of
this Session (Session.reminders_view; a one-shot one has a dismiss button: Session.dismiss_note).
Every change is a Session command; the blocks read only views (D25).
Package 70 (stage 4): no favourites / no reminders = the block is not there; the reminders are one line "Reminders (n)"
that opens by itself where there is room and by a click where there is none.
"""
from PySide6.QtWidgets import QHBoxLayout, QLabel, QPushButton, QVBoxLayout, QWidget

from wp.app import change_text
from wp.app import favorite_names as fn
from wp.app import press_data as pd
from wp.app import quick_more as qm
from wp.app import spell_data as sd
from wp.i18n import i18n
from wp.ui import components as cp
from wp.ui import creature_ref
from wp.ui import run_action as act
from wp.ui.blocks import Block, fresh
from wp.ui.flow_layout import FlowLayout, flow_policy
from wp.ui.sources_dialog import open_sources
from wp.ui.start_strip import StartStrip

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
        cp.outdated(self.message, session.character)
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
        cp.outdated(self.message, self.session.character)      # package 90: a line goes with the next change
        self.changed()
        return r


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


def save_text(tr, save):
    from wp.app import throw_rows
    return throw_rows.save_words(tr, *save)


def active_tip(tr, hover):
    """Package 49 (owner D-C3: "navesti myshkoj i uvidet' KS, uron tekushchij"): the live numbers of an active."""
    lines = ["%s: %s" % (name, value) for name, value in hover.get("numbers", ())]
    if hover.get("charges") is not None:
        left, mx = hover["charges"]
        lines.append(tr("actives.charges", left=left, max=mx))
    if hover.get("save"):                      # package 87B: the save of the enemy and its DC
        lines.append(save_text(tr, hover["save"]))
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
        self.reads = tuple(self.reads) + ("reminders", "statuses", "summons")
        self.data = {"standing": (), "notes": (), "triggers": (), "actives": ()}
        self.strip = None                      # package 83 D3: the strip of the start of a combat, above the list
        self.reads = tuple(self.reads) + ("combat",)
        self.trigger_rows = {}
        self.active_buttons = {}

    def _read(self):
        if self.session.character is not None:
            self.data = self.session.reminders_view()
            if self.session.character.in_combat:       # package 92: they stand in the combat block, twice was too much
                there = {(x[0], x[1]) for g in qm.gauges(self.session) for x in qm.spenders(self.session, g[0])}
                self.data = dict(self.data, actives=tuple(a for a in self.data.get("actives", ()) if (a[0], a[1]) not in there))

    # ------------------------------------------------------------ the folded line
    def count(self):
        return sum(len(self.data.get(k) or ()) for k in ("standing", "notes", "triggers", "actives")) + (sd.casting(self.session) is not None)

    def casting(self):
        """The words of a cast that goes on into the next round (package 99); None = none."""
        found = sd.casting(self.session) if self.session is not None and self._tr is not None else None
        return sd.casting_words(self._tr, found, self.session.setting("language")) if found else None

    def stop_cast(self):
        return self.run("stop_cast")

    def here(self):
        return bool(self.count() or self.message.text() or self.striking())

    def striking(self):
        ch = self.session.character if self.session is not None else None
        return pd.offered(ch)

    def toggle(self):
        self.opened = self.opened is False if self.striking() else self.area.isHidden()
        self.changed()

    def _head_height(self, width):
        words = 0
        if self.message.text():
            words = self.message.heightForWidth(self.room(width)) + self.box.spacing()
        return self.frame_height() + self.head.sizeHint().height() + words

    def least_content(self, room):
        """Rows just made are measured now, not an event later (package 96: 0 px folded a list that had its room)."""
        if self.stale:
            fresh(self.inner)
        return super().least_content(room)

    def least_height(self, width):
        self.measure()
        more = self.least_content(self.room(width)) + self.box.spacing() if self.opened else 0
        if self.striking():                    # the strip is open whole, even with the reminders folded; the rows under it
            more = max(more, self._strip_height(self.room(width)) + self.box.spacing())      # scroll (package 92)
        return self._head_height(width) + more

    def _strip_height(self, room):
        whole, lay = self.content_height(room), self.strip.layout() if self.strip is not None else None
        if lay is None:
            return whole
        edge = self.inner.layout().contentsMargins()
        return min(whole, edge.top() + edge.bottom() + max(lay.totalMinimumSize().height(),
                                                           lay.totalMinimumHeightForWidth(room) if lay.hasHeightForWidth() else 0))

    def want_height(self, width):
        if self.opened is False and not self.striking():
            return self._head_height(width)
        return self._head_height(width) + self.box.spacing() + self.content_height(self.room(width))

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self._fold()

    def _fold(self):
        """The list is there when it was opened, or when the block got the room for at least its first line."""
        free = self.height() - self._head_height(self.width()) - self.box.spacing()
        need = self.least_content(self.room(self.width()))
        if not need and self.count():          # rows just made have no height yet, and 0 px would "fit" everywhere
            need = int(self.area_least * self.scale)
        shown = self.opened if self.opened is not None else free >= need
        self.area.setMinimumHeight(1)
        self.area.setVisible(bool(shown or self.striking()))
        if self._tr is not None:
            self.head.setText(self._tr("layout.block.reminders") + " (%d)" % self.count() + (OPEN if shown else FOLDED))

    def _status_name(self, sid):
        """Package 56: the name of a status of the sheet (the aftermath reminder names both statuses)."""
        ch = self.session.character if self.session is not None else None
        st = next((s for s in ch.statuses if s.sid == sid), None) if ch is not None else None
        return st.name if st is not None else sid

    def act(self, nid, action):
        """The button of a reminder; package 73: a typed change asks for the number first."""
        if action != change_text.TYPED:
            return self.run("run_trigger_action", nid=nid)
        note = next((n for n in self.session.character.trigger_notes if n.nid == nid), None)
        n = self.win.ask_typed(note) if note is not None and self.win is not None else None
        return None if n is None else self.run("run_trigger_action", nid=nid, typed=n)

    def texts(self):
        tr = self._tr
        return [tr(k, values=tuple(v)) for k, v in self.data["standing"] + self.data["notes"]]

    def _show(self):
        if self._tr is None:
            return
        tr = self._tr
        if self.strip is not None:
            self.list.removeWidget(self.strip)
            self.strip.hide()
            self.strip.setParent(None)
            self.strip.deleteLater()
            self.strip = None
        _clear(self.list)
        self.trigger_rows = {}                 # package 94B: their labels were just deleted, also when only the strip is built again
        striking = self.striking()
        if striking:
            self.strip = StartStrip(self)
            self.strip.fill(tr, self.session)
            self.list.addWidget(self.strip)
        if striking and self.opened is False and getattr(self, "home", None) is None:  # folded: only the strip; the left column needs the rows
            self.list.addStretch(1)
            self._fold()
            return
        if self.casting():
            row = QHBoxLayout()
            lab = QLabel(self.casting())
            lab.setWordWrap(True)
            stop = QPushButton(tr("casting.stop_short"))
            stop.setObjectName("small")
            stop.setToolTip(tr("casting.stop_tip"))
            stop.clicked.connect(lambda _=False: self.stop_cast())
            row.addWidget(lab, 1)
            row.addWidget(stop)
            self.list.addLayout(row)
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
        moved = {n.nid for n in pd.notes(self.session.character)} if striking else set()
        for nid, src, text, action, target, amount, _handled in self.data.get("triggers", ()):
            if nid in moved:                   # it stands in the strip
                continue
            row = QWidget()                    # a trigger reminder: text, the optional action button, Handled
            hl = QHBoxLayout(row)
            hl.setContentsMargins(0, 0, 0, 0)
            name, ended = self._status_name(target), self._status_name(src.split(":", 1)[-1])   # package 56
            what = change_text.name(tr, self.session.character, target) if action == change_text.TYPED else target
            lab = QLabel(tr(text, amount=amount, target=what, name=name, ended=ended))   # a text key or a plain text
            lab.setWordWrap(True)
            hl.addWidget(lab, 1)
            widgets = {"text": lab}
            if action:
                shown = name if action == "add_status" else target if action == "run_command" else change_text.name(
                    tr, self.session.character, target)
                b = QPushButton(action_label(tr, action, shown, amount))
                b.setObjectName("small")
                b.clicked.connect(lambda _=False, n=nid, a=action: self.act(n, a))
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
        if not self.count():
            lab = QLabel(tr("reminders.empty"))
            lab.setObjectName("muted")
            self.list.addWidget(lab)
        self.list.addStretch(1)
        self._fold()

    def press_active(self, fid, aid, hover, name):
        """Package 55: run_action.use_active; the line "krug N + uyazvimosti V = X" of an asked number."""
        r, text = act.use_active(self.win, self.run, fid, aid, hover, name)
        if text:
            cp.say(self.message, text, cp.SUCCESS)               # package 77: a counted number had the sign of an error
            self.message.setVisible(True)
            cp.outdated(self.message, self.session.character)
            self.win.messages.append(text)
            self.changed()
        return r

    def _actives(self, tr):
        """Package 49 (D-C3): one button per class ability active; the hover shows its live numbers. Side by side (package 88:
        seven rows of one button drove the attacks out of the window)."""
        self.active_buttons, self.reference_cards, shown, line = {}, [], set(), None
        for fid, aid, name, text, hover in self.data.get("actives", ()):
            b = QPushButton(tr("actives.with_dc", name=name, dc=hover["save"][1]) if hover.get("save") else name)
            b.setObjectName("small")
            tip = active_tip(tr, hover)
            b.setToolTip((text + "\n" + tip).strip() if text else tip)
            b.setEnabled(not hover.get("refused"))
            b.clicked.connect(lambda _=False, f=fid, a=aid, h=hover, n=name: self.press_active(f, a, h, n))
            self.active_buttons[(fid, aid)] = b
            if line is None:
                holder = QWidget()
                line = FlowLayout(holder)
                flow_policy(holder)
                self.list.addWidget(holder)
            line.addWidget(b)
            if fid not in shown:               # package 89A A5: what this ability has out there, under its button
                shown.add(fid)
                for card in creature_ref.refs(self, self.session, fid):
                    self.reference_cards.append(card)
                    self.list.addWidget(card)
                    line = None
