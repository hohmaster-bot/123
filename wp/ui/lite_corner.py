"""Lite as small parts at the edges of the screen (package 96.1; drawings ergo_lite.html, ergo_lite_more.html), in the place of the panels
with pages (lite_window.py, whose window, plates, dragging, places and message rules are used). Two ready arrangements: CORNERS and LEFT.

A part the player moved in the editor mode stands where he left it: its place id = "<look>@<monitor>/<part>", so every monitor and every
arrangement remembers its own. Everything not moved is put by place(): the resources at the upper left (a second row where the actions
leave no room), under them the statuses and the buttons; the actions and the class row at the upper right; the AC with the saves at the
lower right; the keys of the wheels and over them the creatures at the lower left. One small card at a time (ns_card.py), closed by a
press beside it; the window with the tabs is closed only by its cross, its button or its key (lite_rest.py)."""
from PySide6.QtCore import QRect
from PySide6.QtGui import QGuiApplication, QRegion

from wp.app import lite_data as ld
from wp.app import quick_more as qm
from wp.app.session import EDITOR_TOPICS, SETTINGS_TOPICS
from wp.theme import qss
from wp.ui import components as cp
from wp.ui import lite_fight as lf
from wp.ui import lite_parts as lp
from wp.ui import lite_pick
from wp.ui import look
from wp.ui import ns_kit as nk
from wp.ui import ns_look
from wp.ui.lite_engine import ALL, Engine
from wp.ui.lite_parts import CORNERS, px
from wp.ui.lite_rest import RestPart
from wp.ui.lite_window import PERCENT, LiteWindow, Plate

RES, STATUS, MENU, ACTIONS, DEFENSE, CLASS, BEASTS, KEYS, SAY, REST = PARTS = (
    "resources", "statuses", "menu", "actions", "defense", "class", "beasts", "keys", "message", "rest")
KINDS = {RES: lp.Resources, STATUS: lp.Statuses, MENU: lp.Buttons, SAY: lp.Message, ACTIONS: lf.Actions, DEFENSE: lf.Defense,
         CLASS: lf.ClassRow, BEASTS: lf.Beasts, KEYS: lf.Keys, REST: RestPart}
WHEELS = {"summons", "spells", "attacks", "maneuvers", "items", "sheet", "training"}
ENGINE = "corner:"                     # the plates of the parts among the plates of the window


class CornerPlate(Plate):
    """Moved by its head in the editor mode; its size is that of its content."""

    def show_at(self, rect):
        super().show_at(rect)
        self.corner.hide()
        self.cross.hide()


