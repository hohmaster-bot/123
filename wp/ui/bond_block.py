"""The bound animal on the class tab (package 88 C2): who it is, "Make the bond" (an animal that is there, a sample, one's own) and
the end of it. What the bond gives is in the card of the animal by itself."""
from PySide6.QtWidgets import QMenu, QVBoxLayout, QWidget

from wp.app import creature_view as cv
from wp.ui import creation_widgets as cw


class BondCard(QWidget):
    def __init__(self, page):
        super().__init__()
        self.page, self.buttons, self.acts = page, {}, {}
        self.box = QVBoxLayout(self)
        self.box.setContentsMargins(0, 0, 0, 0)

    def show_data(self, tr, s):
        cw.clear(self.box)
        self.tr_, self.session, self.buttons = tr, s, {}
        rows = cv.bonds(s)
        self.setVisible(bool(rows))
        for r in rows:
            fid = r["fid"]
            self.box.addWidget(cw.label("%s: %s" % (r["name"], r["animal"] or tr("bond.nobody")), "block_title"))
            if r["limit"] is not None:
                self.box.addWidget(cw.label(tr("bond.too_strong", cr=r["cr"], n=r["limit"]), "warning"))
            line = [cw.button(tr("bond.make"), lambda f=fid: self.pick(f), focus="bond_make_" + fid)]
            self.buttons["make"] = line[0]
            if r["cid"]:
                line.append(cw.button(tr("bond.open"), lambda c=r["cid"]: self.open(c), focus="bond_open_" + fid))
                line.append(cw.button(tr("bond.end"), lambda c=r["cid"]: self.page.run("bond_creature", cid=c, fid=""),
                                      focus="bond_end_" + fid))
                self.buttons["open"], self.buttons["end"] = line[1:]
            for b in line:
                b.setToolTip(tr("bond.tip"))
            self.box.addWidget(cw.flow(*line))

    def open(self, cid):
        from wp.ui.creature_strip import open_creature
        return open_creature(self.page.block.win, cid)

    def pick(self, fid):
        """{"<creature>": action, "template:<id>": action, "own": action}."""
        tr, run, win = self.tr_, self.page.run, self.page.block.win
        menu, acts = QMenu(self), {}
        for cid, name in cv.unbound(self.session):
            acts[cid] = menu.addAction(name)
            acts[cid].triggered.connect(lambda _=False, c=cid: run("bond_creature", cid=c, fid=fid))
        menu.addSeparator()
        for e in cv.animals(self.session):
            a = acts["template:" + e["id"]] = menu.addAction(str(e["name"]))
            a.triggered.connect(lambda _=False, x=e: run("summon_from_template", entry=x, bond=fid))
        menu.addSeparator()
        acts["own"] = menu.addAction(tr("bond.own"))
        acts["own"].triggered.connect(lambda _=False: self.own(fid))
        self.acts = acts
        if not win.quiet:
            menu.popup(self.buttons["make"].mapToGlobal(self.buttons["make"].rect().bottomLeft()))
        return acts

    def own(self, fid):
        from wp.ui.creature_form import open_creature_form
        return open_creature_form(self.page.block.win, lambda command, **p: self.page.run(command, **dict(p, bond=fid)))
