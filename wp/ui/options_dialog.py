"""The window of the options taken by points (package 89B): "Build the exoskeleton" and "Inventions". Every option is a row:
its name (the hover has the words), how many are taken, minus and plus; the points left stand on top. OK = one command, one
step of the undo. OptionRows is the same list inside the creation, there every press is a choice of the draft."""
from PySide6.QtWidgets import QDialog, QDialogButtonBox, QGridLayout, QScrollArea, QVBoxLayout, QWidget

from wp.app import options_view as ov
from wp.ui import components as cp
from wp.ui import creation_widgets as cw
from wp.ui.dialog_size import SizedDialog

MINUS, PLUS = "\u2212", "+"


class OptionRows(QWidget):
    """The sections of one group; on_less / on_more(option id); plan = {option id: how many}."""

    def __init__(self, tr, group, plan, on_less, on_more, floor=None, points_line=True):
        super().__init__()
        self.buttons, self.counts = {}, {}
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        spent = ov.spent(group["sections"], plan)
        if points_line:
            lay.addWidget(points_label(tr, group, spent))
        floor = floor or {}
        for s in group["sections"]:
            title = tr("options.price", n=s["key"]) if group["price"] else s["name"]
            box, inner = cw.frame(title)
            if s["text"]:
                inner.itemAt(0).widget().setToolTip(s["text"])
            grid = QGridLayout()
            grid.setColumnStretch(0, 1)
            for i, r in enumerate(s["rows"]):
                n = plan.get(r["id"], 0)
                name = cw.label(r["name"], "" if n else "muted")
                tip = r["text"] + ("\n\n" + tr("options.needs", name=r["needs"]) if r["needs"] else "")
                name.setToolTip(tip)
                over = r["most"] is not None and n > r["most"]
                words = tr("options.taken", n=n) if r["most"] is None else tr("options.taken_of", n=n, most=r["most"])
                count = cw.label(("%s " % cp.KINDS["signs"]["warning"] if over else "") + words, "warning" if over else "muted", False)
                less = cw.button(MINUS, lambda x=r["id"]: on_less(x), focus="less_" + r["id"], tip=tr("options.less"),
                                 enabled=n > floor.get(r["id"], 0))
                more = cw.button(PLUS, lambda x=r["id"]: on_more(x), focus="more_" + r["id"], tip=tr("options.more"),
                                 enabled=r["most"] is None or n < r["most"])
                self.buttons.update({"less:" + r["id"]: less, "more:" + r["id"]: more})
                self.counts[r["id"]] = count
                for c, w in enumerate((name, count, less, more)):
                    grid.addWidget(w, i, c)
            inner.addLayout(grid)
            lay.addWidget(box)


def points_label(tr, group, spent):
    left = group["points"] - spent
    text = tr("options.points", taken=spent, n=group["points"])
    if left < 0:
        return cw.label("%s %s" % (cp.KINDS["signs"]["warning"], tr("options.over", n=-left, text=text)), "warning")
    return cw.label(text + (" " + tr("options.left", n=left) if left else ""), "warning" if left else "muted")


class OptionsDialog(SizedDialog, QDialog):
    LEAST = (620, 640)                     # a scrolling list asks for too little (the plus stood outside)

    def __init__(self, win, gid):
        super().__init__(win)
        self.win, self.gid, self.tr_ = win, gid, win.tr
        self.setWindowTitle(win.tr("options.title." + gid))
        self.group = ov.group(win.session, gid)
        self.plan = ov.counts(win.session.character, gid)
        self.floor = dict(self.plan) if self.group["for_good"] and not win.session.editor_mode else {}
        lay = QVBoxLayout(self)
        lay.addWidget(cw.label(win.tr("options.hint." + gid), "muted"))
        self.head = QVBoxLayout()
        lay.addLayout(self.head)
        self.area = QScrollArea()
        self.area.setWidgetResizable(True)
        lay.addWidget(self.area, 1)
        self.box = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        self.box.button(QDialogButtonBox.Ok).setText(win.tr("dialog.ok"))
        self.box.button(QDialogButtonBox.Cancel).setText(win.tr("dialog.cancel"))
        self.box.accepted.connect(self.accept)
        self.box.rejected.connect(self.reject)
        lay.addWidget(self.box)
        self.setup_size(win, "options")
        self.show_plan()

    def show_plan(self):
        at = self.area.verticalScrollBar().value()
        cw.clear(self.head)
        spent = ov.spent(self.group["sections"], self.plan)
        self.head.addWidget(points_label(self.tr_, self.group, spent))
        cost = ov.price(self.win.session.character, self.gid, self.plan)
        if cost:
            self.head.addWidget(cw.label("%s %s" % (cp.KINDS["signs"]["warning"], self.tr_("options.rebuild", n=cost)), "warning"))
        self.rows = OptionRows(self.tr_, self.group, self.plan, lambda x: self.step(x, -1), lambda x: self.step(x, 1), self.floor, False)
        self.area.setWidget(self.rows)
        self.area.verticalScrollBar().setValue(at)

    def step(self, oid, by):
        self.plan[oid] = max(self.floor.get(oid, 0), self.plan.get(oid, 0) + by)
        self.show_plan()

    def params(self):
        return ov.change(self.win.session, self.gid, self.plan)


def open_options(win, run, gid):
    dlg = OptionsDialog(win, gid)

    def done():
        params = dlg.params()
        if params is None:
            return None
        r = run("change_options", **params)
        if getattr(r, "ok", False) and any(not row[3] for row in win.session.view("choices")["choices"]):
            from wp.ui.dialogs import open_choices
            open_choices(win)
        return r
    dlg.accepted.connect(done)
    win.options_dialog = dlg
    if not win.quiet:
        dlg.open()
    return dlg
