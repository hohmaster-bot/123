"""The things of the new main screen (package 95.3; the drawings ergo_things.html, ergo_things_places.html): the bag, the unload and the base as rows
(picture, name, one short effect, the number between arrows, ONE main button by the kind of the thing) and the doll as two columns of cells from
head to foot. The card of a thing has everything else. The former tables stay alive out of sight: their commands and buttons are used."""
from PySide6.QtCore import QEvent, Qt
from PySide6.QtWidgets import QGridLayout, QHBoxLayout, QLineEdit, QScrollArea, QSizePolicy, QVBoxLayout, QWidget

from wp.app import does
from wp.app import gear_data as gd
from wp.app import org_data
from wp.ui import arms_menu
from wp.ui import components as cp
from wp.ui import gear_logic as gl
from wp.ui import hero_memory as hm
from wp.ui import icons as ui_icons
from wp.ui import ns_card as nc
from wp.ui import ns_kit as nk
from wp.ui import ns_look as lk
from wp.ui import ns_parts as np
from wp.ui import ns_wide as nw
from wp.ui import quick_drag
from wp.ui.tab_base import BasePage
from wp.ui.tab_doll import DollPage
from wp.ui.tab_gear import InventoryPage, gl_view
from wp.ui.tab_pouch import PouchPage

PURSE = 52                             # px at 100 %: the number of the money, of the food
NAME, COUNT, MAIN, PICTURE = 124, 24, 96, 18      # px at 100 %
ROW, CELL, GAP = 32, 27, 4
FOLDED = "screen_things_folded"
PLACES, ROOMY, MOVE = ("to_pouch", "to_bag", "to_base"), 460, 99      # the places a thing goes to by one button; px at 100 %
BUTTONS = 2                            # package 102, A13: at most the main one and the usual next place, everything else is in the card
SLOT, SQUARE = 96, 118                 # px at 100 %: the word of the place before a worn thing; the narrowest cell of the doll (4 in a row at 500)
DOLL_GRID = "doll_places"              # the folded grid of all places, among the folded sections of the hero
MAIN_KEYS = ("use", "take", "equip", "hands", "activate")
BODY = (("head", ("head", "eyes", "modifier", "neck")), ("body", ("shoulders", "back", "armor", "chest", "body")),
        ("hands", ("right_hand", "left_hand", "gloves", "fingers")), ("legs", ("belt", "belt_pouch", "legs", "feet")),
        ("near", ("magic_components", "worship_item", "camp_tools", "craft_tools", "companion", "pet")))


def facts(tr, s, it, gear):
    """The short grey words of a row: what it does, durability, weight."""
    view = gl_view(s, it.iid)
    out = does.parts(tr, s.character, it, does.statuses(s))
    if view.hp_max > 0:
        out = list(out) + [gl.durability_text(view)]
    weight = gear["weights"].get(it.iid)
    return nk.DOT.join(str(x) for x in list(out) + ([tr("ns.things.weight", n=gd.tidy(weight))] if weight else []) if x)


