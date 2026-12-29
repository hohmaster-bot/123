"""The lower part of the left column of the new main screen (package 94B, ux4 V5): the log of the fight (newest first, as many lines
as fit, only in a fight) and "Now possible": up to three buttons at the bottom, the rest behind the last one."""
from PySide6.QtCore import QEvent, QRect, Qt
from PySide6.QtGui import QFontMetrics, QPainter
from PySide6.QtWidgets import QToolTip, QVBoxLayout, QWidget

from wp.app import fight_text
from wp.ui import ns_kit as nk
from wp.ui import ns_look as lk

LEAST_LINES = 3                        # fewer lines than this fit: the column gets the switch "Resources / Log"
MOST_NOW = 3
KEPT = 60                              # lines read from the log: more never fit


class Lines(QWidget):
    """The lines, painted: the number of the round at its first line, the words, their end goes."""

    def __init__(self):
        super().__init__()
        self.rows, self.high = (), 20
        self.setObjectName("list_inner")

    def put(self, rows):
        self.rows = tuple(rows)
        self.setAccessibleName("\n".join(w for _r, w, _off, _whole in self.rows[:MOST_NOW]))
        self.update()

    def shown(self):
        return self.rows[:max(0, self.height() // max(1, self.high))]

    def whole(self, y):
        """The whole line under the mouse."""
        at, rows = int(y) // max(1, self.high), self.shown()
        return rows[at][-1] if 0 <= at < len(rows) else ""

    def event(self, event):
        if event.type() == QEvent.ToolTip:
            QToolTip.showText(event.globalPos(), self.whole(event.pos().y()), self)
            return True
        return super().event(event)

    def paintEvent(self, _event):
        p, m, was = QPainter(self), QFontMetrics(self.font()), None
        x = lk.size(8) + lk.size(8)
        for i, (number, words, off, _whole) in enumerate(self.shown()):
            y = i * self.high
            if number != was:
                p.setPen(lk.ink("muted"))
                p.drawText(QRect(0, y, x, self.high), Qt.AlignLeft | Qt.AlignVCenter, str(number))
                was = number
            p.setPen(lk.ink("disabled_text" if off else "text"))
            p.drawText(QRect(x, y, self.width() - x, self.high), Qt.AlignLeft | Qt.AlignVCenter | Qt.TextSingleLine,
                       m.elidedText(words, Qt.ElideRight, self.width() - x))
        p.end()


class FightLog(QWidget):
    """The title "Log of the fight >" (the window of the log) and the lines."""

    def __init__(self, on_open):
        super().__init__()
        self.setObjectName("list_inner")
        self.lay = QVBoxLayout(self)
        self.lay.setContentsMargins(0, 0, 0, 0)
        self.head = nk.Button("", "plain", look=lk.OPEN)
        self.head.sign = lk.RIGHT
        nk.paint(self.head, "left", True)
        self.head.clicked.connect(lambda _=False: on_open())
        self.lines = Lines()
        self.lay.addWidget(self.head)
        self.lay.addWidget(self.lines, 1)

    def set_scale(self, scale):
        self.lay.setSpacing(max(1, round(3 * scale)))
        self.lines.high = nk.px(scale, "log_row")

    def head_height(self):
        return self.head.sizeHint().height() + self.lay.spacing()

    def show_data(self, tr, session):
        lang = session.setting("language")
        self.head.setText(tr("ns.fight_log"))
        self.head.setToolTip(tr("fight.button_tip"))
        rows = []
        for line in reversed(session.fight_lines()[-KEPT:]):
            rows.append((line.round, fight_text.brief(tr, line, lang, session.character), line.cancelled, fight_text.title(tr, line, lang, session.character)))
        self.lines.put(rows)


class NowPossible(QWidget):
    """"Now possible" with its buttons; more than three: the third one opens the whole list."""

    def __init__(self):
        super().__init__()
        self.setObjectName("list_inner")
        self.lay = QVBoxLayout(self)
        self.lay.setContentsMargins(0, 0, 0, 0)
        self.rule, self.title = nk.line(), nk.label("", "title")
        self.lay.addWidget(self.rule)
        self.lay.addWidget(self.title)
        self.buttons, self.scaled = [], 1.0

    def set_scale(self, scale):
        self.scaled = scale
        self.lay.setSpacing(max(1, round(4 * scale)))

    def fill(self, tr, entries, open_list, words=None):
        """entries = ((name, hover, do or None), ...); do None = only words: the press opens the list."""
        from wp.ui import components as cp
        cp.drop_focus(self)
        for b in self.buttons:
            self.lay.removeWidget(b)
            b.hide()
            b.setParent(None)
            b.deleteLater()
        self.buttons = []
        self.title.setText(tr("ns.now_title"))
        shown = entries if len(entries) <= MOST_NOW else entries[:MOST_NOW - 1]
        for name, hover, do in shown:
            b = nk.Button(name, "b", look=lk.ACT if do else lk.OPEN)
            nk.paint(b, "left", True)
            b.setToolTip(hover)
            b.clicked.connect(lambda _=False, d=do or open_list: d())
            b.asked.connect(open_list)
            self._add(b)
        if len(shown) < len(entries):
            more = nk.Button(tr("ns.more_n", n=len(entries) - len(shown)), "b", look=lk.OPEN)
            more.sign = lk.RIGHT
            more.setToolTip("\n".join(e[0] for e in entries[len(shown):]))
            more.clicked.connect(lambda _=False: open_list())
            self._add(more)
        self.setVisible(bool(entries))

    def _add(self, b):
        self.buttons.append(b)
        self.lay.addWidget(b)
        b.show()
