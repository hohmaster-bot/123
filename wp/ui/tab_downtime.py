"""The tab "Downtime" (packages 86 T2, 87A R, [OWNER]): everything between missions that costs attention, time points or
comfort: rows with one clear button each (wp/ui/action_rows.py), the numbers of now on top. No rule of its own."""
from wp.ui import auto_scale as asc
from wp.theme import qss
from wp.ui.action_rows import ActionRows
from wp.ui.downtime_top import DowntimeTop
from wp.ui.tab_pages import Page


class DowntimePage(Page):
    TAB = "downtime"
    COLS = ("name",)
    ACTIONS = ()
    NEEDS_ROW = False

    def __init__(self, block):
        super().__init__(block)
        root = self.layout()
        root.removeWidget(self.table)
        root.removeWidget(self.empty)
        self.table.setParent(self)
        self.table.hide()
        self.empty.hide()
        self.summary.hide()
        self.top = DowntimeTop()               # package 87B B-1.2: large, with the bar of the comfort
        self.rows_table = ActionRows(self, "downtime")
        root.insertWidget(root.indexOf(self.summary) + 1, self.top)
        root.insertWidget(root.indexOf(self.top) + 1, self.rows_table)
        root.addStretch(1)

    def show_data(self, tr, s):
        ch, win = s.character, self.block.win
        theme = win.theme() if win is not None else s.theme()
        self.top.show_data(tr, ch, s.view("training")["comfort"]["max"], asc.number(s),
                           (s.setting("resource_style"), qss.all_colors(theme, qss.fallback_of(theme))))
        self.rows_table.show_data(tr, s)
