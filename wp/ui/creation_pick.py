"""Steps 2 and 3 of the creation window (package 82 B4; the arrangement of package 102, A4-A7): what is chosen is folded to one row with "Change",
below it only what has to be CHOSEN (one choice open at a time), below that what the race / the class gives, as text."""
from PySide6.QtCore import Qt, QTimer
from PySide6.QtWidgets import QGridLayout, QLineEdit, QVBoxLayout, QWidget

from wp.app import creation as cr
from wp.app import creation_facts as cf
from wp.app import creation_rows as rows
from wp.app import creation_view as cv
from wp.app import race_words
from wp.app import ui_data
from wp.i18n import i18n
from wp.ui import auto_scale as asc
from wp.ui import components as cp
from wp.ui import creation_choice as cc
from wp.ui import creation_widgets as cw
from wp.ui import creation_gift as gb
from wp.ui import ns_kit as nk
from wp.ui import ns_look as lk
from wp.ui import popups
from wp.ui.dialogs import chosen_word
from wp.ui.flow_layout import FlowLayout, flow_policy

LIST_WIDTH = 376                       # px of a race / a class in the list at scale 1 (UI): the name and its main numbers
NAME, SHORT, BESIDE = 250, 110, 860    # px of the name of a bonus, letters of a text that is always open, px from which the text stands beside the options
CLOSED = "-"                           # no choice is open


