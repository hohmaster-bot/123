"""The header of the main window (package 70, stage 4: UI/DESIGN_SYSTEM.md 6.1, 10.7 with the owner's changes of
UI/DESIGN_DECISIONS_2026-12-15.md): the portrait, the name with the class / level / race, under it the state line (OT,
pain, morale, weight: wp/ui/state_line.py), the six abilities right beside the name, the experience and the button of the
character sheet.

Header = the frame; its two blocks of the layout profile are IdentityBlock (name, state, abilities) and ExperienceStrip.
Header.plan(width, modes) picks the form of the abilities (six in a row -> 3 + 3 -> plain numbers, never 5 + 1) and the
place of the state line: under the name, or the bottom strip when there is no room for it (never both). The name wraps,
it is never cut. Package 91: a window too narrow for one row gets two (the experience with its buttons under the name). Reads only views; changes the character only through the Session (D25)."""
from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import QBoxLayout, QFrame, QGridLayout, QHBoxLayout, QLabel, QProgressBar, QPushButton, QVBoxLayout, QWidget

from wp.i18n import numbers as num
from wp.ui import components as cp
from wp.ui import xp_window
from wp.ui.blocks import Block, fresh
from wp.ui.flow_layout import FlowLayout
from wp.ui.state_line import StateLine

PCT_MAX = 100                          # the progress bar runs 0..100 (progress_pct of the experience view)
NEWLINE = chr(10)                      # one reminder per line in the message box
SHELL_ROLL_MAX = 1000                  # the roll spin box upper end (the core refuses a roll above the die)
SIX, THREE, NUMBERS = "six", "three", "numbers"
HALF = 3                               # 3 + 3 abilities
NAME_MIN = 200                         # px at 100 %: the name block is not narrower (layout_spec.json name_min)
XP_MIN = 180                           # px at 100 %: the experience (layout_spec.json xp_w)
BAR = 10                               # px, the experience bar (the number stands above it, never on it)
WORDS = 8                              # px between the class, the level and the race
BOX = 6                                # px inside the small box of a number
HEADER, STRIP = "header", "strip"      # where the state line stands


