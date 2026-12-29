"""Blocks of the Classic window shell (package 32, UI_WISHES "Classic screen v2"). A block is a frame with its
translated title; it reads only session.view(...) and changes the character only through the Session. The blocks
themselves live in the modules of TYPES; a panel without one is a placeholder naming the views it will read
(wp/panels registry.reads).

make(pid, item, shell) -> the block of a layout item; block.reads = the views it shows (refresh on their topics);
block.retranslate(tr), block.refresh(session); the sizes: see Block (package 70: the board places the blocks).
"""
import importlib

from PySide6.QtCore import QSize, Qt
from PySide6.QtWidgets import QHBoxLayout, QLabel, QLayout, QScrollArea, QVBoxLayout, QWidget

from wp.panels import registry
from wp.ui.skins.sheet import Sheet


def fresh(widget):
    """Package 67: forget every size measured inside `widget` (a layout keeps the sizes of its inner layouts, so after a
    new text, font or gap the rows were measured with the old ones and cut)."""
    for w in widget.findChildren(QWidget):
        # package 89B: Qt shows a row just made one event later; till then it measures 0 px
        if (w.isHidden() and not w.testAttribute(Qt.WA_WState_ExplicitShowHide) and not w.isWindow()
                and w.parentWidget().layout() is not None):
            w.show()
        w.ensurePolished()
        w.updateGeometry()                 # an inner layout also keeps the sizes of its widgets
    for lay in [widget.layout()] + widget.findChildren(QLayout):
        if lay is not None:
            lay.invalidate()


class Block(Sheet):
    """Package 70 (stage 4): a block has no size of its own; the board (wp/ui/board.py) asks least_width(),
    least_height(width), want_height(width) (nothing inside scrolls) and gives it a rectangle. area / inner = the
    scrolling part, if any: the least height counts area_least px of it."""
    area = inner = None
    area_least, scale = 0, 1.0

    def __init__(self, pid, item, shell):
        super().__init__()
        self.pid, self.item, self.entry = pid, dict(item), registry.get(pid)
        self.reads = registry.reads(pid)
        self.strip = item.get("dock") in shell["strips"]
        self.setObjectName("strip" if self.strip else "block")
        self.saved = QSize(*[int(v) for v in item.get("size") or self.entry["defaults"]["classic"]["size"]])
        self.title = QLabel()
        self.title.setObjectName("block_title")
        self.box = QHBoxLayout(self) if self.strip else QVBoxLayout(self)
        self.box.addWidget(self.title)
        self.refreshed = 0             # how many times the block re-read its views (tests)
        self.win = None
        self.stale = True              # something inside changed: measure it again

    def attach(self, win):
        self.win = win

    def here(self):
        """Is there anything to show? An empty block takes no place (design principle 10)."""
        return True

    def set_fold(self, fold, one_row):
        """A small window (layout_spec.json "squeeze"): which secondary parts fold; the size of a text never changes."""

    def apply_look(self, colors, scale, session):
        """Theme colours and the scale after a settings change (blocks that paint use them)."""

    # ------------------------------------------------------------ the measures (package 70)
    def measure(self):
        if self.stale:
            fresh(self)
            self.stale = False
        return self.layout()

    def fit_content(self):
        """The content, the font or the gaps changed: the board measures the block again."""
        self.stale = True

    def changed(self):
        """Something was shown or hidden without a command: the board measures this block again."""
        self.stale = True
        if self.win is not None:
            self.win.adapt_soon()

    def least_width(self):
        w = self.measure().totalMinimumSize().width()
        if self.area is None:
            return w
        bar = self.area.verticalScrollBar().sizeHint().width()
        return max(w, self.content_width() + bar + self.width() - self.room(self.width()))

    def least_height(self, width):
        lay = self.measure()
        if self.area is not None:
            self.area.setMinimumHeight(max(1, self.least_content(self.room(width))))
        return max(lay.totalMinimumSize().height(),
                   lay.totalMinimumHeightForWidth(width) if lay.hasHeightForWidth() else 0)

    def want_height(self, width):
        least = self.least_height(width)
        if self.area is None or self.area.isHidden():
            return least
        return least + max(0, self.content_height(self.room(width)) - self.area.minimumHeight())

    # the scrolling part: its width, the height of everything in it, the height that is always there
    def room(self, width):
        m, b = self.contentsMargins(), self.box.contentsMargins()
        return max(1, width - m.left() - m.right() - b.left() - b.right())

    def frame_height(self):
        """The border and the margins of the block, above and below together."""
        m, b = self.contentsMargins(), self.box.contentsMargins()
        return m.top() + m.bottom() + b.top() + b.bottom()

    def content_width(self):
        return self.inner.minimumSizeHint().width()

    def content_height(self, room):
        lay = self.inner.layout()
        return max(lay.totalMinimumSize().height(), lay.totalMinimumHeightForWidth(room) if lay.hasHeightForWidth() else 0)

    def least_content(self, room):
        return min(self.content_height(room), int(self.area_least * self.scale))

    def scrolling(self, inner, least):
        """The scrolling part: `least` px of it (at 100 %) are always there, the rest by the room."""
        self.inner, self.area_least = inner, least
        self.area = QScrollArea()
        self.area.setObjectName("list_area")
        self.area.setWidgetResizable(True)
        self.area.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.area.setWidget(inner)
        return self.area

    def set_gap(self, gap):
        self.box.setContentsMargins(gap, gap, gap, gap)
        self.box.setSpacing(gap)
        self.stale = True

    def retranslate(self, tr):
        self.title.setText(tr(self.entry["title"]))
        self.stale = True

    def refresh(self, session):
        self.refreshed += 1
        self.stale = True


class Placeholder(Block):
    def __init__(self, pid, item, shell):
        super().__init__(pid, item, shell)
        self.note = QLabel()
        self.note.setObjectName("muted")
        self.note.setWordWrap(True)
        self.box.addWidget(self.note)
        self.box.addStretch(1)

    def retranslate(self, tr):
        super().retranslate(tr)
        views = ", ".join(self.reads) or "-"
        self.note.setText("%s; %s" % (tr("shell.placeholder"), tr("shell.reads", views=views)))


def make(pid, item, shell, types=None):
    """The block of a layout item; an unknown one (a panel without a window of its own yet) = the placeholder."""
    for known in (types or {}, TYPES):         # package 94: the new screen has blocks of its own for the same panels
        if pid in known:
            module, cls = known[pid]
            return getattr(importlib.import_module(module), cls)(pid, item, shell)
    return Placeholder(pid, item, shell)


TYPES = {"experience_strip": ("wp.ui.header_block", "ExperienceStrip"), "identity": ("wp.ui.header_block", "IdentityBlock"),
         "resources": ("wp.ui.resources_block", "ResourcesBlock"), "statuses": ("wp.ui.status_list", "StatusesBlock"),
         "favorites": ("wp.ui.status_blocks", "FavoritesBlock"), "reminders": ("wp.ui.status_blocks", "RemindersBlock"),
         "tabs": ("wp.ui.work_tabs", "TabsBlock"), "combat": ("wp.ui.combat_tab", "CombatBlock"),
         "quick_access": ("wp.ui.quick_block", "QuickBlock"), "bottom_strip": ("wp.ui.bottom_strip", "BottomStrip"),
         "parameters": ("wp.ui.screen_blocks", "ParametersBlock"), "ac_block": ("wp.ui.screen_blocks", "AcBlock")}
