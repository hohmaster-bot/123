"""Injuries, Drives and Narrative of the new main screen (package 95.5): rows with their folded text and only the buttons a row has. Attention
and comfort are spent in "Downtime" alone."""
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QHBoxLayout, QWidget

from wp.app import org_data
from wp.core import injuries as inj
from wp.i18n import numbers as num
from wp.ui import ns_card as nc
from wp.ui import ns_kit as nk
from wp.ui import ns_look as lk
from wp.ui import ns_parts as np
from wp.ui import tab_logic as tl
from wp.ui.ns_rows import HeroRows
from wp.ui.tab_narrative import COLLECTION, KINDS, LENS, ORGS, TEXT_FIELD, NarrativePage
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
        have, need = s.character.trauma, {sv: inj.SEVERITY[sv][0] for sv in SEVERITIES}
        self.kept["take"] = self.buttons_line([(sv, tr("ns.life.take", name=words[sv].capitalize(), n=need[sv]), lambda sv=sv: self.run("add_injury", severity=sv), {
            "enabled": have >= need[sv], "tip": "" if have >= need[sv] else tr("ns.train.short", have=have, need=need[sv])}) for sv in SEVERITIES])
        self.title(tr("ns.life.injuries", n=len(self.rows)))
        records = {j.jid: j for j in s.character.injuries}
        for row in self.rows:
            jid, name, sev, rating, permanent, _charges = row
            text = "\n".join(x for x in (getattr(records[jid], "text", ""), tr("tabs_page.injuries.heal_hint_permanent" if permanent else "tabs_page.injuries.heal_hint",
                                                                                 name=words.get(name, name), rl=rating)) if x)
            said = words.get(sev, sev) if words.get(name, name) != words.get(sev, sev) else ""
            self.row(jid, words.get(name, name), nk.DOT.join(x for x in (said, tr("ns.life.for_ever") if permanent else tr("ns.life.rating", n=rating)) if x), text,
                     lambda: [self.by_press("heal", tr("tabs_page.injuries.heal")), self.by_press("effects", tr("tabs_page.injuries.effects"))] + self.editor(tr))
        if not self.rows:
            self.note(tr("tabs_page.injuries.empty"))
        if self.drain_rows:
            self.title(tr("tabs_page.injuries.drain_title"))
            from wp.app import ability_hits as ah
            for a, n, at, text in self.drain_rows:
                self.row("drain:" + a, tr("stat." + a), num.plain(-n), nk.DOT.join(x for x in (ah.when_text(at), text) if x),
                         lambda a=a: [("undrain", tr("tabs_page.injuries.drain_remove"), lambda a=a: self.undrain(a), {"tip": tr("tabs_page.injuries.drain_remove_hint")})])

    def undrain(self, ability):
        from wp.app import ability_hits as ah
        from wp.ui import tab_abilities as tab
        return tab.open_hit(self, ah.UNDRAIN, ability)


class NewDrives(HeroRows, DrivesPage):
    def content(self, tr, s):
        v = s.view("notebook")
        dist, start, notes = tl.drive_summary(v)
        self.pair(tr("ns.life.points"), num.of(dist, start))
        self.pair(tr("downtime.top.comfort"), str(s.view("training")["comfort"]["current"]))
        for key, values in notes:
            self.note(tr(key, values=tuple(values)))
        for did, name, kind, level, principle, quest, got, remind in self.rows:
            text = "\n".join(x for x in (
                tr("ns.life.kind", value=kind) if kind and kind != name else "", tr("ns.life.principle", value=principle) if principle else "",
                tr("ns.life.quest", state=tr("choice.quest_state." + quest), text=self.quests.get(did) or tr("tabs_page.drives.no_quest")),
                tr("ns.life.got") if got else "") if x)
            self.row(did, name + (" !" if remind else ""), tr("ns.life.level", n=level), text,
                     lambda: [self.by_press("up", tr("tabs_page.drives.up")), self.by_press("down", tr("tabs_page.drives.down")),
                              self.by_press("quest", tr("tabs_page.drives.quest"))] + self.editor(tr))
        if not self.rows:
            self.note(tr("tabs_page.drives.empty"))
        if s.editor_mode:
            self.kept["add"] = self.buttons_line([self.by_press("add_drive", tr("tabs_page.drives.add_drive"))])["add_drive"]


