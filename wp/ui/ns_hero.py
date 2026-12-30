"""Class, Race and Feats of the new main screen (package 95.5). An ability stands in ONE place: that of the race in "Race", that of the class
in "Class", all others in "Feats". What is taken and what can be chosen stand apart."""
from PySide6.QtWidgets import QHBoxLayout

from wp.app import choice_words
from wp.app import race_words
from wp.app import feat_rows
from wp.app import gear_data as cc
from wp.app import source_words
from wp.ui import ns_card as nc
from wp.ui import ns_kit as nk
from wp.ui import tab_logic as tl
from wp.ui.ns_own import to_mine
from wp.ui.ns_rows import CATALOG, HeroRows
from wp.ui.pool_rows import actions_menu
from wp.ui.tab_class import ClassPage, class_lines
from wp.ui.tab_pages2 import FeatsPage
from wp.ui.tab_race import RacePage
from wp.ui import components as cp

RACE, CLASS = "race:", "class:"
NUMBERS = "numbers"


def of_race(f):
    return str(f.source).startswith(RACE)


def of_class(f):
    return str(f.source).startswith(CLASS)


def charges(f):
    return "" if f.usage is None or not f.usage.charges_max else "%d / %d" % (f.usage.charges_current, f.usage.charges_max)


class AbilityRows(HeroRows):
    """What every ability offers when it is unfolded: only what it really has."""

    def ability(self, tr, s, f, depth=0, more=(), tail="", race=""):
        name = race_words.short(f.title or f.fid, race)          # package 102, A7: the page says whose race it is
        links = s.view("links")
        said = [f.text] + ([tr("ns.hero.chosen", value=choice_words.said(s, f))] if f.choice else []) + [t for t, _lost in tl.link_lines(links, "feat:" + f.fid, tr)]
        want = f.choice_kind and not f.choice
        source = tr("ns.hero.source", name=source_words.of(s, tr, f))                       # package 101, B10: the row says it
        return self.row(self.key_of(f), name, nk.DOT.join(x for x in (tail or (tr("ns.hero.choose") if want else charges(f)), source) if x), "\n".join(x for x in said if x),
                        lambda: self.offers(tr, s, f) + list(more), depth)

    @staticmethod
    def key_of(f):
        return f.fid

    def offers(self, tr, s, f):
        win, out = self.block.win, []
        if f.choice_kind:
            out.append(("choice", tr("tabs_page.feats.choice"), lambda: self.choices(f.fid), {}))
        if tl.manual_triggers(s.character.feats, f.fid):
            out.append(("fire", tr("tabs_page.feats.fire"), lambda: self.fire(f.fid), {}))
        menu = actions_menu(self, f.fid)
        if menu is not None:
            out.append(("resource", tr("tabs_page.feats.resource"), lambda: nc.of_menu(win, self.kept[self.key_of(f)]["name"], f.title or f.fid, menu), {}))
        loved = "feat:" + f.fid in s.character.favorites
        out.append(("favorite", tr("tabs_page.feats.favorite"), lambda: self.run("set_favorite", kind="feat", oid=f.fid, on=True), {"enabled": not loved}))
        out.append(("link", tr("ns.hero.link"), lambda: self.link(tr, s, f), {"tip": tr("ns.hero.link_tip")}))
        out.append(("effects", tr("tabs_page.feats.effects"), lambda: self.open_effects("feats", f.fid), {}))
        return out + self.editor(tr)

    def choices(self, fid):
        from wp.ui.dialogs import open_choices
        return None if self.block.win is None else open_choices(self.block.win, fid)

    def fire(self, fid):
        r = None
        for tid in tl.manual_triggers(self.session.character.feats, fid):
            r = self.run("fire_trigger", source="feat:" + fid, tid=tid)
        return r

    def link(self, tr, s, f):
        """What holds this ability: the list of the former chooser."""
        found = sorted((r, x) for r, x in s.view("links").items() if x["present"] and r != "feat:" + f.fid)
        entries = [("none", tr("links.none"), "")] + [(r, "%s (%s)" % (x["name"], tr("links.kind." + x["collection"])), r) for r, x in found]

        def fill(card):
            card.head(tr("ns.hero.link"))
            card.note(tr("ns.hero.link_tip"))
            card.choices([card._button(k, text, lambda h=h: self.run("set_held_by", collection="feats", oid=f.fid, holder=h), checked=h == f.held_by) for k, text, h in entries])
        return nc.show(self.block.win, fill, self.kept[self.key_of(f)]["name"])

    def target(self):
        """Edit and Remove work on the picked ability of any page."""
        return ("feats", self.picked) if any(f.fid == self.picked for f in self.session.character.feats) else None

    removable = target


