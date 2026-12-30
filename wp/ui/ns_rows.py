"""The pages of the group "Hero" as rows (package 95.5): one row for each ability, its text folded; a press unfolds the text with the buttons
of that row. A mixin before one of the former pages: its table, buttons and commands stay alive out of sight, the rows work through them."""
from PySide6.QtCore import Qt, QTimer
from PySide6.QtWidgets import QApplication, QHBoxLayout, QLineEdit, QScrollArea, QVBoxLayout, QWidget

from wp.ui import components as cp
from wp.ui import ns_kit as nk
from wp.ui import ns_look as lk
from wp.ui import ns_wide as nw
from wp.ui.tab_pages import EDIT, REMOVE

INDENT, CATALOG = "    ", "catalog"
IN_ROW = 3                             # so many buttons of an unfolded row stand side by side


class HeroRows(nw.WidePage):
    KEEP = ()                          # the names of widgets of the former page that stand in the rows
    KIND = ""                          # the kind of the catalog "+ From the catalog" opens
    AGAIN = 40                         # ms: is the button of the mouse still down?
    LOW = ()                           # (key, main): the buttons below, act(key)

    def __init__(self, block):
        super().__init__(block)
        self.kept, self.unfolded, self.picked = {}, set(), ""
        self.away = QWidget(self)
        self.away.hide()
        for w in [self.summary, self.table, self.empty] + list(self.buttons.values()) + ([self.expand_button] if self.expand_button is not None else []):
            w.setParent(self.away)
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
        self.low_buttons = {}
        for key, main in self.LOW:
            b = self.low_buttons[key] = nk.Button("", "b", cp.PRIMARY if main else "")
            b.clicked.connect(lambda _=False, k=key: self.press(k))
            self.low.addWidget(b, 1)
        for b in self.rule_buttons:              # the rule documents of the tab stand below, out of the way of the rows
            self.low.addWidget(b, 1)
        self.wide_button = nk.Button("", "b", look=lk.OPEN)
        self.wide_button.clicked.connect(lambda _=False: self.toggle_expand())
        self.wide_button.setVisible(self.expand_button is not None)
        self.low.addWidget(self.wide_button, 1)
        self.layout().addWidget(self.area, 1)
        self.layout().addLayout(self.low)
        self.ready = True

    # ------------------------------------------------------------ the frame
    def show_data(self, tr, s):
        super().show_data(tr, s)
        if not getattr(self, "ready", False):
            return
        at = self.area.verticalScrollBar().value()
        cp.drop_focus(self.inner)
        self.there = {name: not getattr(self, name).isHidden() for name in self.KEEP if getattr(self, name, None) is not None}
        for name in self.KEEP:
            w = getattr(self, name, None)
            if w is not None:
                self.lines.removeWidget(w)
                w.setParent(self.away)
        nk.clear(self.lines)
        self.kept = {}
        self.lines.setSpacing(max(1, nk.px(lk.INK["scale"], "between_y") // 2))
        self.low.setSpacing(nk.px(lk.INK["scale"], "between_x"))
        for key, b in self.low_buttons.items():
            b.setText(self.low_words(tr, key))
        nw.say(self.block, tr, self.wide_button)
        self.content(tr, s)
        if self.expanded():                   # package 101, B8: a wide page has columns
            nw.columns(self.lines, self.width(), lk.INK["scale"])
        self.lines.addStretch(1)
        self.inner.layout().activate()
        self.area.verticalScrollBar().setValue(at)

    def press(self, key):
        return self.open_catalog() if key == CATALOG else super().press(key)

    def open_catalog(self):
        from wp.ui.page_window import open_page
        w = open_page(self.block.win, "catalogs")
        if hasattr(w.page, "open_kind"):
            w.page.open_kind(self.KIND)
        return w

    def low_words(self, tr, key):
        if key == CATALOG:
            return tr("ns.things.catalog")
        return tr("tabs_page.%s.%s" % (self.TAB, key))

    def selected(self):
        """The row whose name or button was pressed last; the former page asks here."""
        if not getattr(self, "ready", False):
            return super().selected()
        return next((r for r in self.rows if r is not None and self.row_key(r) == self.picked), None)

    @staticmethod
    def row_key(row):
        return row[0]

    # ------------------------------------------------------------ the parts
    def title(self, text):
        w = nk.section(text)
        self.lines.addWidget(w)
        return w

    def note(self, text, ns="word"):
        w = nk.label(text, ns)
        w.setWordWrap(True)
        self.lines.addWidget(w)
        return w

    def pair(self, name, value, tip=""):
        w = QWidget()
        w.setObjectName("list_inner")
        lay = QHBoxLayout(w)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.addWidget(nk.Elided(name, "word"), 1)
        lay.addWidget(nk.label(value, "line", Qt.AlignRight))
        w.setToolTip(tip)
        self.lines.addWidget(w)

    def place(self, name):
        """A widget of the former page among the rows."""
        w = getattr(self, name, None)
        if w is not None:
            self.lines.addWidget(w)
            w.setVisible(self.there.get(name, False))

    def field(self, text, keep, hint=""):
        """A field kept at Enter and when the focus leaves. The page is built anew by every command, so a press of the mouse that takes the
        focus away is let through first; words of a hero who was closed meanwhile go to nobody."""
        f, hero = QLineEdit(text), self.session.name
        f.setProperty("ns", "field")
        f.setPlaceholderText(hint)

        def store(words):
            if QApplication.mouseButtons() != Qt.NoButton:
                QTimer.singleShot(self.AGAIN, self, lambda: store(words))
            elif self.session.character is not None and self.session.name == hero:
                keep(words)
        f.returnPressed.connect(lambda: store(f.text().strip()))
        f.editingFinished.connect(lambda: QTimer.singleShot(0, self, lambda words=f.text().strip(): store(words)))
        self.lines.addWidget(f)
        return f

    def buttons_line(self, made):
        """Buttons side by side, IN_ROW in a line; made = ((key, text, do, {enabled, tip, checked}), ...)."""
        out, gone = {}, [m for m in made if cp.deletes(m[0])]
        made = [m for m in made if m not in gone]
        for at in range(0, len(made), IN_ROW):
            w = QWidget()
            w.setObjectName("list_inner")
            lay = QHBoxLayout(w)
            lay.setContentsMargins(0, 0, 0, 0)
            lay.setSpacing(nk.px(lk.INK["scale"], "between_x"))
            for key, text, do, more in made[at:at + IN_ROW]:
                b = out[key] = nk.Button(text, "b", look=lk.LAMP if "checked" in more else lk.ACT)
                if "checked" in more:
                    b.setCheckable(True)
                    b.setChecked(bool(more["checked"]))
                b.setEnabled(more.get("enabled", True))
                b.setToolTip(more.get("tip", ""))
                b.clicked.connect(lambda _=False, f=do: f())
                lay.addWidget(b, 1)
            self.lines.addWidget(w)
        for key, text, do, more in gone:       # package 96: what deletes is red and stands apart, at the right edge of a line of its own
            w = QWidget()
            w.setObjectName("list_inner")
            lay = QHBoxLayout(w)
            lay.setContentsMargins(0, 0, 0, 0)
            b = out[key] = nk.Button(text, "b", cp.DANGER)
            b.setEnabled(more.get("enabled", True))
            b.setToolTip(more.get("tip", ""))
            b.clicked.connect(lambda _=False, f=do: f())
            lay.addStretch(2)
            lay.addWidget(b, 1)
            self.lines.addWidget(w)
        return out

    def row(self, key, name, tail="", text="", buttons=(), depth=0, tip="", side=(), under=None):
        """One row: the name, what matters most at its right edge; unfolded: the text and buttons() of the row. side = widgets that stay at
        the right of the name; under = a thin widget below the name."""
        b = nk.Button(INDENT * depth + name, "b", look=lk.OPEN)
        on = key in self.unfolded
        b.sign, b.tail = lk.DOWN if on else lk.RIGHT, str(tail)
        nk.paint(b, "left", True)
        nk.paint(b, "shown", on or None)
        b.setToolTip(tip or text)
        b.setAccessibleName("%s, %s" % (name, tail) if tail else name)
        for signal in (b.clicked, b.asked):
            signal.connect(lambda *_a: self.turn(key))
        self.lines.addWidget(self.beside(self.above(b, under) if under is not None else b, side) if side or under is not None else b)
        kept = self.kept[key] = {"name": b}
        if on:
            if text:
                kept["text"] = self.note(text, "line")
            made = [(k, t, lambda f=f, x=key: self.on_row(x, f), more) for k, t, f, more in (buttons() if callable(buttons) else buttons)]
            kept.update(self.buttons_line(made))
        return b

    @staticmethod
    def above(first, second):
        w = QWidget()
        w.setObjectName("list_inner")
        lay = QVBoxLayout(w)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(1)
        lay.addWidget(first)
        lay.addWidget(second)
        return w

    @staticmethod
    def beside(first, others):
        """first as wide as there is room, the others at its right."""
        w = QWidget()
        w.setObjectName("list_inner")
        lay = QHBoxLayout(w)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(nk.px(lk.INK["scale"], "between_x"))
        lay.addWidget(first, 1)
        for x in others:
            lay.addWidget(x)
        return w

    def turn(self, key):
        self.picked = key
        self.unfolded ^= {key}
        self._show()

    def on_row(self, key, do):
        self.picked = key
        return do()

    def by_press(self, key, text, **more):
        """A button of the former page as a button of the row."""
        return key, text, lambda: self.press(key), more

    def editor(self, tr, remove=True):
        """Edit and Remove of the editor mode."""
        if not self.session.editor_mode:
            return []
        out = [self.by_press(EDIT, tr("tabs_page." + EDIT))] if EDIT in self.buttons else []
        return out + ([self.by_press(REMOVE, tr("tabs_page." + REMOVE))] if remove and REMOVE in self.buttons else [])
