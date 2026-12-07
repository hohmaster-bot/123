"""The Race tab (package 36 P3; package 40 P3, owner decision 4; RULES/races.md "Package 40").

The race is a free NAME: a text field the player writes, saved by "Set the name" (set_race_name: journal, undo).
Under it the race abilities the character has, grouped by their race (source race:<id>; the group title is the race
pack name of the catalog, else the id), with the speed, type tags and languages in the summary. Race abilities are
taken from the catalog one by one or as a ready pack (the catalog window); there is no take / change race any more.
Package 40 P4: in the editor mode a "Remove" button removes the selected ability with everything it brought.
"""
from PySide6.QtWidgets import QLineEdit

from wp.app import ui_data
from wp.ui.tab_pages import Page

GROUP = None                           # a group title row (not an ability)


class RacePage(Page):
    TAB = "race"
    COLS = ("name", "race")
    ACTIONS = ("set_name", "choice")
    NEEDS_ROW = False
    REMOVABLE = True
    EDITABLE = True

    def removable(self):
        return self.selected()             # ("feats", id); a title row is None

    def __init__(self, block):
        super().__init__(block)
        self.name = QLineEdit()
        self.extra.addWidget(self.name, 1)
        self.view = None

    def show_data(self, tr, s):
        v = self.view = s.view("race")
        if not self.name.hasFocus():
            self.name.setText(v["name"])
        self.name.setPlaceholderText(tr("tabs_page.race.name_hint"))
        labels = ui_data.race_labels(s)
        rows, texts, tips = [], [], []
        for rid, abilities in v["groups"]:
            label = labels.get(rid, rid)
            rows.append(GROUP)
            texts.append((label, ""))
            tips.append("")
            for fid, name, text in abilities:
                rows.append(("feats", fid))
                texts.append(("    " + name, label))
                tips.append(text)
        self.summary.setText(tr("tabs_page.race.summary", name=v["name"] or tr("tabs_page.race.no_name"),
                                tags=", ".join(v["type_tags"]), speed=v["speed"],
                                langs=", ".join(n + (" *" if native else "") for n, native in v["languages"])))
        self.fill(rows, texts)
        for r, tip in enumerate(tips):
            for c in range(self.table.columnCount()):
                self.table.item(r, c).setToolTip(tip)

    def act(self, key):
        if key == "set_name":
            return self.run("set_race_name", name=self.name.text())
        if key == "choice":                # package 51 (G3): the choice window of the selected race ability
            row = self.selected()
            if row is None or self.block.win is None:
                return None
            from wp.ui.dialogs import open_choices
            return open_choices(self.block.win, row[1])
        return None
