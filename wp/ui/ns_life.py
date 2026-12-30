"""Injuries, Drives and Narrative of the new main screen. Injuries (package 95.5): rows with their folded text and only the buttons a row
has. Drives and Narrative (package 100, the drawing ergo/ux11_drives.html): every type of a drive with the strip 0-5, a press on a digit goes to
that level; the notes in one list with headings. The rules: RULES/narrative.md; what the rows are: wp/app/story_rows.py."""
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QSpinBox, QVBoxLayout

from wp.app import injury_words, org_data, ui_data
from wp.app import story_rows as sr
from wp.i18n import numbers as num
from wp.ui import components as cp
from wp.ui import hero_memory as hm
from wp.ui import ns_card as nc
from wp.ui import ns_kit as nk
from wp.ui import ns_look as lk
from wp.ui import ns_parts as np
from wp.ui.ns_rows import HeroRows
from wp.ui.shell_data import SHELL
from wp.ui.skins.sheet import Sheet
from wp.ui.tab_narrative import COLLECTION, ORGS, TEXT_FIELD, NarrativePage
from wp.ui.tab_pages import EDIT, REMOVE, SEVERITIES, DrivesPage, InjuriesPage


class NewInjuries(HeroRows, InjuriesPage):
    def __init__(self, block):
        super().__init__(block)
        for w in (self.downtime, self.drain_title, self.drains, self.drain_button, self.severity):
            w.setParent(self.away)

    def show_drains(self, tr, v):
        super().show_drains(tr, v)
        for w in (self.drain_title, self.drains, self.drain_button):
            w.setParent(self.away)

    def content(self, tr, s):
        words = {sv: tr("tabs_page.severity." + sv) for sv in SEVERITIES}
        self.title(tr("tabs_page.injuries.take"))
        have, need = s.character.trauma, {sv: injury_words.price(sv) for sv in SEVERITIES}
        self.kept["take"] = self.buttons_line([(sv, tr("ns.life.take", name=words[sv].capitalize(), n=need[sv]), lambda sv=sv: self.take(sv), {
            "enabled": have >= need[sv], "tip": "" if have >= need[sv] else tr("ns.train.short", have=have, need=need[sv])}) for sv in SEVERITIES])
        self.title(tr("ns.life.injuries", n=len(self.rows)))
        records = {j.jid: j for j in s.character.injuries}
        for row in self.rows:
            jid, name, sev, rating, permanent, _charges = row
            text = "\n".join(x for x in (getattr(records[jid], "text", ""), tr("tabs_page.injuries.heal_hint_permanent" if permanent else "tabs_page.injuries.heal_hint",
                                                                                 name=words.get(name, name), rl=rating)) if x)
            said = words.get(sev, sev) if words.get(name, name) != words.get(sev, sev) else ""
            on = self.row(jid, words.get(name, name), nk.DOT.join(x for x in (said, tr("ns.life.for_ever") if permanent else tr("ns.life.rating", n=rating)) if x), text,
                     lambda j=jid: [self.by_press("heal", tr("tabs_page.injuries.heal")), self.by_press("effects", tr("tabs_page.injuries.effects")),
                              ("status", tr("ns.life.status"), lambda: self.pick_status(j), {"tip": tr("ns.life.status_tip")})] + self.editor(tr))
            on.setToolTip(tr("ns.life.rating_tip"))
            if jid in self.unfolded:                   # package 101, B9: what it is, written now or later
                self.kept[jid]["about"] = self.field(records[jid].text, lambda words, j=jid: self.keep_text(j, words), tr("ns.life.about"))
        if not self.rows:
            self.note(tr("tabs_page.injuries.empty"))
        if self.drain_rows:
            self.title(tr("tabs_page.injuries.drain_title"))
            from wp.app import ability_hits as ah
            for a, n, at, text in self.drain_rows:
                self.row("drain:" + a, tr("stat." + a), num.plain(-n), nk.DOT.join(x for x in (ah.when_text(at), text) if x),
                         lambda a=a: [("undrain", tr("tabs_page.injuries.drain_remove"), lambda a=a: self.undrain(a), {"tip": tr("tabs_page.injuries.drain_remove_hint")})])

    def take(self, severity):
        """Taken at once; its row stands open with the field of the description."""
        r = self.run("add_injury", severity=severity)
        if r is not None and r.ok:
            jid = self.session.character.injuries[-1].jid
            self.unfolded.add(jid)
            self._show()
            if jid in self.kept and "about" in self.kept[jid] and not self.block.win.quiet:
                self.kept[jid]["about"].setFocus()
        return r

    def keep_text(self, jid, words):
        old = next((j.text for j in self.session.character.injuries if j.jid == jid), None)
        return None if old is None or old == words else self.run("set_injury_text", injury_id=jid, text=words)

    def pick_status(self, jid):
        """A status of the catalog that stays on the hero while the injury is there."""
        tr = self._tr
        found = [
            (name, eid) for eid, name, _layer in sorted(ui_data.catalog_rows(self.session, "statuses"), key=lambda r: r[1].lower())]
        return nc.actions(self.block.win, self.kept[jid]["status"], tr("ns.life.status"), [
            (eid, name, lambda e=eid: self.run("apply_status", entry=ui_data.catalog_entry(self.session, "statuses", e), **injury_words.held(jid))) for name, eid in found])

    def undrain(self, ability):
        from wp.app import ability_hits as ah
        from wp.ui import tab_abilities as tab
        return tab.open_hit(self, ah.UNDRAIN, ability)


