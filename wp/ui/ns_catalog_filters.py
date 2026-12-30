"""Parts of the filters of the catalog (ns_catalog.py): one of several under one another; whose spells, the circle, the school."""
from PySide6.QtWidgets import QFrame, QHBoxLayout, QVBoxLayout, QWidget

from wp.app import catalog_spells as cs
from wp.ui import ns_kit as nk
from wp.ui import ns_look as lk
from wp.ui import ns_parts as np

GRID3, NINE = 3, 9


class Choice(QWidget):
    """One of several under one another (look "pick"); more than twelve = a button with a list."""

    def __init__(self, on_pick):
        super().__init__()
        self.setObjectName("list_inner")
        self.on_pick, self.parts, self.now = on_pick, {}, None
        self.lay = QVBoxLayout(self)
        self.lay.setContentsMargins(0, 0, 0, 0)
        self.lay.setSpacing(0)

    def put(self, parts, now):
        if tuple(k for k, _t in parts) != tuple(self.parts):
            nk.clear(self.lay)
            self.parts = {}
            for key, _text in parts:
                b = self.parts[key] = nk.Button("", "b", look=lk.PICK)
                b.setCheckable(True)
                nk.paint(b, "left", True)
                b.clicked.connect(lambda _=False, k=key: self.press(k))
                self.lay.addWidget(b)
        for key, text in parts:
            self.parts[key].setText(text)
            self.parts[key].setChecked(key == now)
        self.now = now

    def press(self, key):
        same, self.now = key == self.now, key
        for k, b in self.parts.items():
            b.setChecked(k == key)
        if not same:
            self.on_pick(key)


class SpellFilters:
    """A mixin of the catalog: the filters of the spells."""

    def _spell_filters(self, tr, s, rows):
        """Whose spells, the circle as a square of three by three with "0" and "all" beside the word, the schools."""
        own = cs.own_class(s)
        if not self.class_set:
            self.cls, self.class_set = own if cs.starts_with_own(s) else "", True
        self._title(tr("ns.cat.whose"))
        strip = self.parts["whose"] = np.Strip(self.choose_class)
        parts = ([(own, cs.class_word(tr, own).capitalize())] if own else []) + ([(self.cls, cs.class_word(tr, self.cls).capitalize())] if self.cls and self.cls != own else [])
        strip.put(parts + [("", tr("ns.cat.all"))], self.cls)
        strip.set_scale(lk.INK["scale"])
        self.filter_lay.addWidget(strip)
        there = {c for r in rows for c in cs.levels(r.entry)}
        self._open("class", tr("ns.cat.other_class"), [(c, cs.class_word(tr, c).capitalize()) for c in sorted(there, key=lambda c: cs.class_word(tr, c))], "", self.choose_class)
        head = QHBoxLayout()
        head.addWidget(nk.label(tr("ns.cat.circle"), "word"), 1)
        few = self.parts["circle_few"] = np.Strip(self.choose_circle, "small")
        few.put([(0, "0"), (None, tr("ns.cat.all"))], self.circle_now if self.circle_now in (0, None) else "-")
        few.set_scale(lk.INK["scale"])
        head.addWidget(few, 1)
        self.filter_lay.addLayout(head)
        grid = self.parts["circle"] = nk.Grid(GRID3)
        grid.lay.setSpacing(0)
        self.circle_buttons = {}
        for n in range(1, NINE + 1):
            b = self.circle_buttons[n] = nk.Button(str(n), "b", look=lk.PICK)
            b.setCheckable(True)
            b.setChecked(n == self.circle_now)
            b.clicked.connect(lambda _=False, c=n: self.choose_circle(c))
            grid.put(b)
        frame = QFrame()
        frame.setProperty("look", lk.PICK)
        lay = QVBoxLayout(frame)
        lay.setContentsMargins(2, 2, 2, 2)
        lay.addWidget(grid)
        self.filter_lay.addWidget(frame)
        self._title(tr("ns.cat.school"))
        schools = {cs.school(r.entry) for r in rows}
        self._choice("school", [("", tr("ns.cat.all"))] + [(x, tr("spell_school." + x)) for x in cs.SCHOOLS if x in schools], self.school_now, self.choose_school)

    def choose_class(self, cls):
        self.cls = cls
        self.again()

    def choose_circle(self, n):
        self.circle_now = n
        self.again()

    def choose_school(self, school):
        self.school_now = school
        self.again()
