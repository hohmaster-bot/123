"""The card of a NUMBER: where it comes from, its conditions, its throw, and in the editor mode its change (package 94 B.10).
It stands in the place of the window "Sources" on the new main screen; the same view (wp/model/sources.py), the same commands.

In the play: the rows "source, number"; a button for each condition ("against paralysis +11" = the throw with this bonus);
"Throw". In the editor mode the same card at the same place with live fields: a manual row is changed or taken away, a number
typed over a derived row becomes a correction beside it (source_correct), "+ Bonus" asks how much / when / from where, the rest under
"More", "As the rules say" takes every manual row away."""

from wp.app import main_facts as mf
from wp.app import number_tips as nt
from wp.app import purchases
from wp.app import quick_cells as qc
from wp.app import roll_read as rr
from wp.app import roll_text as rt
from wp.i18n import numbers as num
from wp.ui import dialog_logic as dl
from wp.ui import ns_card as nc
from wp.ui import ns_kit as nk
from wp.ui import popups
from wp.ui import quick_drag
from wp.ui import roll_copy as rc
from wp.ui.sources_dialog import detail_lines, name_of

EDIT, NEW, PLAY = "edit", "new", "play"
FREE = "editor"                        # the source of a purchase that is not paid with training
SKILL, ABILITY = "skill:", "ability:"
CROSS = "\u2715"
FIELD = 44                             # px at 100 %: a field of a number
AUTO = ("", "flat")
ABILITY_HITS = ("damage", "drain", "restore", "undrain")


def throws(number):
    """Can this number be thrown: a save, a skill, an ability, the initiative, the combat maneuver bonus."""
    return number in rc.SAVES or number in ("initiative", "cmb") or number.startswith((SKILL, ABILITY))


def throw(win, number, name, extra=0, when=""):
    tr, session = win.tr, win.session
    if number.startswith(ABILITY):
        total = mf.ability_mod(session.character, number[len(ABILITY):])
        parts = ((tr("stat_short." + number[len(ABILITY):]), total), (when, extra))
        rc.put(win, rt.plain_check(name, total + extra, when, rc.fmt(session), parts), rc.short(name, total + extra), rr.Press(key=(number,), name=name))
        return
    if when:
        view = session.view("sources", number=number)
        total = int(view["total"]) + extra
        parts = rt.sources_of(tr, session, view) + ((when, extra),)
        rc.put(win, rt.plain_check(name, total, when, rc.fmt(session), parts), rc.short(name, total), rr.Press(key=(number,), name=name))
        return
    rc.copy_check(win, number, name)