class StatCell(QFrame):
    """One ability: "Sil" over "11 (+0)", beside it, or only "11"; the hover and the click = its sources."""
    clicked = Signal()

    def __init__(self):
        super().__init__()
        self.setObjectName("stat")
        self.setCursor(Qt.PointingHandCursor)
        self.grid = QGridLayout(self)
        self.grid.setContentsMargins(0, 0, 0, 0)
        self.grid.setSpacing(0)
        self.caption, self.value, self.score, self.mod, self.mode = QLabel(), QLabel(), "", "", ""
        self.boxed = False
        self.caption.setObjectName("muted")
        self.value.setObjectName("value")

    def box(self):
        """Package 86 L1: its own small box, as the cells of the armour class (the header only)."""
        self.grid.setContentsMargins(BOX, 0, BOX, 0)
        self.boxed = True

    def show_mode(self, mode):
        if mode == self.mode:
            return
        self.mode = mode
        for w in (self.caption, self.value):
            self.grid.removeWidget(w)
        over = mode == SIX or self.boxed and mode == NUMBERS      # in a box the word stays above the number
        self.caption.setAlignment(Qt.AlignCenter if over else Qt.AlignLeft | Qt.AlignVCenter)
        self.value.setAlignment(Qt.AlignCenter if over else Qt.AlignLeft | Qt.AlignVCenter)
        self.grid.addWidget(self.caption, 0, 0)
        self.grid.addWidget(self.value, 1 if over else 0, 0 if over else 1)
        self.grid.setHorizontalSpacing(0 if over else WORDS // 2)
        self.caption.setVisible(self.boxed or mode != NUMBERS)
        self._text()

    def set_texts(self, caption, score, mod, mark):
        self.caption.setText(caption)
        self.score, self.mod = score, mod
        if self.value.objectName() != (mark or "value"):
            self.value.setObjectName(mark or "value")
            cp.repolish(self.value)
        self._text()

    def _text(self):
        self.value.setText(self.score if self.mode == NUMBERS else "%s (%s)" % (self.score, self.mod))

    def text(self):
        return "%s %s" % (self.caption.text(), self.score)

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.clicked.emit()
        super().mouseReleaseEvent(event)


class Stats(QWidget):
    """The six cells in one of the three forms."""

    def __init__(self, on_click):
        super().__init__()
        self.cells, self.on_click, self.mode, self.gap = {}, on_click, "", WORDS
        self.boxed = False
        self.grid = QGridLayout(self)
        self.grid.setContentsMargins(0, 0, 0, 0)
        self.grid.setVerticalSpacing(0)

    def cell(self, a):
        if a not in self.cells:
            self.cells[a] = StatCell()
            if self.boxed:
                self.cells[a].box()
            self.cells[a].clicked.connect(lambda ab=a: self.on_click(ab))
            self.mode, mode = "", self.mode or SIX
            self.show_mode(mode)
        return self.cells[a]

    def show_mode(self, mode):
        if mode != self.mode:
            self.mode = mode
            for i, c in enumerate(self.cells.values()):
                self.grid.removeWidget(c)
                c.show_mode(mode)
                self.grid.addWidget(c, i // HALF if mode == THREE else 0, i % HALF if mode == THREE else i)
            fresh(self)
        self.grid.setHorizontalSpacing(self.gap)

    def width_of(self, mode):
        now = self.mode
        self.show_mode(mode)
        fresh(self)
        w = self.grid.minimumSize().width()
        self.show_mode(now or mode)
        return w


def fill_stats(stats, tr, session, table):
    """The six CURRENT scores coloured by their mark (stat_good / stat_bad); the hover = the breakdown."""
    from wp.app import ability_hits as ah
    from wp.ui import tab_abilities as tab
    for a, text, mark in ah.stats_line(tr, table):
        c = stats.cell(a)
        c.set_texts(text.rsplit(" ", 1)[0], str(int(table[a]["current"])), num.signed(int(table[a]["mod"])), tab.mark_name(mark))
        c.setToolTip(tab.tip(tr, session, a, table[a]))


class ExperienceStrip(Block):
    """The experience: the numbers over the glass bar (progress_pct), "Level up" while the level can be taken (asks, then
    the hit-die roll, runs level_up and shows the reminders), the button of the character sheet (F2). The HP of the
    levels: the menu Character."""

    def __init__(self, pid, item, shell):
        super().__init__(pid, item, shell)
        self.setObjectName("")
        self.title.hide()
        self.bar = QProgressBar()
        self.bar.setObjectName("xp")
        self.bar.setRange(0, PCT_MAX)
        self.bar.setTextVisible(False)         # package 67: a number is never drawn over a fill
        self.bar.setFixedHeight(BAR)
        self.percent, self.total, self.goal = QLabel(), QLabel(), QLabel()
        self.total.setObjectName("value")
        self.percent.setObjectName("muted")
        self.goal.setObjectName("muted")
        self.level_button = cp.by_key(QPushButton(), "level_up", small=False)
        self.level_button.clicked.connect(self.level_up)
        self.level_button.hide()
        self.add_button = cp.by_key(QPushButton(), "xp_add")          # package 87B B-1.3
        self.add_button.clicked.connect(lambda _=False: xp_window.open_window(self.win))
        self.sheet_button = QPushButton()
        self.sheet_button.clicked.connect(self.open_sheet)
        col, line = QVBoxLayout(), FlowLayout(spacing=WORDS)
        for w in (self.total, self.goal, self.percent):
            line.addWidget(w)
        col.addStretch(1)
        col.addLayout(line)
        col.addWidget(self.bar)
        col.addStretch(1)
        self.tile = QFrame()                   # package 86 L1: the experience in its own box
        self.tile.setObjectName("stat")
        col.setContentsMargins(BOX, 0, BOX, BOX // 2)
        self.tile.setLayout(col)
        self.box.addWidget(self.tile, 1)
        self.box.addWidget(self.add_button)
        self.box.addWidget(self.level_button)
        self.box.addWidget(self.sheet_button)
        self.dialog = self.session = self._tr = self._xp = None

    def retranslate(self, tr):
        super().retranslate(tr)
        self._tr = tr
        self.level_button.setText(tr("levelup.button"))
        self.add_button.setText(tr("xp.add"))
        self.sheet_button.setText(tr("layout.sheet_button"))
        self.sheet_button.setToolTip(tr("header.sheet_hint"))
        self._show()

    def refresh(self, session):
        super().refresh(session)
        self.session = session
        self._xp = dict(session.view("training")["experience"]) if session.character is not None else None
        self._show()

    def _show(self):
        if self._tr is None or self._xp is None:
            return
        xp, tr = self._xp, self._tr
        pct = xp.get("progress_pct")
        self.bar.setValue(int(pct) if pct is not None else 0)
        self.percent.setText("%d%%" % int(pct) if pct is not None else "")
        self.total.setText(tr("xp.total", total=xp["total"]))
        self.add_button.setToolTip(tr("xp.add_tip", total=xp["total"], goal=xp.get("next_level_at")))
        goal = xp.get("next_level_at")
        self.goal.setText(tr("xp.goal", goal=goal) if goal else tr("xp.no_goal"))
        self.level_button.setEnabled(bool(xp.get("can_level_up")))
        self.level_button.setVisible(bool(xp.get("can_level_up")))
        self.stale = True

    def open_sheet(self):
        from wp.ui.sheet_window import open_sheet
        return None if self.win is None or self.session is None or self.session.character is None else open_sheet(self.win)

    def level_up(self):
        """Ask, then the roll dialog; the command runs on OK (window.ask / window.info; tests answer for the user)."""
        from wp.ui import dialogs
        win, tr = self.win, self._tr
        if win is None or self.session is None or not win.ask(tr("levelup.ask")):
            return None
        xp = self.session.view("training")["experience"]
        dlg = dialogs.RollDialog(win, tr, min(SHELL_ROLL_MAX, xp["hit_die"] or SHELL_ROLL_MAX), xp["next_level_training"], lambda d: self.throw_hp(d, xp["hit_die"]))
        dlg.accepted.connect(lambda: self.apply_level_up(dlg.value(), dlg.train.isChecked()))
        self.dialog = dlg
        if not win.quiet:
            dlg.open()
        return dlg

    def throw_hp(self, dlg, die):
        """Package 101, A7: the die of the HP goes the way of every other throw; reading on = its result writes itself."""
        from wp.app import roll_read as rr
        from wp.app import roll_text as rt
        from wp.ui import roll_copy as rc
        win, tr = self.win, self._tr
        word = tr("levelup.roll")
        win.roll_waits = {rr.HP_DIE: dlg.came}
        rc.put(win, rt.die_roll(die, tr("levelup.title"), word, rc.fmt(self.session)), word, rr.Press(key=rr.HP_DIE, name=word))

    def apply_level_up(self, roll, training=True):
        win, tr = self.win, self._tr
        r = self.session.dispatch("level_up", hp_roll=int(roll), training=bool(training))
        if not r.ok:
            win.refusal(r)
            return r
        lines = [tr(k, values=tuple(v)) for k, v in dict(r.info).get("reminders", ())]
        from wp.app import ui_data             # package 58: tuple warnings (the class view) by names
        lines += ui_data.warning_texts(self.session, tr, dict(r.info).get("warnings", ()))
        win.info(tr("levelup.done", level=dict(r.info).get("level")), NEWLINE.join(lines))
        return r


class IdentityBlock(Block):
    """The portrait (a placeholder frame for now), the name, the class / level / race, the state line and the abilities."""

    def __init__(self, pid, item, shell):
        super().__init__(pid, item, shell)
        self.setObjectName("")
        self.title.hide()
        self.portrait = QLabel()
        self.portrait.setObjectName("portrait")
        self.portrait.setAlignment(Qt.AlignCenter)
        self.portrait.setFixedSize(*shell["portrait"])
        self.who = QWidget()
        col = QVBoxLayout(self.who)
        col.setContentsMargins(0, 0, 0, 0)
        col.setSpacing(0)
        self.name = QLabel()
        self.name.setObjectName("row_label")
        self.name.setWordWrap(True)            # package 67: a long name is never cut and never widens the window
        self.klass, self.level, self.race = QLabel(), QLabel(), QLabel()
        line = FlowLayout(spacing=WORDS)
        for w in (self.klass, self.level, self.race):
            w.setObjectName("muted")
            line.addWidget(w)
        self.state = StateLine(self)
        col.addStretch(1)
        col.addWidget(self.name)
        col.addLayout(line)
        col.addWidget(self.state)
        col.addStretch(1)
        self.ability = Stats(self.open_ability)
        self.ability.boxed = True              # package 86 L1
        self.state.box_cells()
        self.box.addWidget(self.portrait)
        self.box.addWidget(self.who)
        self.box.addWidget(self.ability)
        self.reads = tuple(self.reads) + self.state.reads
        self._tr = self._sheet = self.session = None

    @property
    def stats(self):
        return self.ability.cells

    def open_ability(self, a):
        from wp.ui import tab_abilities as tab
        return tab.open_sources(self.win, a)

    def retranslate(self, tr):
        super().retranslate(tr)
        self._tr = tr
        self.portrait.setToolTip(tr("identity.portrait"))
        self._show()

    def refresh(self, session):
        super().refresh(session)
        self.session = session
        self._sheet = session.view("sheet") if session.character is not None else None
        self._show()

    def apply_look(self, colors, scale, session):
        self.session = session
        self._show()

    def _show(self):
        if self._tr is None or self._sheet is None or self.session is None or self.session.character is None:
            return                         # package 80: the open character is being deleted: no sheet for a moment
        sh, tr = self._sheet, self._tr
        self.name.setText(sh.get("name", ""))
        info = sh.get("class")
        self.klass.setText(getattr(info, "name", "") or sh.get("class_id") or tr("identity.no_class"))
        self.level.setText(tr("identity.level", level=sh["level"]))
        self.race.setText(self.session.character.race_name)
        self.race.setVisible(bool(self.race.text()))
        fill_stats(self.ability, tr, self.session, sh.get("ability_table") or {})
        self.state.show_data(tr, self.session)
        self.stale = True

    def stats_text(self):
        """The abilities as the player reads them (tests)."""
        return ", ".join(c.text() for c in self.ability.cells.values())

    # ------------------------------------------------------------ the widths
    def name_least(self, state, scale):
        fresh(self.state)                      # package 91: the numbers of a combat are larger than the ones measured before
        line = self.state.sizeHint().width() if state == HEADER else 0
        return max(int(NAME_MIN * scale), line)

    def name_wants(self):
        fresh(self.who)
        words = [w for w in (self.klass, self.level, self.race) if not w.isHidden()]
        text = self.name.fontMetrics().horizontalAdvance(self.name.text()) + WORDS // 2
        return max(text, sum(w.sizeHint().width() for w in words) + WORDS * (len(words) - 1))


class Header(QFrame):
    def __init__(self):
        super().__init__()
        self.setObjectName("strip")
        self.row = QHBoxLayout(self)
        self.identity = self.xp = None
        self.state, self.mode, self.scale, self.stacked = HEADER, SIX, 1.0, False

    def add(self, block):
        if isinstance(block, IdentityBlock):
            self.identity = block
            self.row.insertWidget(0, block)
        else:
            self.xp = block
            self.row.addWidget(block, 1)

    def set_gap(self, gap):
        self.row.setContentsMargins(gap, gap // 2, gap, gap // 2)
        self.row.setSpacing(gap)
        for b in (self.identity, self.xp):
            if b is not None:
                b.box.setContentsMargins(0, 0, 0, 0)
                b.box.setSpacing(gap)
        if self.identity is not None:
            self.identity.ability.gap = gap

    def _margins(self):
        m = self.row.contentsMargins()
        return m.left() + m.right()

    def _xp(self):
        """The experience and its buttons at their least."""
        if self.xp is None:
            return 0
        fresh(self.xp)
        shown = [b for b in (self.xp.add_button, self.xp.level_button, self.xp.sheet_button) if not b.isHidden()]
        return int(XP_MIN * self.scale) + sum(b.sizeHint().width() + self.row.spacing() for b in shown)

    def _fixed(self, stacked=False):
        """Everything but the name block and the abilities: margins, gaps, the portrait, the experience (not in the
        same row when stacked)."""
        gap = self.row.spacing()
        out = self._margins() + (gap + self._xp() if self.xp is not None and not stacked else 0)
        return out + (self.identity.portrait.width() + 2 * gap if self.identity is not None else 0)

    def _row_least(self, stacked):
        return self._fixed(stacked) + self.identity.name_least(STRIP, self.scale) + self.identity.ability.width_of(NUMBERS)

    def least_width(self):
        """Package 91: the least of the two rows, the name with the abilities and the experience with its buttons."""
        if self.identity is None:
            return self._fixed()
        return max(self._row_least(True), self._margins() + self._xp()) if self.xp is not None else self._row_least(False)

    def stack(self, on):
        self.stacked = on
        way = QBoxLayout.TopToBottom if on else QBoxLayout.LeftToRight
        if self.row.direction() != way:
            self.row.setDirection(way)

    def plan(self, width, modes):
        """Pick the form for this width; the height of the header."""
        if self.identity is None:
            self.state = STRIP
            return self._height(width)
        who = self.identity
        self.stack(self.xp is not None and self._row_least(False) > width)     # package 91: a small screen, a large scale
        fixed = self._fixed(self.stacked)
        modes = tuple(modes) + ((NUMBERS,) if NUMBERS not in modes else ())
        wide = {m: who.ability.width_of(m) for m in modes}
        state, mode = next(((s, m) for s in (HEADER, STRIP) for m in modes
                            if fixed + who.name_least(s, self.scale) + wide[m] <= width), (STRIP, NUMBERS))
        self.state, self.mode = state, mode
        who.ability.show_mode(mode)
        who.ability.setFixedWidth(wide[mode])  # the row keeps the hint of the form measured before
        who.state.setVisible(state == HEADER)
        least = who.name_least(state, self.scale)
        who.who.setFixedWidth(max(least, min(who.name_wants(), width - fixed - wide[mode])))
        return self._height(width)

    def _height(self, width):
        fresh(self)
        lay = self.layout()
        return max(lay.totalMinimumSize().height(), lay.totalMinimumHeightForWidth(width) if lay.hasHeightForWidth() else 0)