class PickPage(cw.Page):
    """The frame of both steps: the folded row (or the list), the choices, what comes by itself."""

    HEAD = ""                          # "race" / "class"
    shape = None                       # was the page narrow at the last build

    def __init__(self, window):
        super().__init__(window)
        self.unfolded = set()          # the abilities whose text is seen
        self.changing = False          # the list is open over a chosen one
        self.open_group = None         # the choice that is open: None = the first one without an answer
        self.seen = {}                 # {choice: the option whose text is read}
        self.asked = set()             # the questions that stand under an ability already

    def scale(self):
        return asc.number(self.win.main.session)

    def narrow(self):
        return 0 < self.width() < BESIDE * self.scale()

    def resized(self):
        if self.shape is not None and self.narrow() != self.shape:
            QTimer.singleShot(0, self, self.refresh)

    def build(self, lay):
        self.shape, self.asked, self.left_open = self.narrow(), set(), False
        tr, chosen = self.tr, self.chosen()
        if chosen and not self.changing:
            name, facts = self.about(chosen)
            lay.addWidget(cc.Folded(self.scale(), True, tr("creation.steps." + self.HEAD), name, facts, tr("creation.change_pick"), self.reopen, "change"))
            self.fill_card(lay)
        else:
            place = QWidget()
            self.fill_list(FlowLayout(place))
            flow_policy(place)
            lay.addWidget(cw.label(tr("creation.pick_" + self.HEAD), "muted"))
            lay.addWidget(place)
            if chosen:
                lay.addWidget(cw.flow(cw.button(tr("creation.keep_pick"), self.shut, focus="keep")))
        lay.addStretch(1)

    def chosen(self):
        d = self.win.draft[self.HEAD]
        return d.get("id") or d.get("own") and "own"

    def reopen(self):
        self.changing = True
        self.refresh()

    def shut(self):
        self.changing = False
        self.refresh()

    def took(self, do):
        """A race / a class was pressed: it folds again, the choices begin anew."""
        self.changing, self.open_group, self.seen = False, None, {}
        do()

    def choice(self, text, chosen, on, focus, facts=""):
        """The name at the left, its main numbers at the right edge."""
        b = nk.Button(text, "b", look=lk.OPEN)
        b.sign, b.tail = "", facts
        nk.paint(b, "left", True)
        nk.paint(b, "shown", chosen or None)
        b.setAutoDefault(False)
        b.setCheckable(True)
        b.setChecked(chosen)
        b.setProperty(cw.FOCUS, focus)
        b.setAccessibleName("%s, %s" % (text, facts) if facts else text)
        b.setToolTip(facts)
        b.setFixedWidth(int(LIST_WIDTH * self.scale()))
        b.clicked.connect(lambda _=False: QTimer.singleShot(0, b, lambda: self.took(on)))
        return b

    # ------------------------------------------------------------ the choices
    def picks(self, lay, choices):
        """choices = [(key, name, note, done, chosen words, block)]: block(narrow) = the widget of the open one. One is open at a time."""
        tr = self.tr
        if not choices:
            return
        ready = sum(1 for c in choices if c[3])
        self.left_open = ready < len(choices)
        lay.addWidget(cw.label("%s   %s" % (tr("creation.pick_here", n=self.session.character.level), tr("creation.pick_done", n=ready, all=len(choices))), "block_title"))
        now = self.open_group
        if now is None or now != CLOSED and now not in [c[0] for c in choices]:
            now = next((c[0] for c in choices if not c[3]), CLOSED)
        self.shown_group = now
        for key, name, note, done, words, block in choices:
            if key != now:
                word = tr("creation.change_pick" if done else "creation.choose_pick")
                lay.addWidget(cc.Folded(self.scale(), done, name, words or tr("creation.not_picked"), "" if done else note, word,
                                        lambda k=key: self.open_choice(k), "open_" + key))
                continue
            box, inner = cw.frame(name)
            if note:
                inner.addWidget(cw.label(note, "muted"))
            inner.addWidget(block())
            after = [c for c in choices if not c[3] and c[0] != key]
            follow = after[0] if after else None
            on = None if not (done or follow) else cw.button(tr("creation.next_pick", name=follow[1]) if follow else tr("creation.fold_pick"),
                           lambda k=follow[0] if follow else CLOSED: self.open_choice(k), focus="next_pick", small=False, kind=cp.PRIMARY if follow and done else "")
            if on is not None:
                inner.addWidget(cw.flow(on))
            lay.addWidget(box)

    def open_choice(self, key):
        self.open_group = key
        self.refresh()

    def run(self, command, **params):
        r = self.session.dispatch(command, **params)
        if not r.ok:
            self.win.message(i18n.text_for(r, self.win.lang()))
        return r

    def questions(self):
        """{feat id: the question it asks} of the race or the class."""
        return {q[0]: q for q in cv.ability_choices(self.session, self.HEAD)}

    def ask(self, lay, fid):
        """The question of an ability right under its text (a weapon, any skill, a characteristic)."""
        q = self.questions().get(fid)
        if q is None or fid in self.asked:
            return
        self.asked.add(fid)
        tr, (_fid, title, kind, value, values) = self.tr, q
        of = "%s:%s" % (self.HEAD, self.win.draft[self.HEAD].get("id", ""))
        combo = popups.Combo()
        combo.addItem(tr("creation.choose"), "")
        for v, key in values:
            combo.addItem(tr(key) if kind in ("stat", "list") else key if kind in ("weapon", "held") else rows.skill_name(tr, v), v)
        combo.setCurrentIndex(max(0, combo.findData(value)))
        combo.setProperty(cw.FOCUS, "choice_" + fid)
        send = lambda: QTimer.singleShot(0, combo, lambda: self.run("set_ability_choice", fid=fid, value=chosen_word(combo), of=of))      # noqa: E731
        combo.activated.connect(lambda _=0: send())
        if fid in self.session.view("choices")["own"]:                 # package 88: or a word of the player
            combo.setEditable(True)
            combo.setToolTip(tr("choices.own_tip"))
            combo.lineEdit().editingFinished.connect(lambda: chosen_word(combo) != value and send())
        if not value:
            lay.addWidget(cw.label("%s %s: %s" % (cp.KINDS["signs"]["warning"], title, tr("creation.open_choice")), "warning"))
        lay.addWidget(cw.flow(cw.pair(tr("choices.kind." + kind), combo)))

    def unanswered(self, abilities):
        """The names of the abilities of an option whose question is open."""
        found = self.questions()
        return [found[a["id"]][1] for a in abilities if a["id"] in found and not found[a["id"]][3]]

    def told(self, lay, abilities):
        """The whole text of an option: every ability with its name, its text and its question."""
        for a in abilities:
            lay.addWidget(cw.label(self.name_of(a), "row_label"))
            text = race_words.short(race_words.text_of(a), self.name_of(a))      # the name stands above it already
            if text:
                lay.addWidget(cc.Described(self, text))
            self.ask(lay, a["id"])

    def name_of(self, entry):
        return str(entry.get("name") or entry["id"])

    def bonuses(self, lay, entries, tail=lambda e: ""):
        """What comes by itself: the name at the left, a short text always open beside it, a long one behind a press."""
        grid, wide = QGridLayout(), not self.shape
        grid.setColumnStretch(1 if wide else 0, 1)
        row = 0
        for e in entries:
            name, extra = self.name_of(e), tail(e)
            text = race_words.short(race_words.text_of(e), name)
            long = len(text) > SHORT
            said = cc.Described(self, "\n".join(x for x in (extra, text) if x)) if text or extra else None
            if long:
                b = nk.Button(name, "plain", look=lk.OPEN)
                nk.paint(b, "left", True)
                b.setAutoDefault(False)
                b.setProperty(cw.FOCUS, "fold_" + e["id"])
                self.folds(b, said, e["id"])
            else:
                b = cw.label(name, "row_label")
            if wide:
                b.setFixedWidth(int(NAME * self.scale()))
            grid.addWidget(b, row, 0, Qt.AlignTop)
            if said is not None:
                grid.addWidget(said, row if wide else row + 1, 1 if wide else 0)
            row += 1 if wide else 2
            holder = QWidget()
            asks = QVBoxLayout(holder)
            asks.setContentsMargins(0, 0, 0, 0)
            self.ask(asks, e["id"])
            if asks.count():
                grid.addWidget(holder, row, 1 if wide else 0)
                row += 1
            else:
                holder.deleteLater()
        lay.addLayout(grid)

    def folds(self, b, said, eid):
        def turn(on):
            (self.unfolded.add if on else self.unfolded.discard)(eid)
            b.sign = lk.DOWN if on else lk.RIGHT
            said.setVisible(on)
            b.update()
        turn(eid in self.unfolded)
        b.clicked.connect(lambda _=False: turn(eid not in self.unfolded))

    def ability(self, lay, entry, extra=""):
        """The name; a press unfolds its text (package 95.7), the page remembers what is unfolded."""
        name, text = self.name_of(entry), race_words.text_of(entry)
        b = nk.Button(name, "plain", look=lk.OPEN)
        b.tail = extra
        nk.paint(b, "left", True)
        b.setAutoDefault(False)
        b.setProperty(cw.FOCUS, "fold_" + entry["id"])
        lay.addWidget(b)
        if not text:
            b.sign = ""
            return
        said = cc.Described(self, text)
        lay.addWidget(said)
        self.folds(b, said, entry["id"])

    def sign(self, ref):
        """[the mark of a gift] or []."""
        found = gb.mark_of(self.tr, self.win, self.session, ref)
        return [found] if found is not None else []

    def priced(self, lay, kind, entry, of):
        """A paid ability: the price and "Buy" right here (the same purse and receipt as step 4)."""
        tr, price = self.tr, entry.get("price")
        self.ability(lay, entry, tr("creation.price", n=price))
        step = next((s for s in self.session.draft["steps"] if s["params"].get("take") == [kind, entry["id"]]
                     and s["of"] == of and self.session.result(s["key"]).ok), None)
        if step is not None:
            lay.addWidget(cw.flow(cw.label("%s %s" % (cp.KINDS["signs"]["success"], tr("creation.bought")), "success",
                                           False), *self.sign("feats:" + entry["id"]),
                                  cw.button(tr("creation.take_back"), lambda: self.session.remove(step["key"]),
                                            focus="back_" + entry["id"])))
            return
        got = ui_data.take_params(self.session, kind, entry["id"])
        refusal = ui_data.catalog_offer(self.session, kind, entry["id"])["buy"]
        buy = cw.button(tr("creation.buy"), lambda: self.run("catalog_buy", of=of, **got), focus="buy_" + entry["id"],
                        enabled=refusal is None, kind=cp.PRIMARY)
        lay.addWidget(cw.flow(buy, gb.of_purchase(tr, self.win, self.session, "catalog_buy", got, self.send,
                                                  "give_" + entry["id"])))
        if refusal is not None:
            lay.addWidget(cw.label(i18n.text_for(refusal, self.win.lang()), "muted"))


