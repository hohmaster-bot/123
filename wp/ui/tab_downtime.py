"""The tab "Downtime" (packages 86 T2, 87A R, [OWNER]): everything between missions that costs attention, time points or
comfort: rows with one clear button each (wp/ui/action_rows.py), the numbers of now on top. No rule of its own."""
from wp.ui.action_rows import ActionRows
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
        self.rows_table = ActionRows(self, "downtime")
        root.insertWidget(1, self.rows_table)
        root.addStretch(1)

    def show_data(self, tr, s):
        ch = s.character
        self.summary.setText(tr("downtime.top", attention=ch.attention, ov=ch.ov, craft=ch.ov_craft,
                                comfort="%d/%d" % (ch.comfort_current, s.view("training")["comfort"]["max"]),
                                training=ch.training))
        self.rows_table.show_data(tr, s)
