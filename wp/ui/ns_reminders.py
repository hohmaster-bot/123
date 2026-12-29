"""The reminders of the new main screen (package 94 B.9): one line at the bottom, "Now possible: Impulse"; several = arrows with
"1 / 3"; what can be done from the reminder has its button in the line; a press on the words opens the list (the former block) as a
panel over the line, with the strip of the start of a combat. It never opens by itself: it would cover the tabs (package 94)."""
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QHBoxLayout, QVBoxLayout, QWidget

from wp.app import main_rows as mr
from wp.app import miss_chance as mc
from wp.app import spell_data as sd
from wp.ui.skins.sheet import Sheet
from wp.ui import components as cp
from wp.ui import miss_throw
from wp.ui import ns_kit as nk
from wp.ui.status_blocks import RemindersBlock

LIST_SHARE = 0.5                       # at most this part of the board is the height of the open list


class Words(nk.Elided):
    """The words of the line: a press opens the list."""
    press = None

    def mouseReleaseEvent(self, event):
        super().mouseReleaseEvent(event)
        if self.press is not None and self.rect().contains(event.position().toPoint()):
            self.press()


class NewReminders(RemindersBlock):
    def __init__(self, pid, item, shell):
        super().__init__(pid, item, shell)
        self.high = "foot"
        self.message.setParent(None)
        self.box.removeWidget(self.area)
        self.old = nk.store(self)
        self.over = Sheet()
        self.over.setObjectName("block")
        self.over_lay = QVBoxLayout(self.over)
        self.over_lay.addWidget(self.message)
        self.over_lay.addWidget(self.area, 1)
        self.over.hide()
        self.line = QHBoxLayout()
        self.line.setContentsMargins(0, 0, 0, 0)
        self.words = Words("", "line")
        self.words.setCursor(Qt.PointingHandCursor)
        self.words.press = self.toggle
        self.back, self.count_label, self.on = nk.arrow(nk.LEFT, lambda: self.turn(-1)), nk.label("", "word", Qt.AlignHCenter), nk.arrow(nk.RIGHT, lambda: self.turn(1))
        self.do = nk.Button("", "b", "primary")
        self.do.clicked.connect(lambda _=False: self.press_line())
        self.line.addWidget(self.words, 1)
        for w in (self.do, self.back, self.count_label, self.on):
            self.line.addWidget(w)
        holder = QWidget()
        holder.setObjectName("list_inner")
        holder.setLayout(self.line)
        self.box.addWidget(holder)
        self.at, self.scaled, self.shown_strip = 0, 1.0, False
        self.home = None                       # package 94B: the left column that shows "Now possible" (ns_resources.py)

    # ------------------------------------------------------------ the sizes
    def set_scale(self, scale, tight=False):
        self.scaled = self.scale = scale
        self.high = "foot_tight" if tight else "foot"
        for lay in (self.box, self.over_lay):
            nk.margins(lay, scale)
        self.line.setSpacing(nk.px(scale, "between_x"))
        for b in (self.back, self.on):
            b.setFixedWidth(nk.px(scale, "arrow_w"))
        self.stale = True

    def set_gap(self, _gap):
        self.set_scale(self.scaled)

    def set_fold(self, fold, one_row):
        pass

    def here(self):
        return True                            # the place at the bottom stays: nothing moves

    def least_width(self):
        return round(160 * self.scaled)

    def least_height(self, width):
        self.measure()
        return nk.px(self.scaled, self.high)

    def want_height(self, width):
        return self.least_height(width)

    def _fold(self):
        pass

    def _head_height(self, width):
        return nk.px(self.scaled, self.high)

    def _read(self):
        """The main mechanics stand in the attacks and in the actions: not once more here."""
        super()._read()
        marked = mr.marked(self.session)
        self.data = dict(self.data, actives=tuple(a for a in self.data.get("actives") or () if (a[0], a[1]) not in marked))

    # ------------------------------------------------------------ the line
    def entries(self):
        """((words, name of the button or "", do), ...): what can be pressed first; the main mechanics have their own place."""
        tr, out = self._tr, []
        for fid, aid, name, _text, hover in self.data.get("actives", ()):
            if not hover.get("refused"):
                out.append((tr("ns.now", what="").strip(), name, lambda f=fid, a=aid, h=hover, n=name: self.press_active(f, a, h, n)))
        out = self._casting() + self._miss_chance() + out
        for nid, row in self.trigger_rows.items():
            b = row.get("action")
            out.append((row["text"].text(), b.text() if b is not None else "", b.click if b is not None else None))
        return out + [(t, "", None) for t in self.texts()]

    def _casting(self):
        """A cast that goes on into the next round: its line, and the button that breaks it off (package 99)."""
        words = self.casting()
        return [(words, "", None), (words, self._tr("casting.stop", name=sd.casting(self.session)[0]), self.stop_cast)] if words else []

    def _miss_chance(self):
        """An enemy has hit the hero and a miss chance is on him: the button that throws it (package 95R C4)."""
        tr, found = self._tr, mc.best(self.session)
        if found is None:
            return []
        name = tr("miss_chance.button", n=found[0])
        return [(tr("miss_chance.tip", n=found[0], name=found[1]), name, lambda: miss_throw.throw(self.win))]

    def turn(self, by):
        self.at += by
        self._line()

    def press_line(self):
        found = self.entries()[1 if self.casting() else 0:]
        if found and found[self.at][2] is not None:
            found[self.at][2]()

    def _line(self):
        tr, found = self._tr, self.entries()
        if self.home is not None:
            rows = [(tr("start_strip.short"), tr("start_strip.title"), None)] if self.striking() else []
            rows += [((name or words) if do else words, words if do else "", do) for words, name, do in found]
            self.home.show_now(rows, self.toggle)
            return
        found = found[1:] if self.casting() else found         # one line holds the words and the button at once
        n = len(found)
        self.at = self.at % n if n else 0
        words, name, do = found[self.at] if n else (tr("start_strip.title") if self.striking() else "", "", None)
        self.words.put(" ".join(words.split()))
        self.do.setText(name)
        self.do.setVisible(do is not None)
        for w in (self.back, self.count_label, self.on):
            w.setVisible(n > 1)
        self.count_label.setText("%d / %d" % (self.at + 1, n))

    def _show(self):
        super()._show()
        if self._tr is None or self.session is None:
            return
        strip = bool(self.striking())
        if self.shown_strip and not strip:     # the choices of the start are over: the list goes with them
            self.opened = False
        self.shown_strip = strip
        if self.message.text():
            self.opened = True
        self._line()
        self.place()

    # ------------------------------------------------------------ the list over the line
    def toggle(self):
        self.opened = not self.opened
        self.place()

    def _beside(self, board):
        """The list of the left column opens beside it, its lower edge at the lower edge of the column."""
        r = self.home.geometry()
        gap = nk.px(self.scaled, "col_gap")
        return r.right() + 1 + gap, min(nk.px(self.scaled, "techniques"), board.width() - r.right() - 2 * gap), r.bottom() + 1

    def _span(self, board):
        """Over the tabs, never over the actions; a narrow window has no wide column there."""
        tabs = (board.done or {"rects": {}})["rects"].get("tabs")
        least = nk.px(self.scaled, "techniques")
        if tabs is not None and tabs[2] >= least * 3 // 4:
            return tabs[0], tabs[2]
        return self.x() + self.width() - min(least, self.width()), min(least, self.width())

    def arranged(self):
        one = nk.px(self.scaled, "technique_button")
        two = 2 * one + nk.px(self.scaled, "between_x")          # two columns where the block is wide
        self.do.setFixedWidth(two if self.width() > 2 * two else one)
        self.place()

    def place(self):
        board = self.parentWidget()
        on = bool(self.opened) and board is not None and not (self.home or self).isHidden() and bool(self.count() or self.striking() or self.message.text())
        if not on:
            self.over.hide()
            return
        if self.over.parentWidget() is not board:
            self.over.setParent(board)
        self.over.ensurePolished()
        cp.drop_focus(self.over) if self.over.isHidden() else None
        x, wide, low = self._beside(board) if self.home is not None else self._span(board) + (self.y(),)
        room = wide - 2 * nk.px(self.scaled, "pad_x") - self.area.verticalScrollBar().sizeHint().width()
        need = self.content_height(max(1, room)) + 2 * nk.px(self.scaled, "pad_y") + 2
        if self.message.text():
            need += self.message.heightForWidth(room) + self.over_lay.spacing()
        self.area.setMinimumHeight(1)
        self.area.show()
        h = min(int(board.height() * LIST_SHARE), need)
        self.over.setGeometry(x, max(0, low - h), wide, h)
        self.over.show()
        self.over.raise_()

    def hideEvent(self, event):
        super().hideEvent(event)
        if nk.alive(self.over):
            self.over.hide()