class RacePage(PickPage):
    HEAD = "race"

    def about(self, _chosen):
        rid = self.win.draft["race"].get("id", "")
        if not rid:
            return self.win.draft["race"].get("own", ""), self.tr("creation.own_race")
        return self.race_name(), cf.race_facts(self.tr, self.session, rid)

    def race_name(self):
        return rows.entry_name(self.session, "packs", self.win.draft["race"].get("id", ""))

    def name_of(self, entry):
        return race_words.short(PickPage.name_of(self, entry), self.race_name())

    def fill_list(self, lay):
        tr, current = self.tr, self.win.draft["race"]
        others = False
        for rid, name, mine in cv.races(self.session):
            if not mine and not others:
                others = True
                lay.addWidget(cw.label(tr("creation.other_sets"), "muted"))
            lay.addWidget(self.choice(name, current.get("id") == rid, lambda x=rid: self.session.set_race(x),
                                      "race_" + rid, cf.race_facts(tr, self.session, rid)))
        lay.addWidget(self.choice(tr("creation.own_race"), bool(current.get("own")) and not current.get("id"),
                                  lambda: self.session.set_race(own=self.tr("creation.own_race")), "race_own", tr("creation.fact.own")))

    def fill_card(self, lay):
        tr, current = self.tr, self.win.draft["race"]
        if current.get("own"):
            box, inner = cw.frame()
            lay.addWidget(box)
            inner.addWidget(cw.label(tr("creation.own_race"), "block_title"))
            field = QLineEdit(current["own"])
            field.setProperty(cw.FOCUS, "own_race")
            field.editingFinished.connect(lambda: field.text() != current["own"] and QTimer.singleShot(
                0, lambda: self.session.set_race(own=field.text() or tr("creation.own_race"))))
            inner.addWidget(field)
            inner.addWidget(cw.label(tr("creation.own_race_hint"), "muted"))
            return
        rid = current.get("id", "")
        free, paid = cv.race_abilities(self.session, rid)
        of = "race:" + rid
        self.picks(lay, [self.one_of(c, of) for c in cv.race_data(self.session, "one_of")])
        for choice in cv.race_data(self.session, "copy"):
            box, inner = cw.frame()
            lay.addWidget(box)
            self.copy(inner, choice, of)
        lay.addWidget(cw.label(tr("creation.race_bonuses", name=self.race_name()), "block_title"))
        self.bonuses(lay, free)
        for fid in [f for f in self.questions() if f not in self.asked]:
            self.ask(lay, fid)
        opens = cv.race_trainings(self.session, rid)
        if paid or opens:
            lay.addWidget(cw.label(tr("creation.race_opens"), "block_title"))
        for entry in paid:
            self.priced(lay, "race_abilities", entry, of)
        if opens:
            self.bonuses(lay, [dict(e, name=PickPage.name_of(self, e)) for e in opens])
            lay.addWidget(cw.label(tr("creation.bought_in_training"), "muted"))

    def one_of(self, choice, of):
        """The throw of a race (package 82): one of several, the numbers of the die before the name."""
        taken, options = cv.one_of_taken(self.session, choice), []
        for option in choice["options"]:
            kind, eid = option["entry"].split(":", 1)
            entry = ui_data.catalog_entry(self.session, kind, eid) or {"id": eid}
            options.append((cc.Option(eid, "%d-%d  %s" % (option["from"], option["to"], self.name_of(entry)), "", taken == option["entry"],
                                      lambda lay, e=entry: self.told(lay, [e])), option["entry"]))
        found = dict((o.oid, ref) for o, ref in options)
        name = next((o.name for o, _ref in options if o.chosen), "")
        return ("history", self.tr("creation.history_roll", die=choice["die"]), "", bool(taken), name, lambda: cc.Choice(
            self, [o for o, _ref in options], True, "", lambda o: None if o.chosen else self.take_one(choice, found[o.oid], of), self.shape, "history_"))

    def take_one(self, choice, wanted, of):
        options = [o["entry"].split(":", 1) for o in choice["options"]]
        self.open_group = "history"
        for step in list(self.session.draft["steps"]):
            if step["params"].get("take") in options:
                cr.remove_step(self.session.draft, step["key"])
        self.session.rebuild(tell=False)
        kind, eid = wanted.split(":", 1)
        self.run("catalog_add", of=of, **ui_data.take_params(self.session, kind, eid))

    def copy(self, lay, choice, of):
        tr = self.tr
        holder = ui_data.catalog_entry(self.session, "race_abilities", choice["holder"]) or {}
        lay.addWidget(cw.label(tr("creation.copy_title", name=holder.get("name", choice["holder"])), "block_title"))
        for kind, found in cv.copies(self.session, choice).items():
            for key, name in found:
                lay.addWidget(cw.flow(cw.label("%s %s" % (cp.KINDS["signs"]["success"], name), "success", False),
                                      cw.button(tr("creation.take_back"), lambda k=key: self.session.remove(k),
                                                focus="copy_back_%d" % key)))
            if found:
                continue
            combo = popups.Combo()
            for entry in sorted(cv.listed(self.session, kind), key=lambda e: str(e.get("name", ""))):
                if kind == "race_abilities" and (entry.get("race") == of.split(":")[1] or entry.get("choice")):
                    continue
                combo.addItem(str(entry.get("name") or entry["id"]), entry["id"])
            combo.setProperty(cw.FOCUS, "copy_" + kind)
            lay.addWidget(cw.label(tr("creation.copy_" + kind), "muted"))
            if not combo.count():      # package 90: a rule set without such entries: nothing to press
                lay.addWidget(cw.label(tr("creation.nothing"), "muted"))
                continue
            lay.addWidget(cw.flow(combo, cw.button(tr("creation.take"), lambda c=combo, k=kind: self.take_copy(
                k, c.currentData(), choice["holder"], of), focus="copy_take_" + kind)))

    def take_copy(self, kind, eid, holder, of):
        if self.run("catalog_add", of=of, **ui_data.take_params(self.session, kind, eid)).ok:
            self.run("set_held_by", collection="feats", oid=eid, holder="feat:" + holder, of=of)
