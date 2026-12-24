"""The tab "Downtime" (package 86 T2, [OWNER]): everything between missions that costs attention, time points or
comfort, in one table: what, the choice, what it gives now, "Do". The counters stand on top. No rule of its own: the
list is wp/app/data/downtime.json, the numbers a dry run of the existing commands."""
from wp.ui import components as cp
from wp.ui.action_table import ACTION_COLS, ActionTable, action_rows, headers, muted_color, run_command
from wp.ui.tab_pages import Page, fit_height


class DowntimePage(Page):
    TAB = "downtime"
    COLS = ("name",)
    ACTIONS = ()
    NEEDS_ROW = False

    def __init__(self, block):
        super().__init__(block)
        self.values = {}
        root = self.layout()
        root.removeWidget(self.table)
        root.removeWidget(self.empty)
        self.table.setParent(self)
        self.table.hide()
        self.empty.hide()
        self.rows_table = ActionTable(len(ACTION_COLS))
        root.insertWidget(1, self.rows_table)
        root.addStretch(1)

    def show_data(self, tr, s):
        ch = s.character
        self.summary.setText(tr("downtime.top", attention=ch.attention, ov=ch.ov, craft=ch.ov_craft,
                                comfort="%d/%d" % (ch.comfort_current, s.view("training")["comfort"]["max"]),
                                training=ch.training))
        rows = action_rows(tr, s, self.block.win, "downtime", self.values, self.press_action, self._show)
        self.rows_table.fill(rows, headers(tr),
                             muted_color(s, self.block.win), cp.warning_color(s, self.block.win))
        fit_height(self.rows_table, len(rows))

    def press_action(self, command, params, _aid):
        return run_command(self, command, params)