class NewDrives(HeroRows, DrivesPage):
    LOW = (("own", False),)
    WIDTHS = {"name": 134, "digit": 26}            # px at 100 % (the drawing)

    def content(self, tr, s):
        v = s.view("notebook")["drive_summary"]
        free = s.editor_mode
        self.pair(tr("ns.drive.points", have=v["distributed"], total=v["start_points"]), tr("ns.drive.comfort", n=s.character.comfort_current))
        self.note(tr("ns.drive.free") if free else tr("ns.drive.price", up=v["up_cost"], down=v["down_cost"]))
        self.drives = {r.key: r for r in sr.drives(s, self.block.win.lang())}
        for r in self.drives.values():
            self.drive(tr, s, r, v["max"])

    def drive(self, tr, s, r, most):
        scale, on = lk.INK["scale"], r.key in self.unfolded
        name = nk.Button(r.name, "b", look=lk.OPEN)
        name.sign = lk.DOWN if on else lk.RIGHT
        nk.paint(name, "left", True)
        nk.paint(name, "shown", on or None)
        name.setToolTip(r.about)
        name.setFixedWidth(round(self.WIDTHS["name"] * scale))
        for signal in (name.clicked, name.asked):
            signal.connect(lambda *_a: self.turn(r.key))
        strip = np.Levels(lambda level: self.go(r.key, level))
        strip.put([(n, str(n)) for n in range(most + 1)], r.level)
        strip.set_scale(scale)
        strip.setFixedWidth(round(self.WIDTHS["digit"] * scale) * (most + 1))
        for n, b in strip.parts.items():
            cost, enough = sr.price(s, r.level, n)
            b.setEnabled(enough)
            if n != r.level:
                b.setToolTip(tr("ns.drive.free") if s.editor_mode else tr("ns.drive.cost" if enough else "ns.drive.short", n=cost, have=s.character.comfort_current))
        key, tone = sr.missing(r.view)
        word = nk.Elided(tr("ns.drive.word." + key) if key else "", "line")
        nk.paint(word, "tone", tone)
        line = self.beside(name, (strip,))
        line.layout().setStretch(0, 0)
        line.layout().addWidget(word, 1)
        self.lines.addWidget(line)
        self.kept[r.key] = {"name": name, "levels": strip, "word": word}
        if on:
            self.inside(tr, s, r)

    def inside(self, tr, s, r):
        """The unfolded row: the taboo, the quest, what the level gives and asks, the note of the level."""
        box, outer, kept, v = Sheet(), self.lines, self.kept[r.key], r.view
        box.setObjectName("block")
        self.lines = QVBoxLayout(box)
        nk.margins(self.lines, lk.INK["scale"])
        self.lines.setSpacing(outer.spacing())
        self.note(tr("ns.drive.taboo"))
        kept["taboo"] = self.field(v.get("principle", ""), lambda text: self.keep_taboo(r.key, text))
        state = v.get("quest_state", sr.NONE)
        if v.get("quest_allowed") or state != sr.NONE or v.get("quest"):
            self.note(tr("ns.drive.quest", state=tr("choice.quest_state." + state)))
            kept["quest"] = self.field(v["quest"], lambda text: self.keep_quest(r.key, text), tr("ns.drive.quest_text"))
            kept.update(self.buttons_line(self.quest_buttons(tr, r, state, kept["quest"])))
            for key in ("take", "close"):
                if key in kept:
                    cp.kind(kept[key], cp.PRIMARY)
        for key, said in (("gives", (v.get("bonus_text"),)), ("asks", (v.get("obligation_text", sr.NOTHING_YET), v.get("penalty_text")))):
            words = " ".join(tr(k) for k in said if k)
            if words:
                kept[key] = self.note(tr("ns.drive." + key, text=words), "line")
        if r.did:
            kept["level_note"] = self.field(v["note"], lambda text, n=r.level: self.keep_note(r.key, n, text), tr("ns.drive.level_note", n=r.level))
            more = [(EDIT, tr("tabs_page." + EDIT), lambda: self.form(r.did), {})] if s.editor_mode else []
            if r.own or s.editor_mode:
                more.append(("delete", tr("ns.story.delete"), lambda: self.run("remove_drive", did=r.did), {}))
            kept.update(self.buttons_line(more))
        self.lines = outer
        self.lines.addWidget(box)

    def quest_buttons(self, tr, r, state, field):
        """One main button by the state; it takes what stands in the field with it."""
        def to(**more):
            return lambda: self.run("set_drive_quest", did=r.did, **{"quest": field.text().strip(), **more})
        if state == sr.TAKEN:
            return [("close", tr("ns.drive.close"), to(state=sr.CLOSED), {})]
        if state == sr.CLOSED:
            got = r.view["comfort_received"]
            return [("got", tr("ns.drive.got"), to(comfort_received=not got), {"checked": got}),
                    ("again", tr("ns.drive.again"), to(state=sr.NONE, quest="", comfort_received=False), {})]
        return [("take", tr("ns.drive.take"), to(state=sr.TAKEN), {})]

    # ------------------------------------------------------------ what is written
    def row_now(self, key):
        return next((r for r in sr.drives(self.session, self.block.win.lang()) if r.key == key), None)

    def keep_taboo(self, key, text):
        r = self.row_now(key)
        if r is None or text == r.view.get("principle", ""):
            return None
        if not r.did:
            return self.run("add_drive", name=r.name, dtype=r.dtype, principle=text)
        return self.run("set_drive_principle", did=r.did, text=text)

    def keep_quest(self, key, text):
        r = self.row_now(key)
        return None if r is None or not r.did or text == r.view["quest"] else self.run("set_drive_quest", did=r.did, quest=text)

    def keep_note(self, key, level, text):
        r = self.row_now(key)
        if r is None or not r.did or text == r.view["level_notes"].get(str(level), ""):
            return None
        return self.run("set_drive_level_note", did=r.did, level=level, text=text)

    # ------------------------------------------------------------ the presses
    def go(self, key, level):
        r = self.drives[key]
        return self.run("drive_to_level", did=r.did, level=level, free=bool(self.session.editor_mode), **({} if r.did else {"dtype": r.dtype, "name": r.name}))

    def turn(self, key):
        """One row at a time."""
        self.unfolded = set() if key in self.unfolded else {key}
        self._show()

    def press(self, key):
        return self.own() if key == "own" else super().press(key)

    def form(self, did):
        from wp.ui.form_dialog import open_form
        return open_form(self.block.win, "drives", did, title=self._tr("tabs_page.edit_record"))

    def own(self):
        tr = self._tr

        def fill(card):
            def add():
                r = self.run("add_drive", name=name.text().strip())
                if r is not None and r.ok:
                    card.close()
                    self.unfolded = {sr.OWN + r.info["id"]}
                    self._show()
                return r
            card.head(tr("tabs_page.drives.own"))
            name = card.field("name", "", lambda: card.press(add, True), tr("tabs_page.narrative.name"))
            card.line(name)
            card.button("save", tr("tabs_page.narrative.add"), add, kind=cp.PRIMARY, keep=True)
        card = nc.show(self.block.win, fill, self.low_buttons["own"])
        card.fields["name"].setFocus(Qt.OtherFocusReason)
        return card