class NumberCard:
    """What fills the card of one number."""

    def __init__(self, win, number):
        self.win, self.number, self.mode, self.more = win, number, PLAY, False
        self.typed = {}

    def tr(self, key, **params):
        return self.win.tr(key, **params)

    def view(self):
        return self.win.session.view("sources", number=self.number)

    def title(self):
        return name_of(self.win.tr, self.win.session, self.number)

    def run(self, command, **params):
        r = self.win.session.dispatch(command, **params)
        return r

    def fill(self, card):
        self.card = card
        v = self.view()
        editing = bool(self.win.session.editor_mode) and v["editable_target"]
        if not editing:
            self.mode = PLAY
        {PLAY: self.play, EDIT: self.edit, NEW: self.new}[self.mode](card, v)

    # ------------------------------------------------------------ the play
    def total(self, v):
        if v.get("effects_only"):
            return ""
        if v.get("load"):
            return "%+d" % (v["total"] * v["load"]["per_b"])
        signed = throws(self.number) and not self.number.startswith(ABILITY) or self.number.startswith("attack_")
        return num.signed(v["total"]) if signed else str(v["total"])

    def play(self, card, v):
        tr = self.win.tr
        card.head(self.title(), self.total(v))
        shown = dl.visible_rows(v["rows"], False)
        for r in shown:
            lost = r["on"] and not r["counted"] and r["value"]
            card.row(self.row_name(r), num.signed(r["value"]) if r["value"] else "0", muted=not r["on"] or lost,
                     tip=tr("sources.not_counted") if lost else "")
        if not shown:
            card.note(tr("card.no_sources"))
        for _vid, label, ac in v.get("variants") or ():
            card.row(tr(label), ac, muted=True)
        if v.get("external"):
            card.note(tr("sources.external", n=v["external"]))
        for text in detail_lines(tr, v):
            card.note(text)
        for src, cond, holds, value in v.get("conditions", ()):
            card.note(tr("sources.condition", value="%+d" % value, cond=cond, source=src,
                         state=tr("sources.holds") if holds else tr("sources.not_holds")))
        for key in ["sources.cycle"] * bool(v.get("cycle")) + ["sources." + v.get("warning", "")] * bool(v.get("warning")):
            card.note(tr(key))
        situational, thrown = v.get("situational", ()), throws(self.number)
        if situational and not thrown:
            for value, text, src in situational:
                card.row(tr("card.when", text=text), v["total"] + value, tip=tr("card.from", name=self.source(src)))
        if thrown or self.number.startswith(ABILITY) or card.win.session.editor_mode and v["editable_target"]:
            card.rule()
        if thrown:
            for i, (value, text, src) in enumerate(situational):
                card.button("when:%d" % i, "%s %s" % (text, num.signed(v["total"] + value)),
                            lambda n=value, t=text: throw(self.win, self.number, self.title(), n, t), kind="primary",
                            tip=tr("card.from", name=self.source(src)))
            card.button("throw", tr("card.throw"), lambda: throw(self.win, self.number, self.title()))
        for i, (text, do) in enumerate(self.quick()):
            card.button("quick:%d" % i, text, do)
        if self.number.startswith(SKILL):              # package 94B: what stood under the table of the skills
            name = self.number[len(SKILL):]
            price = purchases.price_of(self.win.session.character, "buy_skill_rank", {"name": name})         # package 101, B11: the button says its price
            if price is not None:
                free = bool(self.win.session.editor_mode)
                card.button("rank_up", tr("ns.skills.rank_free") if free else tr("ns.skills.rank_price", n=price),
                            lambda: self.run("buy_skill_rank", name=name, **({"source": FREE} if free else {})), keep=True)
        if self.number.startswith(ABILITY):
            from wp.ui import tab_abilities as tab
            a, owner = self.number[len(ABILITY):], self.win.blocks["tabs"]
            card.line(*[(k, tr("card.ability." + k), lambda k=k: tab.open_hit(owner, k, a)) for k in ABILITY_HITS[:2]])
            card.line(*[(k, tr("card.ability." + k), lambda k=k: tab.open_hit(owner, k, a)) for k in ABILITY_HITS[2:]])
        if card.win.session.editor_mode and v["editable_target"]:
            card.button("change", tr("card.change"), lambda: self.go(EDIT), keep=True)

    def quick(self):
        """"To the quick access": what the right click menu of a save and of a skill had."""
        if self.number.startswith(SKILL):
            found = quick_drag.cells(self.win, qc.SKILL, self.number[len(SKILL):])
        else:
            found = quick_drag.cells(self.win, qc.BONUS, self.number) if self.number in qc.NUMBERS else ()
        return quick_drag.entries(self.win, found)

    def source(self, src):
        return mf.source_name(self.win.session.character, src)

    def row_name(self, r):
        text = nt.row_name(self.win.tr, self.win.session, r)
        return text[:1].upper() + text[1:]

    def go(self, mode):
        self.mode = mode

    # ------------------------------------------------------------ the editor mode
    def edit(self, card, v):
        tr = self.win.tr
        card.head(tr("card.editing", name=self.title()), self.total(v))
        for i, r in enumerate(v["rows"]):
            f = card.field("row:%d" % i, num.signed(r["value"]) if r["value"] else "0")
            f.setFixedWidth(round(FIELD * card.scale))
            f.editingFinished.connect(lambda r=r, f=f: self.typed_over(r, f))
            card.row(self.row_name(r), tail=(f,) + ((self.cross(card, r["id"]),) if r["manual"] else ()))
        for r in self.when_rows():
            f = card.field("when:" + r.sid, num.signed(r.value))
            f.setFixedWidth(round(FIELD * card.scale))
            f.editingFinished.connect(lambda sid=r.sid, was=r.value, f=f: self.change(sid, was, f))
            card.row(r.when, tail=(f, self.cross(card, r.sid)))
        card.rule()
        card.line(("add", tr("card.bonus"), lambda: self.go(NEW), {"keep": True}),
                  ("done", tr("card.done"), lambda: self.go(PLAY), {"keep": True, "kind": "primary"}))
        card.button("rules", tr("card.as_rules"), lambda: self.run("source_reset", number=self.number), keep=True,
                    enabled=any(r["manual"] for r in v["rows"]) or bool(self.when_rows()))

    def when_rows(self):
        return mf.when_rows(self.win.session.character, self.number)

    def cross(self, card, sid):
        b = card._button("drop:" + sid, CROSS, lambda: self.run("source_remove", sid=sid), keep=True, tip=self.tr("sources.remove"))
        b.setFixedWidth(nk.px(card.scale, "drop"))
        return b

    def number_in(self, f):
        try:
            return int(f.text().replace("\u2212", "-").replace(" ", ""))
        except ValueError:
            self.card.say(self.tr("card.not_a_number", text=f.text()))
            return None

    def change(self, sid, was, f):
        n = self.number_in(f)
        if n is not None and n != was:
            self.card.answer(self.run("source_edit", sid=sid, value=n))

    def typed_over(self, r, f):
        n = self.number_in(f)
        if n is None or n == int(r["value"]):
            return
        if r["manual"]:
            self.card.answer(self.run("source_edit", sid=r["id"], value=n))
            return
        self.card.answer(self.run("source_correct", number=self.number, row=str(r["id"]), delta=n - int(r["value"]),
                                  name=self.tr("card.correction", name=self.row_name(r))))

    # ------------------------------------------------------------ "+ Bonus"
    def origins(self):
        """From where: the records of the hero a bonus can come from (words only: the row stays a row of the number)."""
        ch, tr = self.win.session.character, self.win.tr
        out = [tr("card.origin.own")]
        if ch.race_name:
            out.append(tr("card.origin.race", name=ch.race_name))
        if ch.class_info is not None and ch.class_info.name:
            out.append(tr("card.origin.class", name=ch.class_info.name))
        return out + [f.title or f.fid for f in ch.feats] + [i.name for i in ch.items if i.name]

    def new(self, card, v):
        tr = self.win.tr
        card.head(tr("card.new_bonus"), self.title())
        amount = card.field("amount", self.typed.get("amount", ""), self.add, "+2")
        when = card.field("when", self.typed.get("when", ""), self.add, tr("card.when_hint"))
        origin = card.fields["origin"] = popups.Combo()
        origin.setProperty("ns", "field")
        origin.setEditable(True)
        origin.addItems(self.origins())
        origin.setMinimumContentsLength(1)
        if self.typed.get("origin"):
            origin.setEditText(self.typed["origin"])
        for word, w in (("amount", amount), ("when", when), ("origin", origin)):
            card.named(tr("card.field." + word), w)
        if self.more:
            formula = card.field("formula", self.typed.get("formula", ""), self.add, "level/2")
            kind = card.fields["btype"] = popups.Combo()
            kind.setProperty("ns", "field")
            for b in mf.bonus_kinds(lambda b: tr("btype." + b)):
                kind.addItem(tr("btype." + b), b)
            card.named(tr("card.field.formula"), formula)
            card.named(tr("card.field.kind"), kind)
            card.note(tr("card.kind_note"))
        card.rule()
        card.line(("more", tr("card.more"), self.toggle_more, {"keep": True}),
                  ("save", tr("card.add"), self.add, {"keep": True, "kind": "primary"}))
        card.button("back", tr("card.back"), lambda: self.go(EDIT), keep=True)
        if not self.win.quiet:
            amount.setFocus()

    def keep_typed(self):
        f = self.card.fields
        self.typed = {k: f[k].text() for k in ("amount", "when", "formula") if k in f}
        self.typed["origin"] = f["origin"].currentText()

    def toggle_more(self):
        self.keep_typed()
        self.more = not self.more

    def add(self):
        self.keep_typed()
        f, formula = self.card.fields, self.typed.get("formula", "")
        n = 0 if formula and not f["amount"].text().strip() else self.number_in(f["amount"])
        if n is None:
            return None
        r = self.run("source_add", number=self.number, name=self.typed["origin"].strip() or self.tr("card.origin.own"), value=n,
                     when=self.typed["when"], btype=f["btype"].currentData() if "btype" in f else "", formula=formula)
        if r.ok:
            self.typed, self.more, self.mode = {}, False, EDIT
        return r


def open_card(win, number, widget=None):
    try:
        win.session.view("sources", number=number)
    except Exception:                  # noqa: BLE001 - a number without sources has no card
        return None
    one = NumberCard(win, number)
    card = nc.show(win, one.fill, widget)
    card.about, card.number = one, number
    return card