class NewFeats(AbilityRows, FeatsPage):
    KIND, LOW = "feats", (("tree", True), (CATALOG, False))

    def __init__(self, block):
        super().__init__(block)
        self.holder.setParent(self.away)

    def low_words(self, tr, key):
        return tr("ns.feats.title") if key == "tree" else super().low_words(tr, key)

    def press(self, key):
        if key == "tree":
            from wp.ui.ns_feats import open_tree
            return open_tree(self.block.win)
        return super().press(key)

    def _conditions(self, tr, s):
        """They are lamps among the rows."""

    def content(self, tr, s):
        found = {f.fid: f for f in s.character.feats}
        said = tl.manual_conditions(s.character.feats)
        if said:
            self.title(tr("ns.hero.conditions"))
            on = s.character.manual_conditions
            self.kept["conditions"] = self.buttons_line([(t, t, lambda t=t: self.run("set_manual_condition", text=t, on=t not in on), {"checked": t in on}) for t in said])
        flat = [r for r in self.rows if r[0] in found and not of_race(found[r[0]]) and not of_class(found[r[0]]) and found[r[0]].source != cc.OWN]
        apart = [r for r in flat if feat_rows.is_training(s, found[r[0]])]              # package 101, A11: groups and courses are no feats
        flat = [r for r in flat if r not in apart]
        rows = tl.nested(flat, s.view("links"), lambda r: "feat:" + r[0])
        for (fid, _title, _charges, cooldown), depth in rows:
            self.ability(tr, s, found[fid], depth, tail=tr("ns.hero.cooldown", n=cooldown) if cooldown else "")
        if not rows:
            self.note(tr("tabs_page.feats.empty"))
        if apart:
            self.note(tr("ns.hero.in_training", names=", ".join(found[r[0]].title or r[0] for r in apart)))


class NewRace(AbilityRows, RacePage):
    KIND, LOW = "race_abilities", ((CATALOG, False),)

    def __init__(self, block):
        super().__init__(block)
        self.name.setProperty("ns", "field")
        self.name_button = nk.Button("", "b")
        self.name_button.clicked.connect(lambda _=False: self.act("set_name"))
        line = QHBoxLayout()
        line.addWidget(self.name, 1)
        line.addWidget(self.name_button, 1)
        self.layout().insertLayout(0, line)

    def content(self, tr, s):
        v, found = self.view, {f.fid: f for f in s.character.feats}
        self.name_button.setText(tr("tabs_page.race.set_name"))
        self.pair(tr("ns.hero.speed"), str(v["speed"]))
        if v["type_tags"]:
            self.pair(tr("ns.hero.type"), ", ".join(v["type_tags"]))
        if v["languages"]:
            self.pair(tr("ns.hero.languages"), ", ".join(n for n, _native in v["languages"]))
        many = len(v["groups"]) > 1
        titles = iter([self.table.item(i, 0).text() for i, r in enumerate(self.rows) if r is None])
        for _rid, abilities in v["groups"]:
            name = next(titles)
            self.title(name if many else tr("ns.hero.abilities"))
            for fid, _title, _text in abilities:
                self.ability(tr, s, found[fid], race=name)
        if not v["groups"]:
            self.note(tr("tabs_page.race.empty"))


class NewClass(AbilityRows, ClassPage):
    KEEP = ("options", "templates", "bonds", "card", "pools")
    LOW = (("add_own", False), ("class_magic", False), ("own_class", False))

    def low_words(self, tr, key):
        return tr("ns.hero." + key)

    def content(self, tr, s):
        said = class_lines(tr, s)
        self.title(said[0])
        self.row(NUMBERS, tr("ns.hero.numbers"), "", "\n".join(said[1:]))
        if self.options.buttons:
            self.title(tr("ns.hero.can_choose"))
        for name in self.KEEP:
            self.place(name)
        level, mine = s.character.level, [f for f in s.character.feats if of_class(f)]
        if mine:
            self.title(tr("ns.hero.abilities"))
        for f in sorted(mine, key=lambda f: f.class_level):
            later = tr("class_tab.from_level", level=f.class_level) if f.class_level > level else ""
            self.ability(tr, s, f, tail=later)
        own = [self.feat(r[0]) for r in self.rows]
        if own:
            self.title(tr("ns.hero.own"))
        for f in own:
            self.ability(tr, s, f, more=self.own_buttons(tr, f), tail=charges(f) or self.mode_text(tr, f))
        cp.grey(self.low_buttons["class_magic"], cc.class_magic(s) is not None, "no_magic")

    def own_buttons(self, tr, f):
        out = [self.by_press("own_edit", tr("tabs_page.class.own_edit")), ("to_mine", tr("own.to_mine"), lambda: to_mine(self.block.win, "ability", f.fid), {"tip": tr("own.to_mine_tip")})]
        st = self.toggle_status(f)
        if st is not None:
            out += [("toggle", tr("ns.hero.on"), lambda: self.press("toggle"), {"checked": st.active}), self.by_press("status_edit", tr("tabs_page.class.status_edit"))]
        return out

    def offers(self, tr, s, f):
        got = super().offers(tr, s, f)
        return got if f.source != cc.OWN else [("effects", tr("tabs_page.class.effects"), lambda: self.press("effects"), {})] + [
            x for x in got if x[0] not in ("effects", "edit_record")]
