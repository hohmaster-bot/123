"""The card at the right of the catalog window (package 95 C1-C3, C5, C10, C11, C13): the name, what it gives, the numbers, whose spell it
is, the whole original text (only this part scrolls), "Learn as", and at its bottom ONE main button with the act and its price, "Add for
free" beside it, the rest under "More". Refused = the main button is grey and the reason stands above it as words."""
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QGridLayout, QHBoxLayout, QScrollArea, QVBoxLayout, QWidget

from wp.app import catalog_columns as cc
from wp.app import catalog_spells as cs
from wp.app import catalog_words as cw
from wp.app import create as cr
from wp.app import creature_view as cv
from wp.app import gear_data
from wp.app import org_data
from wp.app import spell_reach
from wp.app import ui_data
from wp.i18n import i18n
from wp.ui.skins.sheet import Sheet
from wp.ui import components as cp
from wp.ui import create_dialog as cd
from wp.ui import ns_card as nc
from wp.ui import ns_kit as nk
from wp.ui import ns_look as lk
from wp.ui import ns_parts as np
from wp.ui import run_action

SPELLS, STATUSES = "spells", "statuses"
MORE = ("to_self", "effects", "duplicate", "copy_code")
FILES = ("edit_entry", "delete", "reset", "new_file", "export_file", "import_file", "class_card")      # only in the editor mode


