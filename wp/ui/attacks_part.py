"""Package 80 (owner's architect, 0.5): below 1920 px the list of attacks stands in the middle column under the statuses;
the panel of actions stays where it was. It is the same widget (the title, the scrolling list, the four buttons of the
series) moved out of the combat block into a part of the board; no panel of the layout profile is new. From 1920 px it
stays in the combat block while there is room for five attacks. A player who moved blocks by hand keeps his screen."""
from PySide6.QtWidgets import QFrame, QVBoxLayout

from wp.ui.blocks import Block

PART = "attacks"                       # its id in the plan; the same word folds it in a small window


class AttacksPart(Block):
    def __init__(self, combat, spec):
        QFrame.__init__(self, combat.parentWidget())
        self.pid, self.combat, self.strip, self.win = PART, combat, False, combat.win
        self.area_least = spec["least"]
        self.setObjectName("block")
        self.box = QVBoxLayout(self)
        self.refreshed, self.stale = 0, True
        self.hide()

    def taken(self):
        return self.area is not None

    def take(self):
        """The list leaves the combat block."""
        if not self.taken():
            c = self.combat
            self.area, self.inner, c.area = c.scroll_area, c.inner, None
            c.box.removeWidget(c.holder)
            self.box.addWidget(c.holder, 1)
            c.holder.show()
            c.stale = self.stale = True

    def give_back(self):
        if self.taken():
            c = self.combat
            self.box.removeWidget(c.holder)
            c.box.insertWidget(c.box.indexOf(c.message), c.holder, 1)
            c.holder.show()
            c.area, self.area, self.inner = c.scroll_area, None, None
            c.stale = self.stale = True

    def here(self):
        return bool(self.combat.attack_list.rows) and not self.combat.folded

    def measure(self):
        if self.combat.stale or self.stale:
            self.stale = True
        return super().measure()

    def room(self, width):
        side = self.combat.side_width()
        return max(1, super().room(width) - (side + max(0, self.box.spacing()) if side else 0))

    def want_height(self, width):
        least = self.least_height(width)
        if self.area is None:
            return least
        shown = max(self.area.minimumHeight(), self.combat.side_height())
        return least + max(0, self.content_height(self.room(width)) - shown)

    def fits(self, width, height, rows):
        """Is there room for so many attacks in the combat block of this size (they are in it then)?"""
        c = self.combat
        if not c.attack_list.rows or c.folded:
            return True
        least = c.least_height(width)
        room = height - least + c.area.minimumHeight()
        return room >= c.attack_list.height_of(rows, c.room(width))
