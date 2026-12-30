"""Step 3 of the creation window (package 102, A3-A5): the class. The frame of the step, its choices and texts: creation_pick.py."""
from PySide6.QtCore import QTimer
from PySide6.QtWidgets import QLineEdit

from wp.app import creation as cr
from wp.app import creation_facts as cf
from wp.app import creation_view as cv
from wp.app import options_view as ov
from wp.app import race_words
from wp.app import ui_data
from wp.ui import components as cp
from wp.ui import creation_abilities
from wp.ui import creation_choice as cc
from wp.ui import creation_widgets as cw
from wp.ui import growth_rows
from wp.ui import popups
from wp.ui.creation_pick import PickPage
from wp.ui.options_dialog import OptionRows

DIE_SIZES = (4, 6, 8, 10, 12)          # the dice offered for an own class (UI; typed into hit_die)


class ClassPage(PickPage):
    HEAD = "class"

    def about(self, cid):
        ch = self.session.character
        return ch.class_info.name if ch.class_info else cid, self.tr("creation.fact.own") if cid == "own_class" else cf.class_facts(self.tr, self.session, cid)

    def fill_list(self, lay):
        tr, current = self.tr, self.win.draft["class"].get("id", "")
        samples = False
        for cid, name, sample in cv.classes(self.session):
            if sample and not samples:
                samples = True
                lay.addWidget(cw.label(tr("creation.samples"), "muted"))
            lay.addWidget(self.choice(name, current == cid, lambda x=cid: self.session.set_class(x), "class_" + cid,
                                      cf.class_facts(tr, self.session, cid)))
        lay.addWidget(self.choice(tr("creation.own_class"), current == "own_class", lambda: self.session.set_class(
            "own_class", {"name": self.tr("creation.own_class"), "hit_die": DIE_SIZES[2], "bab_growth": "medium", "saves": growth_rows.start()}), "class_own", tr("creation.fact.own")))

    def fill_card(self, lay):
        tr, choice = self.tr, self.win.draft["class"]
        cid = choice.get("id", "")
        ch = self.session.character
        if cid == "own_class":
            box, inner = cw.frame()
            lay.addWidget(box)
            self.own(inner, choice)
            creation_abilities.block(self, lay, cid)
            return
        entry = ui_data.catalog_entry(self.session, "classes", cid) or {}
        groups = [g for g in cv.class_groups(self.session, cid) if g[1] != 0 or any(o[4] for o in g[2])]
        self.picks(lay, [self.group(cid, *g) for g in groups if g[0] not in ov.GROUPS])
        for g in groups:
            if g[0] in ov.GROUPS:
                self.points(lay, cid, g[0])
        lay.addWidget(cw.label("%s   %s" % (tr("creation.class_gives"), tr("creation.nothing_to_pick")), "block_title"))
        lay.addWidget(cw.flow(*[cw.pair(name, cw.label(value, "value", False)) for name, value in self.numbers(entry)]))
        free = [e for e in cv.class_abilities(self.session, cid) if not e.get("price")]
        later = lambda e: "" if int(e.get("level", 1)) <= ch.level else tr("creation.from_level", level=int(e.get("level", 1)))      # noqa: E731
        if entry.get("professionalism_text"):
            free.append({"id": "professionalism", "name": tr("creation.professionalism_later"), "text": entry["professionalism_text"]})
        self.bonuses(lay, free, later)
        for fid in [f for f in self.questions() if f not in self.asked and not self.in_group(groups, f)]:
            self.ask(lay, fid)
        for ability in cv.class_abilities(self.session, cid):
            if ability.get("price"):
                self.priced(lay, "class_abilities", ability, "class:" + cid)
        creation_abilities.block(self, lay, cid)

    @staticmethod
    def in_group(groups, fid):
        """The question stands under its option, also when that choice is folded now."""
        return any(a["id"] == fid for _g, _n, options in groups for o in options for a in o[3])

    def numbers(self, entry):
        """What the class gives in numbers: the table of its text, nothing is typed (package 102, A3)."""
        from wp.model import classes as klass
        tr, ch = self.tr, self.session.character
        out = [(tr("creation.num." + k), "%+d" % v) for k, v in [("bab", klass.bab(ch))] + [(k, klass.save_base(ch, k)) for k in ("fort", "ref", "will")]]
        out.append((tr("creation.die"), "d%d" % (ch.class_info.hit_die or ch.hit_die)))
        if klass.mana(ch):
            out.append((tr("creation.num.mana"), str(klass.mana(ch))))
        table = entry.get("circle_table") or ()
        if table:
            out.append((tr("creation.circle_of"), str(table[min(ch.level, len(table)) - 1])))
        return out

    def set_own(self, key, value):
        choice = self.win.draft["class"]
        if choice.get("own", {}).get(key) != value:
            self.session.set_class(choice["id"], dict(choice.get("own", {}), **{key: value}))

    def own(self, lay, choice):
        """Name, die, the growth of the BAB and of the saves: words to choose from, never a number (package 102, A3)."""
        tr, own = self.tr, choice.get("own", {})
        field = QLineEdit(own.get("name", ""))
        field.setProperty(cw.FOCUS, "own_class_name")
        field.editingFinished.connect(lambda: QTimer.singleShot(
            0, lambda: self.set_own("name", field.text() or tr("creation.own_class"))))
        die = popups.Combo()
        for n in DIE_SIZES:
            die.addItem("d%d" % n, n)
        die.setCurrentIndex(max(0, die.findData(own.get("hit_die"))))
        die.setProperty(cw.FOCUS, "own_class_die")
        die.activated.connect(lambda _=0: QTimer.singleShot(0, self, lambda: self.set_own("hit_die", die.currentData())))
        lay.addWidget(cw.flow(cw.pair(tr("creation.name"), field), cw.pair(tr("creation.die"), die)))
        lay.addWidget(cw.label(tr("creation.own_class_hint"), "muted"))
        self.growth = growth_rows.GrowthRows(tr, own.get("bab_growth"), own.get("saves"), lambda bab, saves: QTimer.singleShot(
            0, self, lambda: self.session.set_class("own_class", dict(self.win.draft["class"].get("own", {}), bab_growth=bab, saves=saves))))
        lay.addWidget(self.growth)

    def points(self, lay, cid, group):
        """Options taken by points (package 89B): plus = a choice of the draft, minus takes the last one back."""
        g = ov.group(self.session, group)
        plan = ov.counts(self.session.character, group)
        lay.addWidget(cw.label(self.tr("creation.group." + group), "title"))
        self.option_rows = OptionRows(self.tr, g, plan, self.option_less, lambda x: self.option_more(cid, x))
        lay.addWidget(self.option_rows)

    def option_more(self, cid, oid):
        command, params = cv.option_command(self.session, oid)
        return self.run(command, of="class:" + cid, **params)

    def option_less(self, oid):
        key = cv.option_step(self.session, oid, last=True)
        return None if key is None else self.session.remove(key)

    def group(self, cid, group, allowed, options):
        """One choice of the class for picks(): every option a row with its mark, its whole text beside it. The counter never passes its maximum."""
        tr, single = self.tr, allowed == 1
        taken = [o for o in options if o[4]]
        full = allowed is not None and len(taken) >= allowed
        made, title = [], tr("creation.group." + group)
        for oid, name, level, abilities, chosen in options:
            why = "" if chosen or single or not full else tr("creation.pick_full", n=allowed)
            names = [self.name_of(a) for a in abilities if self.name_of(a) != name]          # the bond itself is the option
            name = race_words.short(name, title)
            made.append(cc.Option(oid, name if not level else "%s (%s)" % (name, tr("creation.from_level", level=level)),
                                  " \u00b7 ".join(names), chosen, lambda lay, found=abilities: self.told(lay, found), not why, why))
        open_ = [x for o in taken for x in self.unanswered(o[3])]
        words = ", ".join(race_words.short(o[1], title) for o in taken) + ("   %s %s" % (cp.KINDS["signs"]["warning"], ", ".join(open_)) if open_ else "")
        note = tr("creation.pick_one", n=len(options)) if single else "" if allowed is None else tr("creation.pick_n", n=allowed, taken=len(taken))
        return (group, title if title != "creation.group." + group else group, note, (allowed is None or full) and not open_, words,
                lambda: cc.Choice(self, made, single, self.seen.get(group, ""), lambda o: self.press(cid, group, o, single), self.shape))

    def press(self, cid, group, option, single):
        """One press takes it; another option of "one of" takes its place; a full counter says so and only shows the text."""
        self.open_group, self.seen[group] = group, option.oid
        if single and option.chosen or not option.can:
            if option.why:
                self.win.message(option.why)
            return self.refresh()
        self.toggle(cid, group, option.oid, option.chosen, single)

    def toggle(self, cid, group, oid, chosen, single):
        key = cv.option_step(self.session, oid)
        if chosen:
            if key is not None:
                self.session.remove(key)
            return
        if single:       # "choose one": the other one goes
            for _g, _a, options in [g for g in cv.class_groups(self.session, cid) if g[0] == group]:
                for other in options:
                    step = cv.option_step(self.session, other[0]) if other[4] else None
                    if step is not None:
                        cr.remove_step(self.session.draft, step)
            self.session.rebuild(tell=False)
        command, params = cv.option_command(self.session, oid)
        self.run(command, of="class:" + cid, **params)
