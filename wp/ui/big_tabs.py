"""Package 79 part 0b (owner): the tabs used between sessions take the whole window by themselves in a small window.

One mechanism: window.expand_block (never saved, D31); this module adds the automatic part. A tab of the list
(shell.json "big_tabs"), chosen in a window narrower than the limit (in units of the interface scale) and not in combat,
expands the block of the tabs; choosing another tab, Esc, "Fold", the start of a combat or a window made wider goes back to
the layout of before. "Fold" (and Esc) on a tab is remembered for that tab until the program is closed. What the player
expanded by hand stays as before. The setting big_tabs: "small" (default) / "always" / "never".
Also: where the own window "Catalog" opens when the main window is small.
"""
from wp.ui import auto_scale as asc
from wp.ui.shell_data import SHELL

DATA = SHELL["big_tabs"]
SMALL, ALWAYS, NEVER = "small", "always", "never"
MODES = (SMALL, ALWAYS, NEVER)
SETTING = "big_tabs"
TITLE_BAR = 32                         # px kept above a placed window so that its title bar stays on the screen (UI)


class BigTabs:
    def __init__(self, win):
        self.win = win
        self.auto = False              # the expansion of now was made by this module
        self.declined = set()          # tabs the player folded himself: not expanded again until the program closes

    # ------------------------------------------------------------ the facts
    def mode(self):
        return self.win.session.setting(SETTING)

    def narrow(self):
        return self.win.width() / asc.number(self.win.session) < DATA["width"]

    def small_enough(self):
        mode = self.mode()
        return mode == ALWAYS or (mode == SMALL and self.narrow())

    def in_combat(self):
        ch = self.win.session.character
        return ch is not None and bool(ch.in_combat)

    def wants(self, tab):
        return tab in DATA["tabs"] and tab not in self.declined and not self.in_combat() and self.small_enough()

    # ------------------------------------------------------------ the events
    def chosen(self, block, tab):
        """The player chose a tab of the block of the tabs."""
        bid = block.item.get("id", block.pid)
        if self.wants(tab):
            if self.win.expanded != bid:
                self.win.expand_block(bid)
                self.auto = self.win.expanded == bid
        else:
            self.fold()

    def fold(self):
        """Back to the layout, only for what this module expanded."""
        if self.auto:
            self.auto = False
            self.win.expand_block(None)

    def pressed(self, tab, expanding):
        """The button "Expand" / "Fold" of a page (or Esc): the player's own word."""
        self.auto = False
        if expanding:
            self.declined.discard(tab)
        elif tab in DATA["tabs"]:
            self.declined.add(tab)

    def escape(self):
        """Esc in the main window: fold what is expanded; False when nothing was."""
        block = next((b for b in self.win.blocks.values() if getattr(b, "item", {}).get("id", b.pid) == self.win.expanded),
                     None)
        if self.win.expanded is None:
            return False
        self.pressed(getattr(block, "tab", ""), False)
        self.win.expand_block(None)
        return True

    def check(self):
        """The window, a setting or the combat changed: fold what may not stay expanded."""
        if self.auto and (self.in_combat() or not self.small_enough()):
            self.fold()


def place_window(win, pw):
    """The own window "Catalog" of a small main window takes its size and place (inside the screen), unless the player
    gave the window a size by hand or it is already open."""
    big = win.big
    if pw.isVisible() or pw.saved_size() is not None or big.mode() == NEVER or not big.narrow():
        return False
    main, avail = win.geometry(), win.screen().availableGeometry()
    w = min(main.width(), avail.width())
    h = min(main.height(), avail.height() - TITLE_BAR)
    x = max(avail.left(), min(main.x(), avail.right() + 1 - w))
    y = max(avail.top() + TITLE_BAR, min(main.y(), avail.bottom() + 1 - h))
    pw.setGeometry(x, y, w, h)
    pw.fitted = (pw.width(), pw.height())
    return True