class ThingRows(nw.WidePage):
    """The rows in the place of the table; a mixin before one of the former pages."""
    FIND = False
    one_bar = False                        # the rows stand in the page "Things": they never scroll by themselves

    def __init__(self, block):
        super().__init__(block)
        self.kept, self.finding = {}, ""
        for b in self.rule_buttons:              # a long line of words never makes the page wider than its place
            b.setMinimumWidth(1)
        self.summary.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Preferred)
        self.away = QWidget(self)
        self.away.hide()
        for w in [self.table, self.empty] + list(self.buttons.values()):
            w.setParent(self.away)
        self.find = QLineEdit()
        self.find.setProperty("ns", "field")
        self.find.textChanged.connect(self.look_for)
        self.find.setVisible(self.FIND)
        self.inner = QWidget()
        self.inner.setObjectName("list_inner")
        self.lines = QVBoxLayout(self.inner)
        self.lines.setContentsMargins(0, 0, 0, 0)
        self.area = QScrollArea()
        self.area.setObjectName("list_area")
        self.area.setWidgetResizable(True)
        self.area.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.area.setWidget(self.inner)
        self.low = QHBoxLayout()
        self.layout().addWidget(self.find)
        self.layout().addWidget(self.area, 1)
        self.layout().addLayout(self.low)
        self.low_buttons = {}
        for key, main in self.LOW:
            b = self.low_buttons[key] = nk.Button("", "b", cp.PRIMARY if main else "")
            b.clicked.connect(lambda _=False, k=key: self.low_press(k))
            self.low.addWidget(b, 1)

    def live_in(self, area):
        """Package 102, A13: a section of the page "Things": as high as its rows, the page scrolls."""
        at = self.layout().indexOf(self.area)
        inner = self.area.takeWidget()
        self.area.setParent(self.away)
        self.layout().insertWidget(at, inner)
        inner.show()
        self.area, self.one_bar = area, True
        self.strip.setParent(self.away)            # the brands have one line for the whole page
        if self.expand_button is not None:
            self.expand_button.setParent(self.away)

    def look_for(self, text):
        self.finding = text.strip().lower()
        self._show()

    def low_press(self, key):
        if key == "catalog":
            from wp.ui.page_window import open_page
            w = open_page(self.block.win, "catalogs")
            if hasattr(w.page, "open_kind"):
                w.page.open_kind("items")
            return w
        if key == "from_bag":
            return self.from_bag()
        return self.page_act(key)

    def resizeEvent(self, event):
        """Wide enough for a button of each place, or not any more: the rows are made anew."""
        super().resizeEvent(event)
        line = round(ROOMY * lk.INK["scale"])
        if (event.oldSize().width() >= line) != (event.size().width() >= line) and self._tr is not None and self.session is not None and self.session.character is not None:
            self._show()

    def place(self):
        return {"pouch": gd.POUCH, "base": gd.BASE}.get(self.TAB, gd.BAG)

    def from_bag(self):
        """What of the bag may lie here; a press puts it in."""
        s, key = self.session, "to_pouch" if self.TAB == "pouch" else "to_base"
        gear = s.view("items")["gear"]
        rows = [it for it in gl.in_place(s.character.items, gear, gd.BAG) if key in gl.applicable(it, gear, gl_view(s, it.iid))]
        return nc.actions(self.block.win, self.low_buttons["from_bag"], self._tr("ns.things.from_bag"),
                          [(it.iid, gl.name_text(it), lambda i=it: self.item_act(key, i)) for it in rows], "" if rows else self._tr("ns.things.nothing_fits"))

    # ------------------------------------------------------------ the rows
    def put_rows(self, tr, s, items, more=None):
        super().put_rows(tr, s, items, more)
        self.fill_rows(tr, s, items)

    def sections(self, items, gear):
        """((title or "", things), ...): in the bag first what can be used or put on."""
        s = self.session
        return (("", sorted(items, key=lambda it: self.main_key(it, gear, s) == "")),)

    def main_key(self, it, gear, s):
        fit = gl.applicable(it, gear, gl_view(s, it.iid))
        return next((k for k in MAIN_KEYS if k in fit), "")

    def fill_rows(self, tr, s, items):
        gear, scale = s.view("items")["gear"], lk.INK["scale"]
        cp.drop_focus(self.inner)
        nk.clear(self.lines)
        self.kept = {}
        self.lines.setSpacing(max(1, nk.px(scale, "between_y") // 2))
        self.low.setSpacing(nk.px(scale, "between_x"))
        self.find.setPlaceholderText(tr("ns.find"))
        for key, b in self.low_buttons.items():
            b.setText(tr("ns.things." + key))
        shown = [it for it in items if self.finding in it.name.lower()]
        for title, part in self.sections(shown, gear):
            if title:
                self.lines.addWidget(nk.section(tr(title)))
            for it in part:
                self.lines.addWidget(self.row_of(tr, s, it, gear))
        if not shown:
            self.lines.addWidget(nk.label(tr("ns.things.none"), "word"))
        elif self.expanded() and not self.one_bar:                 # package 101, B8
            nw.columns(self.lines, self.width(), scale)
        if not self.one_bar:
            self.lines.addStretch(1)

    def row_of(self, tr, s, it, gear):
        scale, kept = lk.INK["scale"], self.kept.setdefault(it.iid, {})
        w = QWidget()
        w.setObjectName("list_inner")
        w.setFixedHeight(round(ROW * scale))
        lay = QHBoxLayout(w)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(nk.px(scale, "between_x"))
        name = kept["name"] = nk.Button(org_data.with_brand(s, tr, it, gl.name_text(it)), "b", look=lk.OPEN)
        name.sign = ""
        nk.paint(name, "left", True)
        colors, toks = self.colors(s), ui_icons.tokens(self.block.win, s)[0]
        spent = it.iid in gear["spent"]
        name.setIcon(ui_icons.item_icon(s, it, gear, toks, round(PICTURE * scale), colors["muted" if spent else "text"]))
        name.setIconSize(ui_icons.size(round(PICTURE * scale)))
        name.setToolTip(self.hover(s, it, gear))
        name.setFixedWidth(round((NAME + PICTURE) * scale))
        name.clicked.connect(lambda _=False, x=it: self.open_card(x))
        name.asked.connect(lambda x=it: self.open_card(x))
        quick_drag.source(self.block.win, name, lambda _pos, i=it.iid: quick_drag.cells(self.block.win, "item", i))
        lay.addWidget(name)
        lay.addWidget(nk.Elided(facts(tr, s, it, gear), "word"), 1)
        fit = gl.applicable(it, gear, gl_view(s, it.iid))
        text = gl.charges_text(gear, it.iid)
        if "minus" in fit or "plus" in fit:
            step = kept["count"] = nk.Stepper(lambda n, x=it: self.item_act("plus" if n > 0 else "minus", x), "line")
            step.put(text)
            step.set_scale(scale, least=COUNT, near=True)
            lay.addWidget(step)
        elif text:
            lay.addWidget(nk.label(text, "line"))
        key = self.main_key(it, gear, s)
        moves = (["use_other"] if key == "use" and "use_other" in fit else []) + [k for k in PLACES if k in fit and not (k == "to_bag" and key == "take")]
        if self.width() >= round(ROOMY * scale):                       # package 101, B3: a press = the thing lies there
            for k in moves[:BUTTONS - bool(key)]:
                b = kept[k] = nk.Button(tr("ns.things.do." + k), "b")
                b.clicked.connect(lambda _=False, k=k, x=it: self.item_act(k, x))
                b.setFixedWidth(round(MOVE * scale))
                lay.addWidget(b)
        elif moves:                                                    # a narrow page: one button with the places
            b = kept["move"] = nk.Button("", "b", look=lk.OPEN)
            b.setToolTip(tr("ns.things.move"))
            b.setAccessibleName(tr("ns.things.move"))
            b.setFixedWidth(nk.px(scale, "drop"))
            b.clicked.connect(lambda _=False, at=b, x=it: nc.actions(self.block.win, at, x.name, [
                (k, tr("ns.things.do." + k), lambda k=k: self.item_act(k, x)) for k in moves]))
            lay.addWidget(b)
        if key:
            words = ("gear.deactivate" if it.activated else "gear.activate") if key == "activate" else "ns.things.do." + key
            b = kept["main"] = nk.Button(tr(words), "b")
            b.clicked.connect(lambda _=False, k=key, x=it: self.item_act(k, x))
            b.setFixedWidth(round(MAIN * scale))
            lay.addWidget(b)
        elif len(moves) < BUTTONS or self.width() < round(ROOMY * scale):
            empty = QWidget()
            empty.setFixedWidth(round(MAIN * scale))
            lay.addWidget(empty)
        return w

    def pick(self, iid):
        """A press on a stamp: the row of the thing gets the focus."""
        if iid not in self.kept:
            return False
        self.kept[iid]["name"].setFocus()
        self.area.ensureWidgetVisible(self.kept[iid]["name"])
        return True


class NewBag(ThingRows, InventoryPage):
    """Above the things the money and the food as numbers between arrows; a press on the name opens the card to type them."""
    FIND = True
    LOW = (("catalog", True), ("new_item", False), ("drop_bag", False))

    def __init__(self, block):
        super().__init__(block)
        self.wealth.setParent(self.away)
        self.purse = nk.Grid(2)
        self.money = np.Counter(lambda d: self.run("set_money", value=self.session.character.coins + d), lambda _b: self.type_money())
        self.food = np.Counter(lambda d: self.set_food(d), lambda _b: self.type_food())
        self.purse.put(self.money)
        self.purse.put(self.food)
        self.layout().insertWidget(0, self.purse)
        self.second = QHBoxLayout()              # what is about the page, not about the things
        for b in [*self.rule_buttons] + ([self.expand_button] if self.expand_button is not None else []):
            self.second.addWidget(b, 1)
        self.layout().addLayout(self.second)

    def set_food(self, more):
        count, weight = self.session.view("items")["gear"]["food"]
        return self.run("set_food", count=max(0, count + more), weight_l=weight)

    def type_money(self):
        def fill(card):
            card.head(self._tr("gear.money"), str(gd.tidy(self.session.character.coins)))
            keep = lambda: self.keep_money(card.fields["n"].text())        # noqa: E731
            card.line(card.field("n", str(gd.tidy(self.session.character.coins)), lambda: card.press(keep)))
            card.note(self._tr("gear.money_hint"))
            card.button("save", self._tr("do.save"), keep, kind=cp.PRIMARY)
        return self.typed(fill, self.money)

    def keep_money(self, text):
        value = gd.money_parse(text)
        return self.say(self._tr("gear.money_bad")) if value is None else self.run("set_money", value=value)

    def type_food(self):
        count, weight = self.session.view("items")["gear"]["food"]

        def fill(card):
            keep = lambda: self.keep_food(card.fields["n"].text(), card.fields["w"].text())        # noqa: E731
            card.head(self._tr("gear.food"), self._tr("ns.things.food_l", n=gd.tidy(count * weight)))
            card.named(self._tr("ns.things.food_n"), card.field("n", str(count), lambda: card.press(keep)))
            card.named(self._tr("ns.things.food_w"), card.field("w", str(gd.tidy(weight)), lambda: card.press(keep)))
            card.note(self._tr("gear.food_hint"))
            card.button("save", self._tr("do.save"), keep, kind=cp.PRIMARY)
        return self.typed(fill, self.food)

    def keep_food(self, count, weight):
        n, w = gd.money_parse(count), gd.money_parse(weight)
        return self.say(self._tr("ns.things.food_bad")) if n is None or w is None else self.run("set_food", count=int(n), weight_l=float(w))

    def typed(self, fill, at):
        card = nc.show(self.block.win, fill, at)
        next(iter(card.fields.values())).setFocus()
        next(iter(card.fields.values())).selectAll()
        return card

    def show_data(self, tr, s):
        super().show_data(tr, s)
        gear, scale = s.view("items")["gear"], lk.INK["scale"]
        count, weight = gear["food"]
        self.money.put(tr("gear.money"), gd.tidy(s.character.coins), least=False, on=False)
        self.food.put(tr("gear.food") + (nk.DOT + tr("ns.things.food_l", n=gd.tidy(count * weight)) if count and weight else ""), count, least=count <= 0, on=False)
        for c in (self.money, self.food):
            c.set_scale(scale)
            c.value.setFixedWidth(round(PURSE * scale))
        nk.paint(nk.paint(self.money.value, "tight", True), "ns", "framed")               # package 101, B6
        nk.paint(self.money.value, "tone", "danger" if s.character.coins < 0 else "")
        self.purse.set_scale(scale)
        self.second.setSpacing(nk.px(scale, "between_x"))
        self.low_buttons["drop_bag"].setText(self.buttons["drop_bag"].text())
        self.low_buttons["drop_bag"].setToolTip(tr("gear.drop_bag_hint"))


class NewPouch(ThingRows, PouchPage):
    LOW = (("from_bag", True), ("catalog", False))

    def live_in(self, area):
        super().live_in(area)
        self.summary.setParent(self.away)          # the heading of the section says it

    def sections(self, items, gear):
        return (("", list(items)),)


class NewBase(ThingRows, BasePage):
    """First the things that only lie here, then the buffs of the base."""
    LOW = (("from_bag", True), ("new_base_item", False))

    def __init__(self, block):
        super().__init__(block)
        self.downtime.setParent(self.away)       # attention is spent only in "Downtime" (package 95)

    def sections(self, items, gear):
        buffs = [it for it in items if it.base_buff]
        things = [it for it in items if not it.base_buff]
        return tuple(x for x in (("ns.things.lie", things), ("ns.things.buffs", buffs)) if x[1])


class NewDoll(DollPage):
    """The worn things as rows, the place before each; under them the grid of ALL places from head to foot, no figure [OWNER 05:13]: worn = filled,
    empty = dashed; a press on an empty one lists what fits, on a full one opens its card. The grid folds alone."""

    def __init__(self, block):
        super().__init__(block)
        self.cells, self.titles, self.kept, self.columns_now = {}, {}, {}, 0
        self.body = QWidget()
        self.body.setObjectName("list_inner")
        col = self.col = QVBoxLayout(self.body)
        col.setContentsMargins(0, 0, 0, 0)
        self.worn = QVBoxLayout()
        self.worn.setContentsMargins(0, 0, 0, 0)
        col.addLayout(self.worn)
        self.every = nk.Button("", "plain", look=lk.OPEN)
        nk.paint(self.every, "left", True)
        self.every.clicked.connect(lambda _=False: self.fold_grid())
        col.addWidget(self.every)
        self.places = QWidget()
        self.places.setObjectName("list_inner")
        grids = self.grids = QVBoxLayout(self.places)
        grids.setContentsMargins(0, 0, 0, 0)
        known = [e for _p, entries in BODY for e in entries]
        for part, entries in BODY + (("more", tuple(e for e in gd.ENTRY_IDS if e not in known)),):       # a place this drawing does not know stands at the end
            if not entries:
                continue
            t = self.titles[part] = nk.label("", "word")
            holder = self.titles[part + ":grid"] = QWidget()
            holder.setObjectName("list_inner")
            QGridLayout(holder).setContentsMargins(0, 0, 0, 0)
            for e in entries:
                b = self.cells[e] = nk.Button("", "b", look=lk.OPEN)
                b.sign = ""
                b.clicked.connect(lambda _=False, x=e: self.click(x))
                b.asked.connect(lambda x=e: self.click(x))
            grids.addWidget(t)
            grids.addWidget(holder)
        col.addWidget(self.places)
        self.area = QScrollArea()
        self.area.setObjectName("list_area")
        self.area.setWidgetResizable(True)
        self.area.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.area.setWidget(self.body)
        self.away = QWidget(self)
        self.away.hide()
        self.scroll.setParent(self.away)
        self.summary.setParent(self.away)
        self.keep.setParent(None)
        self.keep_button = nk.Button("", "b")
        self.keep_button.clicked.connect(lambda _=False: arms_menu.ask_keep(self.block.win, self.run))
        self.unarmed_button = nk.Button("", "b", look=lk.OPEN)
        self.unarmed_button.clicked.connect(lambda _=False: self.unarmed())
        low = QHBoxLayout()
        low.addWidget(self.keep_button, 1)
        low.addWidget(self.unarmed_button, 1)
        self.layout().addWidget(self.area, 1)
        self.layout().addLayout(low)

    def live_in(self, area):
        ThingRows.live_in(self, area)

    # ------------------------------------------------------------ the grid
    def fold_grid(self):
        hm.turned(self.block.win, FOLDED, DOLL_GRID, self.places.isVisibleTo(self))
        self.show_data(self._tr, self.session)

    def place_cells(self, scale):
        """So many equal cells in a row as fit, never fewer than two."""
        n = max(2, (self.width() + GAP) // (round(SQUARE * scale) + GAP))
        if n == self.columns_now:
            return
        self.columns_now = n
        for part, entries in BODY + (("more", tuple(e for e in self.cells if e not in [x for _p, es in BODY for x in es])),):
            holder = self.titles.get(part + ":grid")
            if holder is None:
                continue
            lay = holder.layout()
            while lay.count():
                lay.takeAt(0)
            for i, e in enumerate(entries):
                lay.addWidget(self.cells[e], i // n, i % n)
            for i in range(max(n, lay.columnCount())):
                lay.setColumnStretch(i, 1 if i < n else 0)

    def slot_word(self, tr, e):
        return tr("ns.slot." + e) if tr("ns.slot." + e) != "ns.slot." + e else tr("slot." + e)

    def show_data(self, tr, s):
        super().show_data(tr, s)
        if not hasattr(self, "unarmed_button"):
            return
        scale, v = lk.INK["scale"], s.view("items")
        gear, items = v["gear"], {it.iid: it for it in s.character.items}
        self.col.setSpacing(max(1, round(4 * scale)))
        self.grids.setSpacing(max(1, round(3 * scale)))
        self.fill_worn(tr, s, gear, items, scale)
        folded = DOLL_GRID in (hm.get(s, FOLDED, ()) or ())
        self.every.setText(tr("ns.doll.every", n=len(self.cells)))
        self.every.sign = lk.RIGHT if folded else lk.UP
        self.places.setVisible(not folded)
        self.place_cells(scale)
        for part, holder in self.titles.items():
            if part.endswith(":grid"):
                holder.layout().setSpacing(GAP)
            else:
                holder.setText(tr("ns.doll." + part))
        for e, b in self.cells.items():
            it = items.get(self.held.get(e, ""))
            word = self.slot_word(tr, e)
            b.setText(word)
            b.setFixedHeight(round(CELL * scale))
            full = it is not None or e == gd.POUCH_SLOT and bool(gear["pouch"][0])
            nk.paint(b, "place", "full" if full else "empty")            # worn = filled, empty = dashed
            b.setToolTip(self.hover(s, it, gear) if it is not None else tr("gear.slot_pouch_hint" if e == gd.POUCH_SLOT else "gear.slot_empty_hint"))
            b.setAccessibleName("%s: %s" % (word, it.name if it is not None else tr("ns.things.none")))
            b.update()
        self.keep_button.setText(tr("arms.keep"))
        self.keep_button.setToolTip(tr("arms.keep_tip"))
        cp.grey(self.keep_button, any(self.held.get(e) for e in gd.HAND_ENTRIES), "empty_hands")
        self.unarmed_button.setText(tr("ns.doll.unarmed"))
        self.unarmed_button.setVisible(bool(self.ready_tiles))

    def fill_worn(self, tr, s, gear, items, scale):
        """The place, the thing, its facts, "Take off"."""
        cp.drop_focus(self.body)
        nk.clear(self.worn)
        self.kept, seen = {}, set()
        self.worn.setSpacing(max(1, nk.px(scale, "between_y") // 2))
        for e in [x for _p, entries in BODY for x in entries] + [x for x in self.cells if x not in [y for _p, es in BODY for y in es]]:
            it = items.get(self.held.get(e, ""))
            if it is None or it.iid in seen:
                continue
            seen.add(it.iid)
            w, kept = QWidget(), self.kept.setdefault(it.iid, {})
            w.setObjectName("list_inner")
            w.setFixedHeight(round(ROW * scale))
            lay = QHBoxLayout(w)
            lay.setContentsMargins(0, 0, 0, 0)
            lay.setSpacing(nk.px(scale, "between_x"))
            slot = nk.Elided(self.slot_word(tr, e), "word")
            slot.setFixedWidth(round(SLOT * scale))
            name = kept["name"] = nk.Button(org_data.with_brand(s, tr, it, gl.name_text(it)), "b", look=lk.OPEN)
            name.sign = ""
            nk.paint(name, "left", True)
            name.setToolTip(self.hover(s, it, gear))
            name.setFixedWidth(round((NAME + PICTURE) * scale))
            for signal in (name.clicked, name.asked):
                signal.connect(lambda *_a, x=it: self.open_card(x))
            quick_drag.source(self.block.win, name, lambda _pos, i=it.iid: quick_drag.cells(self.block.win, "item", i))
            off = kept["unequip"] = nk.Button(tr("ns.things.do.unequip"), "b")
            off.clicked.connect(lambda _=False, x=it: self.item_act("unequip", x))
            off.setFixedWidth(round(MAIN * scale))
            lay.addWidget(slot)
            lay.addWidget(name)
            lay.addWidget(nk.Elided(facts(tr, s, it, gear), "word"), 1)
            lay.addWidget(off)
            self.worn.addWidget(w)
        if not seen:
            self.worn.addWidget(nk.label(tr("ns.doll.nothing"), "word"))

    def resizeEvent(self, event):
        super().resizeEvent(event)
        if event.oldSize().width() != event.size().width() and self._tr is not None and self.session is not None and self.session.character is not None:
            self.show_data(self._tr, self.session)

    def unarmed(self):
        """The fists: always ready; the base one and its copies."""
        found = [(iid, t.item.text(), lambda i=iid: self.click_ready(i)) for iid, t in self.ready_tiles.items()]
        return nc.actions(self.block.win, self.unarmed_button, self._tr("gear.ready"), found)

    def popup(self, menu):
        """What the former menu offers, as the card of the place."""
        at = next((self.cells[e] for e in self.cells if self.cells[e].hasFocus() or self.cells[e].underMouse()), self.unarmed_button)
        return nc.of_menu(self.block.win, at, "", menu)

    def pick(self, iid):
        b = next((self.cells[e] for e, i in self.rows if i == iid and e in self.cells), None)
        if b is not None:
            b.setFocus()
        return b is not None

    def eventFilter(self, obj, event):
        return False if event.type() == QEvent.Resize else super().eventFilter(obj, event)