class EntryCard(Sheet):
    def __init__(self, page):
        super().__init__()
        self.page, self.buttons, self.notes, self.circle, self.row, self.whom = page, {}, [], None, None, ""
        self.reason = ""
        self.setObjectName("block")
        self.lay = QVBoxLayout(self)

    # ------------------------------------------------------------ the parts
    def _start(self):
        cp.drop_focus(self)
        nk.clear(self.lay)
        nk.margins(self.lay, lk.INK["scale"])
        self.lay.setSpacing(nk.px(lk.INK["scale"], "between_y"))
        self.buttons, self.notes, self.reason = {}, [], ""
        self.inner = QWidget()
        self.inner.setObjectName("list_inner")
        self.text = QVBoxLayout(self.inner)
        self.text.setContentsMargins(0, 0, 0, 0)
        self.area = QScrollArea()
        self.area.setObjectName("list_area")
        self.area.setWidgetResizable(True)
        self.area.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.area.setWidget(self.inner)

    def say(self, text, ns="line", into=None, tone=""):
        w = nk.label(text, ns)
        w.setWordWrap(True)
        nk.paint(w, "tone", tone)
        (into if into is not None else self.text).addWidget(w)
        self.notes.append(text)
        return w

    def pair(self, word, value, strong=False, into=None):
        row = QHBoxLayout()
        a, b = nk.label(word, "word"), nk.label(value, "value" if strong else "line")
        b.setWordWrap(True)
        row.addWidget(a, 2, Qt.AlignTop)
        row.addWidget(b, 3)
        (into if into is not None else self.text).addLayout(row)
        self.notes.append("%s: %s" % (word, value))

    def button(self, key, text, do, lay, kind="", look=lk.ACT, tip=""):
        b = self.buttons[key] = nk.Button(text, "b", kind, look)
        b.setToolTip(tip)
        b.clicked.connect(lambda _=False: do())
        lay.addWidget(b, 1)
        return b

    # ------------------------------------------------------------ one entry
    def show_row(self, row):
        page, tr, s = self.page, self.page._tr, self.page.session
        if row is None or self.row is None or (row.kind, row.id) != (self.row.kind, self.row.id):
            self.whom = ""
            self.circle = cs.default_circle(row.entry, page.cls) if row is not None and row.kind == SPELLS else None
        self.row = row
        self._start()
        if row is None:
            self.say(tr("ns.cat.pick"), "word", self.lay)
            self.lay.addStretch(1)
            return
        ctx, e = cc.Context(s, tr, page.lang()), row.entry
        self.say(row.name, "title", self.lay)
        second = cs.ru_name(e) if row.kind == SPELLS else str(e.get("name_en") or "")
        if second and second != row.name:
            self.say(second, "word", self.lay)
        if row.kind == SPELLS:
            self.say(nk.DOT.join((tr("spell_school." + cs.school(e)), tr("tabs_page.spells.circle", n=", ".join(str(c) for c in cs.circles(e))))), "word", self.lay)
        gives = cw.gives(ctx, row)
        if gives:
            self.say(tr("ns.cat.gives"), "word")
            self.say(gives)
        numbers = cw.numbers(ctx, row)
        if numbers:
            self.say(tr("ns.cat.numbers"), "word")
            for word, value in numbers:
                self.pair(word, value)
        if row.kind == SPELLS:
            self._whose(tr, e)
        if e.get("organisation"):
            self.say(tr("ns.cat.brand"), "word")
            for text, on in org_data.brand_lines(s, tr, e["organisation"]):
                self.say(text, "line" if on else "word")
        text = cw.original(row)
        if text and text != gives:
            self.say(tr("ns.cat.original"), "word")
            self.say(text, "line")
        self.text.addStretch(1)
        self.lay.addWidget(self.area, 1)
        self._bottom(ctx, tr, s, row)

    def _whose(self, tr, e):
        """The circle behind every class, the hero's class first and bold; Godbound: the classes by the circle."""
        found = cs.whose(tr, e, cs.own_class(self.page.session))
        if not found:
            return
        self.say(tr("ns.cat.whose_spell"), "word")
        if cs.starts_with_own(self.page.session) or not cs.free_for_all(self.page.session):
            first = [x for x in found if x[-1]]
            if first:
                self.say(("%s %d" % first[0][:-1]).capitalize(), "value")
            self.say(", ".join("%s %d" % x[:-1] for x in found if not x[-1]).capitalize() if not first else ", ".join("%s %d" % x[:-1] for x in found if not x[-1]))
            return
        for n in cs.circles(e):
            self.say("%s: %s" % (tr("tabs_page.spells.circle", n=n), ", ".join(w for w, c, _o in found if c == n)))

    # ------------------------------------------------------------ the bottom
    def refusal(self, row):
        """The offer of now at the chosen circle: {"buy", "add"}: None = it goes."""
        return ui_data.catalog_offer(self.page.session, row.kind, row.id, **({"circle": self.circle} if self.circle is not None else {}))

    def _bottom(self, ctx, tr, s, row):
        page = self.page
        if row.kind == SPELLS and len(cs.circles(row.entry)) > 1:
            self.say(tr("ns.cat.learn_as"), "word", self.lay)
            strip = self.strip = np.Strip(self.choose_circle, "small")
            slots = s.character.class_info is not None and s.character.class_info.caster == "slots" and not cs.free_for_all(s)
            strip.put([(n, tr("ns.cat.as_slot", n=n) if slots else tr("ns.cat.as_mana", n=n, mana=cs.mana(n))) for n in cs.circles(row.entry)], self.circle)
            strip.set_scale(lk.INK["scale"])
            self.lay.addWidget(strip)
        if row.kind == STATUSES:
            return self._status(tr, s, row)
        offer = self.refusal(row)
        cost = cw.price(ctx, row, self.circle)
        money = gear_data.money_price(row.kind, row.entry)
        why = offer.get("buy") if cost.text else offer.get("add")
        if page.said:
            self.say(page.said, "line", self.lay, "good")
        elif why is not None:
            self.reason = i18n.text_for(why, page.lang())
            self.say(self.reason, "line", self.lay, "warn")
        elif cost.text:
            left = self._left_over(tr, s, row, money)
            if left:
                self.say(left, "word", self.lay)
        word = "learn_for" if row.kind == SPELLS else "buy_for" if money is not None else "take_for"
        shown = cost.text
        line = QHBoxLayout()
        self.lay.addLayout(line)
        main = self.button("main", tr("ns.cat." + word, n=shown) if cost.text else tr("ns.cat.free"), lambda: self.take("buy" if cost.text else "add"), line, cp.PRIMARY)
        main.setEnabled(why is None)
        dear = gear_data.unchecked_price(row.kind, row.entry)
        if dear is not None:
            b = self.button("buy_open", tr("shop.buy_open", price=gear_data.money_text(tr, s, dear)), lambda: self.take("buy_open"), line, tip=tr("shop.buy_open_tip"))
            b.setEnabled(why is None)
            main.setToolTip("\n".join((tr("shop.buy_tip"), gear_data.shop_rules(tr))))
        low = QHBoxLayout()
        self.lay.addLayout(low)
        if cost.text:
            free = self.button("add", tr("ns.cat.free"), lambda: self.take("add"), low)
            free.setEnabled(offer.get("add") is None)
        if row.kind in cw.COMPARED:
            low = QHBoxLayout()
            self.lay.addLayout(low)
            self.button("compare", tr("ns.cat.compare"), lambda: self.begin_compare(row), low)
        self.button("more", tr("ns.cat.more"), self.more, low, look=lk.OPEN)

    def _left_over(self, tr, s, row, money):
        from_, cost = (s.character.coins, money) if money is not None else (s.character.training, cw.cost(self.page.session, tr, row, self.circle))
        if cost is None:
            return ""
        if money is not None:
            show = lambda n: gear_data.money_text(tr, s, n)
            return tr("ns.cat.left_money", have=show(from_), left=show(from_ - cost))
        return tr("ns.cat.left", have=from_, left=from_ - cost)

    def choose_circle(self, n):
        self.circle, self.page.said = n, ""
        self.show_row(self.row)

    def take(self, key):
        page, row, tr = self.page, self.row, self.page._tr
        r = page.act(key)
        return page.took(r, row, tr("ns.cat.learnt") if row.kind == SPELLS else tr("ns.cat.taken", name=row.name))

    def more(self):
        """What is pressed rarely, in one list; the files only in the editor mode."""
        page, tr = self.page, self.page._tr
        keys = [k for k in MORE if not (k == "to_self" and self.row.kind != SPELLS) and not (k == "effects" and self.row.kind not in ui_data.effect_catalog_kinds())]
        keys += [k for k in FILES if page.session.editor_mode and not (k == "class_card" and self.row.kind != "classes")]
        rows = [(k, tr("tabs_page.catalogs." + k), lambda k=k: page.press(k)) for k in keys]
        kind, eid, win = self.row.kind, self.row.id, page.block.win
        if cr.view_of(kind, self.row.entry):                   # package 99: an own one made of any entry
            rows.insert(0, ("same", tr("own.same"), lambda: cd.same_as(win, kind, eid)))
        return nc.actions(win, self.buttons["more"], self.row.name, rows)

    # ------------------------------------------------------------ a status: for whom
    def _status(self, tr, s, row):
        """C11: "For: me" with the living creatures; the main button puts it on."""
        page, people = self.page, [("", tr("ns.cat.me"))] + [(cid, name) for cid, name, _h, _m in spell_reach.creatures(s)]
        now = dict(people).get(self.whom, tr("ns.cat.me"))
        if len(people) > 1:
            b = self.button("whom", tr("ns.cat.for_whom", name=now), lambda: nc.actions(page.block.win, self.buttons["whom"], self.row.name, [
                (k or "me", t, lambda k=k: self.choose_whom(k)) for k, t in people]), self.lay, look=lk.OPEN)
            nk.paint(b, "left", True)
        if page.said:
            self.say(page.said, "line", self.lay, "good")
        line = QHBoxLayout()
        self.lay.addLayout(line)
        self.button("main", tr("ns.cat.put_on"), lambda: self.put_on(now), line, cp.PRIMARY)
        self.button("more", tr("ns.cat.more"), self.more, line, look=lk.OPEN)

    def choose_whom(self, cid):
        self.whom = cid
        self.show_row(self.row)

    def put_on(self, name):
        page, row = self.page, self.row
        cid = self.whom if cv.card(page.session, self.whom) is not None else ""
        r = run_action.put_on(page.block.win, page.run, ui_data.catalog_entry(page.session, STATUSES, row.id), "catalog:" + row.id, cid)
        return page.took(r, row, page._tr("ns.cat.taken", name="%s (%s)" % (row.name, name)))

    # ------------------------------------------------------------ two things side by side
    def begin_compare(self, row):
        self.page.compare = row
        self.say(self.page._tr("ns.cat.compare_pick"), "line", self.lay)

    def end_compare(self):
        self.page.compare = None
        self.show_row(self.page.selected())

    def compare(self, one, two):
        """Two columns: equal values muted, different ones bold; no verdict."""
        tr, page = self.page._tr, self.page
        if one.kind != two.kind:
            page.compare = None
            return self.show_row(two)
        self.row = two
        self._start()
        ctx = cc.Context(page.session, tr, page.lang())
        grid, self.pairs = QGridLayout(), []
        for c, text in enumerate(("", one.name, two.name)):
            w = nk.label(text, "value")
            w.setWordWrap(True)
            grid.addWidget(w, 0, c)
        for i, ((_c, word, a), (_d, _w, b)) in enumerate(zip(cw.compared(ctx, one), cw.compared(ctx, two))):
            same = a == b
            self.pairs.append((word, a, b, same))
            grid.addWidget(nk.label(word, "word"), i + 1, 0)
            for c, text in enumerate((a, b)):
                w = nk.label(text or "\u2014", "word" if same else "value")
                w.setWordWrap(True)
                grid.addWidget(w, i + 1, c + 1)
        self.text.addLayout(grid)
        self.text.addStretch(1)
        self.lay.addWidget(self.area, 1)
        self.button("compare_off", tr("ns.cat.compare_off"), self.end_compare, self.lay)
