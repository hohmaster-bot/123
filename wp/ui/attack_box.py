"""The special attacks a feat (or a thing) brings, in the creation window (package 99): the list of the styles without its levels."""
from wp.app import create as cr
from wp.ui.group_boxes import ManeuverForm, ManeuversBox


class AttackForm(ManeuverForm):
    """A special attack of a feat: it is there as soon as the feat is, so no level is asked."""

    def __init__(self, win, row, done, title="", group=""):
        super().__init__(win, row, done, title or win.tr("create.attack.title"), group)
        for w in (self.level, self.until):
            self.lines.setRowVisible(w, False)


class AttacksBox(ManeuversBox):
    field, form_class = "maneuvers", AttackForm

    def kinds(self):
        return ()                              # "for one weapon" is a tick of the attack itself

    def show_rows(self):
        """One plain list: nothing here belongs to a weapon of a style."""
        super(ManeuversBox, self).show_rows()

    def current(self):
        return super(ManeuversBox, self).current()

    def _open(self, row, done):
        self.dialog = self.form_class(self.win, row, done)
        if not self.win.quiet:
            self.dialog.open()
        return self.dialog

    def value(self):
        """Every attack with an id of its own: the sheet knows it by that."""
        out, taken = [], {str(r["id"]) for r in self.rows if r.get("id")}
        for r in self.rows:
            r = {k: v for k, v in r.items() if k not in ("level", "until_level") or v}
            if not r.get("id"):
                r["id"] = cr.new_id(str(r.get("name") or "attack"), taken)
                taken.add(r["id"])
            out.append(r)
        return {self.field: out}
