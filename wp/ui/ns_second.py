"""The second panel of tabs beside the first (package 96.3, ux2 L3): on the new main screen as soon as width / scale reaches two_tabs_from
(layout_spec.json screen_new), so on a wide monitor or with a scale the player made smaller; "auto" on 1920x1080 is 1.4 and one panel. Never
the same tab in both: the tab that is asked for goes where it was pressed, the other panel takes the tab that stood there. The tab
of the second panel is remembered with the hero."""
from wp.ui import hero_memory as hm
from wp.ui import layout_spec as ls
from wp.ui.ns_tabs import NewTabs

FIRST, SECOND, PART = "tabs", "tabs_second", "tabs2"          # the block of the profile, the second one, its id on the board
MEMORY = "screen_second_tab"
WANT = ("spells", "doll", "summons", "class")                  # the first choice: the first of these the hero has


def spec():
    return ls.SPEC["screen_new"]


class SecondTabs(NewTabs):
    def select(self, tab):
        got = super().select(tab)
        if got:
            hm.put(self.win, MEMORY, tab)
        return got

    def begin(self, first):
        """What stands in it when it comes: the tab of last time, never the one of the first panel."""
        there = [t for t in self.open_tabs() if t != first.tab]
        kept = hm.get(self.session, MEMORY, "")
        want = next((t for t in (kept,) + WANT if t in there), there[0] if there else self.tab)
        if want != self.tab or want not in self.pages:
            self.bar.setCurrentIndex(self.tabs.index(want))
            self.show_tab(want)


def part(board):
    """The second panel of this board, made when it is needed first."""
    if PART in board.parts:
        return board.parts[PART]
    first = board.parts[FIRST]
    b = SecondTabs(FIRST, dict(first.item, id=SECOND), board.win.shell)
    b.attach(board.win)
    b.setParent(board)
    board.spec["blocks"][PART] = dict(board.spec["blocks"][FIRST])
    board.parts[PART] = board.blocks[SECOND] = b
    b.twin, first.twin = first, b
    b.scale = board.scale
    b.retranslate(board.win.tr)
    if board.win.session.character is not None:
        b.refresh(board.win.session)
    b.set_scale(board.scale)
    b.begin(first)
    return b


def split(board, rects, width):
    """The place of the tabs for two panels, when each gets its least width."""
    r = rects.get(FIRST)
    if r is None or board.parts.get(FIRST) is None or getattr(board.parts[FIRST], "narrow", True) or width / board.scale < spec()["two_tabs_from"]:
        return rects
    part(board)
    x, y, w, h = r
    gap = max(1, round(spec()["px"]["col_gap"] * board.scale))
    one = (w - gap) // 2
    return dict(rects, **{FIRST: (x, y, one, h), PART: (x + one + gap, y, w - gap - one, h)})