class CornerLite(LiteWindow):
    look = lite_pick.CORNERS

    def __init__(self, mode):
        super().__init__(mode)
        self.engine, self.rest_open, self.asked = Engine(self), False, False
        self.parts, self.hero = {}, self.session.opened
        for kind in PARTS:
            part = self.parts[kind] = KINDS[kind](self)
            self.plates[ENGINE + kind] = CornerPlate(self, ENGINE + kind, part)

    # ------------------------------------------------------------ on and off
    def begin(self):
        """Lite is shown: its blocks stand in the place of those of the sleeping window."""
        if self.hero is not self.session.opened:
            self.hero, self.asked, self.rest_open = self.session.opened, False, False
        self.engine.on()

    def end(self):
        self.engine.off()
        self.hide()

    # ------------------------------------------------------------ what the rest of the program asks of a Lite
    @property
    def life(self):
        return self.engine["resources"]

    def ready(self, kind):
        if kind == ld.LIFE:
            return self.engine["resources"]
        return super().ready(kind)

    def shown(self):
        if self.mode.folded:
            return super().shown()
        return tuple(ENGINE + k for k in PARTS if self.parts[k].here())

    def place_id(self, kind):
        if not kind.startswith(ENGINE):
            return super().place_id(kind)
        a = self.area()
        name = "" if self.fixed is not None else QGuiApplication.primaryScreen().name()
        return "%s@%s%dx%d/%s" % (self.look, name, a.width(), a.height(), kind[len(ENGINE):])

    def show_page(self, pid):
        """A page of the former Lite = its first tab in the window with the tabs."""
        page = qm.page_of(self.session, pid)
        return page is not None and any(self.show_kind(k) for k in qm.tabs_of(page)[:1])

    def show_kind(self, kind):
        tabs = self.engine["tabs"]
        if kind == ld.QUICK:
            menu = self.parts[MENU]
            return bool(menu.quick(menu.buttons["more"]))
        return bool(kind in tabs.open_tabs() and tabs.select(kind))

    def open_rest(self, on=None):
        """The window "Everything else": its button and its key turn it, its cross closes it."""
        on = not self.rest_open if on is None else bool(on)
        if on:
            self.engine.catch_up()
        if on and not self.rest_open and not self.asked:
            self.asked = True                  # the first time: the tab the hero had open last
            self.parts[REST].begin()
        if on != self.rest_open:
            self.rest_open = on
            if not on and self.win.expanded:
                self.win.expand_block(None)
            self.parts[MENU].refresh(self.session)
        self.place()
        return True

    # ------------------------------------------------------------ show
    def apply_look(self):
        prof, theme = self.profile(), self.win.theme()
        opacity = prof.get("opacity") or (theme["overlay_opacity"] if theme.get("skin") else CORNERS["opacity"])
        if self.mode.passing:                        # package 97: a skin says itself how pale its glass may be with every number still readable
            opacity = min(opacity, theme.get("overlay_through") or CORNERS["opacity_through"])
        theme = look.over_game(self.win, theme, opacity)
        self.scale = float(prof.get("scale", PERCENT)) / PERCENT
        self.colors = look.tokens(self.win, theme, scale=self.scale)
        ns_look.dress(self.colors, self.scale)
        ns_look.words(self.win.tr)
        shell = qss.load_shell()
        sizes = {k: int(max(shell["min_font_px"], v * self.scale)) for k, v in (
            ("number", 16), ("hp", 20), ("caption", CORNERS["font"]), ("button", CORNERS["button"]))}
        style = look.style(self.win, theme, scale=self.scale) + qss.lite_qss(self.colors, opacity, sizes)
        if style != self.styleSheet():
            self.setStyleSheet(style)
        self.engine.dress(self.colors, self.scale, self.win.tr)
        for kind, p in self.plates.items():
            if kind.startswith(ENGINE):
                p.block.apply_look(self.colors, self.scale, self.session)
            else:
                self._dress(p.block)
        self.refresh_all()

    def show_passing(self):
        """The clicks go through or come back: the plates get paler, the mark stands on its button."""
        self.apply_look()

    def refresh_all(self):
        if self.mode.folded:
            return super().refresh_all()
        self.engine.refresh()
        self._parts()
        self.place()
        return None

    def _parts(self, topics=(ALL,)):
        cp.outdated(self.parts[SAY].label, self.session.character)
        for kind, part in self.parts.items():
            if kind != KEYS or ALL in topics or WHEELS & set(topics):          # a wheel comes or goes with what is in it, not with the HP
                part.refresh(self.session)

    def on_topics(self, topics):
        if not self.mode.on or self.win.gone:
            return
        if tuple(topics) in (SETTINGS_TOPICS, EDITOR_TOPICS) or self.mode.folded:
            return super().on_topics(topics)
        if self.hero is not self.session.opened:           # another hero: his own tab of last time
            self.hero, self.asked = self.session.opened, False
            if self.rest_open:
                self.engine.refresh()
                self.asked = True
                self.parts[REST].begin()
        self.engine.refresh(topics if ALL not in topics else (ALL,))
        self._parts(topics)
        self.place()
        return None

    # ------------------------------------------------------------ the message
    def say(self, text, state=""):
        label = self.parts[SAY].label
        cp.say(label, text, state)
        nk.paint(label, "plain", not state or None)
        cp.outdated(label, self.session.character)
        self.adapt_soon()

    @property
    def message(self):
        return self.parts[SAY].label

    def key_tip(self, key, action):
        got = self.mode.hotkeys.keys.get(action, "")
        return self.win.tr(key) + (" (%s)" % got if got else "")

    # ------------------------------------------------------------ the places
    def low(self, kind, w):
        return self.plates[kind].block.least_height(w) + self.head() if kind.startswith(ENGINE) else super().low(kind, w)

    def place(self):
        if self.mode.folded:
            return super().place()
        area = self.area()
        if self.geometry() != area:
            self.setGeometry(area)
        for kind, plate in self.plates.items():
            if not kind.startswith(ENGINE):
                plate.hide()
        there = [k for k in PARTS if self.parts[k].here()]
        homes = (self._left if self.look == lite_pick.LEFT else self._corners)(there, area.width(), area.height())
        saved, self.placed = self.places(), {}
        for kind in PARTS:
            plate = self.plates[ENGINE + kind]
            if kind not in there:
                plate.hide()
                continue
            x, y, w, h = homes[kind]
            own = saved.get(self.place_id(ENGINE + kind))
            if own and own[2]:
                x, y = own[0], own[1]
            rect = self.kept(QRect(x, y, w, h + self.head()), plate)
            self.placed[ENGINE + kind] = rect
            plate.head.setText(self.win.tr("lite.corner.part." + kind) if self.editing() else "")
            plate.show_at(rect)
            plate.show()
        if REST in there:
            self.plates[ENGINE + REST].raise_()
        self.update_mask()
        return None

    def kept(self, r, plate, sized=False):
        """Inside the screen; a part has the size of its content and no least width."""
        wide, tall = self.area().width(), self.area().height()
        near = px(self.scale, "edge") * 2 if plate.start is not None else 0
        w, h = min(r.width(), wide), min(r.height(), tall)
        x, y = max(0, min(r.x(), wide - w)), max(0, min(r.y(), tall - h))
        x = 0 if x <= near else wide - w if wide - w - x <= near else x
        y = 0 if y <= near else tall - h if tall - h - y <= near else y
        return QRect(x, y, w, h)

    def _size(self, kind, room):
        w, h = self.parts[kind].want(max(1, room))
        return int(w), int(h)

    def _corners(self, there, wide, tall):
        s, out, up = self.scale, {}, self.head()
        edge, gap = px(s, "edge"), px(s, "gap")
        end = wide - (px(s, "right") if wide >= round(1200 * s) else edge)      # the chat of the game; a small screen has no room to spare
        w, h = self._size(ACTIONS, end - edge)
        out[ACTIONS] = (end - w, edge, w, h)
        rw, rh = self._size(RES, end - w - 2 * edge)
        out[RES] = (edge, edge, rw, rh)
        y = edge + rh + up + gap
        for kind in (STATUS, MENU):
            if kind in there:
                pw, ph = self._size(kind, min(px(s, "chips_w"), end - edge))
                out[kind] = (edge, y, pw, ph)
                y += ph + up + gap + 2
        if CLASS in there:
            pw, ph = self._size(CLASS, end - edge)
            top = edge + h + up + gap
            for kind in (RES, STATUS, MENU):       # beside the parts at the left, else lower
                if kind in out and out[kind][0] + out[kind][2] + gap > end - pw and top < out[kind][1] + out[kind][3] + up:
                    top = out[kind][1] + out[kind][3] + up + gap
            out[CLASS] = (end - pw, top, pw, ph)
        dw, dh = self._size(DEFENSE, end - edge)
        out[DEFENSE] = (end - dw, tall - edge - dh - up, dw, dh)
        low = self._foot(there, out, edge, tall, out[DEFENSE][0] - edge - gap)
        if SAY in there:
            pw, ph = self._size(SAY, dw)
            out[SAY] = (end - pw, tall - edge - dh - up - gap - ph - up, pw, ph)
        self._rest(there, out, edge, y, low, wide)
        return out

    def _foot(self, there, out, edge, tall, room):
        """The keys and over them the creatures; returns where the free part ends."""
        gap, up, low = px(self.scale, "gap"), self.head(), tall - edge
        for kind in (KEYS, BEASTS):
            if kind in there:
                w, h = self._size(kind, room)
                low -= h + up
                out[kind] = (edge, low, w, h)
                low -= gap
        return low

    def _rest(self, there, out, x, y, low, wide):
        if REST not in there:
            return
        w, h = self._size(REST, wide)
        least = px(self.scale, "rest_least")
        room = low - y - self.head()
        if room < least:                       # a low screen: over the creatures, never cut to nothing
            room = max(least, self.area().height() - y - self.head() - px(self.scale, "edge"))
        out[REST] = (x, y, min(w, wide - x), min(h, room))

    def _left(self, there, wide, tall):
        """Everything one under another at the left edge."""
        s, out, up = self.scale, {}, self.head()
        edge, gap = px(s, "edge"), px(s, "gap")
        room, y = px(s, "left_w"), edge
        for kind in (RES, ACTIONS, STATUS, CLASS, MENU, DEFENSE):
            if kind in there:
                w, h = self._size(kind, room if kind in (RES, STATUS, MENU) else wide - edge)
                out[kind] = (edge, y, w, h)
                y += h + up + gap
        low = self._foot(there, out, edge, tall, max(room, px(s, "chips_w")))
        right = edge + max(v[2] for k, v in out.items()) + gap
        if SAY in there:
            w, h = self._size(SAY, wide - right - edge)
            out[SAY] = (right, tall - edge - h - up, w, h)
        self._rest(there, out, right, edge, low, wide)
        return out

    def update_mask(self):
        region = QRegion()
        for kind in self.shown():
            plate = self.plates[kind]
            if not kind.startswith(ENGINE) or self.editing():
                region += QRegion(plate.geometry())
            else:
                region += plate.block.region().translated(plate.pos() + plate.block.pos())
        self.setMask(region)

    def covered(self):
        """The share of the screen under the parts (the window with the tabs is open only while it is read)."""
        a, total = self.area(), 0
        for kind in self.shown():
            if kind != ENGINE + REST:
                total += sum(r.width() * r.height() for r in self.plates[kind].block.region())
        return total / max(1, a.width() * a.height())