class NewNarrative(HeroRows, NarrativePage):
    KEEP = ("cards",)
    ORDER = ("quest", "lens", "court", "quirk", "story")
    FOLDED = "screen_narrative_folded"
    WIDTHS = {"add": 92, "act": 92, "count": 58, "level": 24}        # px at 100 %

    def __init__(self, block):
        super().__init__(block)
        for w in (self.kind, self.name_edit, self.text_edit, self.max):
            w.setParent(self.away)

    # ------------------------------------------------------------ the list
    def content(self, tr, s):
        if self.current_kind() == ORGS:
            back = self.kept["back"] = nk.Button(tr("ns.story.back"), "b", look=lk.OPEN)
            back.sign = lk.LEFT
            back.clicked.connect(lambda _=False: self.brands(False))
            self.lines.addWidget(back)
            self.place("cards")
            self.cards.show()
            return
        ch = s.character
        self.quests = sr.quests(s, tr, self.block.win.lang())
        for kind in self.ORDER:
            things = [q for q in self.quests if not q.done] if kind == "quest" else getattr(ch, COLLECTION[kind])
            if self.head(tr, s, kind, tr("tabs_page.narrative.kind." + kind), len(things), tr("ns.story.add." + kind), lambda k=kind: self.add(k)):
                getattr(self, "show_" + kind)(tr, things)
        if org_data.shown(s) and self.head(tr, s, ORGS, tr("ns.life.brands"), len(ch.organisations), tr("ns.story.open"), self.open_brands):
            for o in ch.organisations:
                self.pair(o.name, org_data.state_text(s, tr, o))

    def head(self, tr, s, kind, words, n, add, do):
        """The heading of a kind with its button; returns whether its records are shown."""
        is_open = kind not in (hm.get(s, self.FOLDED, ()) or ())
        b = nk.Button(words, "b", look=lk.OPEN)
        b.sign, b.tail = lk.DOWN if is_open else lk.RIGHT, str(n) if n and not is_open else ""
        nk.paint(b, "left", True)
        nk.paint(b, "shown", is_open or None)
        b.clicked.connect(lambda _=False: hm.turned(self.block.win, self.FOLDED, kind, is_open))
        plus = self.wide_as("add", nk.Button(add, "b"))
        plus.clicked.connect(lambda _=False: do())
        self.lines.addWidget(self.beside(b, (plus,)))
        self.kept["head:" + kind] = {"name": b, "add": plus}
        return is_open

    def wide_as(self, name, button):
        button.setFixedWidth(round(self.WIDTHS[name] * lk.INK["scale"]))
        return button

    def act_button(self, words, do):
        b = self.wide_as("act", nk.Button(words, "b"))
        b.clicked.connect(lambda _=False: do())
        return b

    def steps(self, key, value, do, least, most, width, tone=""):
        """Presses of one pair of arrows within a moment are one step of the undo."""
        def step(n):
            self.session.join_next("story:" + key)
            return do(n)
        w = nk.Stepper(step)
        w.set_scale(lk.INK["scale"], self.WIDTHS[width])
        w.put(value, tone)
        w.minus.setEnabled(not least)
        w.plus.setEnabled(not most)
        return w

    def edit(self, kind, oid, **fields):
        return self.run("edit_entry", collection=COLLECTION[kind], oid=oid, **fields)

    # ------------------------------------------------------------ the kinds
    def show_quest(self, tr, things):
        """Only what is still to do (package 102, C3, Q735): a closed quest leaves the list, undo brings it back; old closed ones stay in the file."""
        for q in things:
            self.quest(tr, q)

    def quest(self, tr, q):
        close = self.act_button(tr("ns.life.quest.open"), lambda: self.close_quest(q))
        self.row(q.key, q.name, q.giver, "", lambda: self.offers(tr, "quest", q.oid, q.text) if not q.drive else [
            ("write", tr("ns.story.edit"), lambda: self.write_drive(tr, q), {})], side=(close,))
        self.kept[q.key]["close"] = close
        if not q.drive:                        # the quest of a drive IS its text: it stands as the name
            self.under(q.key, q.text, lambda text: self.edit("quest", q.oid, **{TEXT_FIELD["quest"]: text}))

    def under(self, key, text, keep):
        """The description under the name, written right there."""
        self.kept[key]["text"] = self.field(text, lambda now: keep(now) if now != (text or "") else None, self._tr("tabs_page.narrative.text"))

    def close_quest(self, q):
        if q.drive:
            return self.run("set_drive_quest", did=q.oid, state=sr.TAKEN if q.done else sr.CLOSED)
        return self.edit("quest", q.oid, done=not q.done)

    def show_lens(self, tr, things):
        for x in things:
            end = "lens_red" if x.value <= 0 else "lens_green" if x.value >= x.max else ""
            tone = {"lens_red": "bad", "lens_green": "good"}.get(end, "")
            tip = tr("tabs_page.narrative.tip." + end) if end else ""
            count = self.steps("lens:" + x.lid, num.of(x.value, x.max), lambda n, i=x.lid: self.run("change_lens", lid=i, delta=n), x.value <= 0, x.value >= x.max, "count", tone)
            bar = np.Thin(x.value / max(1, x.max), tone)
            self.row(x.lid, x.name, "", tip, lambda x=x: self.offers(tr, "lens", x.lid, x.text), side=(count,), under=bar)
            self.kept[x.lid].update(count=count, bar=bar)
            self.under(x.lid, x.text, lambda text, i=x.lid: self.edit("lens", i, **{TEXT_FIELD["lens"]: text}))

    def show_court(self, tr, things):
        for x in things:
            made = {f: self.steps("%s:%s" % (f, x.cid), str(getattr(x, f)), lambda n, f=f, x=x: self.edit("court", x.cid, **{f: max(0, getattr(x, f) + n)}),
                                  getattr(x, f) <= 0, False, "level") for f in ("level", "tier")}
            side = [nk.Elided(x.note, "word")] if x.note else []
            self.row(x.cid, x.name, "", x.note, lambda x=x: self.offers(tr, "court", x.cid, x.note), side=side + [
                nk.label(tr("ns.story.level")), made["level"], nk.label(tr("ns.story.tier")), made["tier"]])
            if side:
                side[0].parentWidget().layout().setStretch(1, 1)
            self.kept[x.cid].update(made)

    def show_quirk(self, tr, things):
        for x in things:
            state = "burned" if x.burned else "active"
            burn = self.act_button(tr("ns.life.quirk." + state), lambda x=x: self.run("burn_quirk", kid=x.kid, burned=not x.burned))
            self.row(x.kid, x.name, tr("tabs_page.narrative.state.burned") if x.burned else "", x.text, lambda x=x: self.offers(tr, "quirk", x.kid, x.text), side=(burn,))
            self.kept[x.kid]["close"] = burn

    def show_story(self, tr, things):
        for x in things:
            self.row(x.stid, x.name, "", x.text, lambda x=x: self.offers(tr, "story", x.stid, x.text))

    # ------------------------------------------------------------ the buttons of an unfolded row
    def offers(self, tr, kind, oid, text):
        out = [("write", tr("ns.story.edit"), lambda: self.write(tr, kind, oid, text), {})]
        if kind == "quirk":                        # package 40 P4: a quirk is a part of the hero: its form and Remove in the editor mode
            if self.session.editor_mode:
                out += [(EDIT, tr("tabs_page." + EDIT), lambda: self.card(tr, kind, oid), {}),
                        (REMOVE, tr("ns.story.delete"), lambda: self.run("remove_taken", collection=COLLECTION[kind], oid=oid), {})]
            return out
        return out + [("card", tr("ns.story.card"), lambda: self.card(tr, kind, oid), {}),
                      ("remove", tr("ns.story.delete"), lambda: self.run("remove_entry", collection=COLLECTION[kind], oid=oid), {})]

    def card(self, tr, kind, oid):
        from wp.ui.form_dialog import open_form
        return open_form(self.block.win, COLLECTION[kind], oid, title=tr("tabs_page.narrative.kind." + kind))

    def write(self, tr, kind, oid, text):
        return self.text_card(tr, oid, text, lambda now: self.edit(kind, oid, **{TEXT_FIELD[kind]: now}))

    def write_drive(self, tr, q):
        d = next(d for d in self.session.character.drives if d.did == q.oid)
        return self.text_card(tr, q.key, d.quest, lambda now: self.run("set_drive_quest", did=q.oid, quest=now))

    def text_card(self, tr, key, text, keep):
        """The text of a note in a field of its own; Enter keeps it."""
        def fill(card):
            do = lambda: keep(field.text().strip())     # noqa: E731
            card.head(tr("tabs_page.narrative.text"))
            field = card.field("text", text, lambda: card.press(do))
            card.line(field)
            card.button("save", tr("do.save"), do, kind=cp.PRIMARY)
        card = nc.show(self.block.win, fill, self.kept[key]["name"])
        card.fields["text"].setFocus(Qt.OtherFocusReason)
        return card

    def add(self, kind):
        """The fields of a new record; an answer "no" is said in the card and it stays open."""
        tr, numbers = self._tr, {"lens": (("max", 1, SHELL["lens"]["most"], SHELL["lens"]["offer"]),),
                                 "court": (("level", 0, SHELL["lens"]["most"], 0), ("tier", 0, SHELL["lens"]["most"], 0))}.get(kind, ())

        def fill(card):
            def save():
                r = self.run("add_note", kind=kind, name=card.fields["name"].text().strip(), **{k: w.value() for k, w in card.numbers.items()},
                             **{k: card.fields[f].text().strip() for k, f in texts})
                if r is not None and r.ok:
                    card.close()
                return r
            texts = ((TEXT_FIELD[kind], "text"),) + ((("giver", "giver"),) if kind == "quest" else ())
            card.head(tr("ns.story.add." + kind))
            enter = lambda: card.press(save, True)     # noqa: E731
            card.line(card.field("name", "", enter, tr("tabs_page.narrative.name")))
            card.line(card.field("text", "", enter, tr("tabs_page.narrative.text")))
            if kind == "quest":
                card.line(card.field("giver", "", enter, tr("ns.story.giver")))
            card.numbers = {}
            for key, least, most, first in numbers:
                w = card.numbers[key] = QSpinBox()
                w.setRange(least, most)
                w.setValue(first)
                card.named(tr("ns.story.new." + key), w)
            card.button("save", tr("tabs_page.narrative.add"), save, kind=cp.PRIMARY, keep=True)
        card = nc.show(self.block.win, fill, self.kept["head:" + kind]["add"])
        card.fields["name"].setFocus(Qt.OtherFocusReason)
        return card

    def open_brands(self):
        """Package 102, B9: the same window as "Rule set and brands" of the menu "Rules"."""
        from wp.ui.rules_brands import open_window
        return open_window(self.block.win)

    def brands(self, on):
        """The page of the organisations in the place of the list, and back."""
        self.kind.setCurrentIndex(max(0, self.kind.findData(ORGS)) if on else 0)