class NewNarrative(HeroRows, NarrativePage):
    KEEP = ("cards",)

    def __init__(self, block):
        super().__init__(block)
        self.kind.setParent(self.away)
        self.strip = np.Strip(self.choose, "small")
        self.layout().insertWidget(0, self.strip)
        self.line = QWidget()
        lay = QHBoxLayout(self.line)
        lay.setContentsMargins(0, 0, 0, 0)
        for w in (self.name_edit, self.text_edit):
            w.setProperty("ns", "field")
            w.show()
        self.add_button = nk.Button("", "b")
        self.add_button.clicked.connect(lambda _=False: self.press("add"))
        lay.addWidget(self.name_edit, 1)
        lay.addWidget(self.text_edit, 1)
        lay.addWidget(self.max)
        lay.addWidget(self.add_button)
        self.layout().insertWidget(1, self.line)

    def choose(self, kind):
        self.kind.setCurrentIndex(max(0, self.kind.findData(kind)))

    def content(self, tr, s):
        kind = self.current_kind()
        shown = [k for k in KINDS[:KINDS.index("court") + 1]] + ([ORGS] if org_data.shown(s) else []) + list(KINDS[KINDS.index("court") + 1:])
        self.strip.put([(k, tr("ns.life.brands") if k == ORGS else tr("tabs_page.narrative.kind." + k)) for k in shown], kind)
        self.strip.set_scale(lk.INK["scale"])
        self.line.setVisible(kind != ORGS)
        self.add_button.setText(tr("tabs_page.narrative.add"))
        self.add_button.setFixedWidth(round(88 * lk.INK["scale"]))
        if kind == ORGS:
            self.place("cards")
            self.cards.show()
            return
        for oid, name, state, text in self.rows:
            tip = tr("tabs_page.narrative.tip." + state) if kind == "lens" and state else ""
            self.row(oid, name, tr("tabs_page.narrative.state." + state) if state else "", "\n".join(x for x in (text, tip) if x),
                     lambda oid=oid, text=text, state=state: self.offers(tr, kind, oid, text, state))
        if not self.rows:
            self.note(tr("tabs_page.narrative.empty"))

    def offers(self, tr, kind, oid, text, state):
        out = [("write", tr("tabs_page.narrative.edit"), lambda: self.write(tr, kind, oid, text), {})]
        if kind == "lens":
            out = [self.by_press(k, tr("tabs_page.narrative." + k)) for k in LENS] + out
        if kind in ("quest", "quirk"):
            out.append(self.by_press("close", tr("ns.life.%s.%s" % (kind, state))))
        if kind != "quirk":
            out += [self.by_press("card", tr("tabs_page.narrative.card")), self.by_press("remove", tr("tabs_page.narrative.remove"))]
        return out + [x for x in self.editor(tr) if kind == "quirk" and x[0] in (EDIT, REMOVE)]

    def write(self, tr, kind, oid, text):
        """The text of a note in a field of its own; Enter keeps it."""
        def fill(card):
            keep = lambda: self.run("edit_entry", collection=COLLECTION[kind], oid=oid, **{TEXT_FIELD[kind]: field.text().strip()})     # noqa: E731
            card.head(tr("tabs_page.narrative.text"))
            field = card.field("text", text, lambda: card.press(keep))
            card.line(field)
            card.button("save", tr("do.save"), keep, kind="primary")
        card = nc.show(self.block.win, fill, self.kept[oid]["name"])
        card.fields["text"].setFocus(Qt.OtherFocusReason)
        return card
