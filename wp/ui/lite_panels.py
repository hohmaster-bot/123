"""The plates of Lite the player can add to a page (package 76 B): more blocks of the main window as they are, the same commands,
the same dialogs. PANELS = {kind: (its class, the block of the main window)} together with the plates of package 75
(lite_blocks.py); every other kind is a tab page (lite_blocks.PageBlock)."""
from wp.app import lite_data as ld
from wp.ui import components as cp
from wp.ui import lite_blocks as lb
from wp.ui.combat_defense import DefenseRow
from wp.ui.combat_tab import CombatBlock
from wp.ui.lite_blocks import OnPlate
from wp.ui.resources_block import ResourcesBlock
from wp.ui.screen_blocks import AcBlock, ParametersBlock
from wp.ui.status_blocks import FavoritesBlock, RemindersBlock


class AttacksLite(OnPlate, CombatBlock):
    """The attacks and the maneuvers of the combat block with their message line."""

    def _show(self):
        super()._show()
        for w in list(self.buttons.values()) + list(self.spenders.values()) + [self.round, self.pressure, self.defense_row, self.moves] + [
                g for gs in self.groups.values() for g in gs]:
            w.hide()


class DefenseLite(OnPlate, AcBlock):
    """The AC by zones and under it the defense line: DR, resistances, SR, the next attack, the state below 0 HP, the stance."""

    def __init__(self, pid, item, shell):
        super().__init__(pid, item, shell)
        self.session = None
        self.row = DefenseRow(self)
        self.box.addWidget(self.row)
        self.reads = tuple(self.reads) + ("combat", "defense", "statuses", "resources")

    def refresh(self, session):
        self.session = session
        super().refresh(session)

    def _show(self):
        super()._show()
        if self._tr is not None and self.session is not None and self.session.character is not None:
            self.row.show(self._tr, self.session.view("combat"), self.session)
            self.stale = True

    def run(self, command, **params):
        return self.lite.show_result(self.session.dispatch(command, **params))


class ResourcesLite(OnPlate, ResourcesBlock):
    """All the resources with their buttons and the counts of the day."""

    def _show(self):
        super()._show()
        self.bars.hide()                   # the thickness of the bars is chosen in the main window

    def flask(self, kind):
        _w, h = super().flask(kind)
        return float(lb.LITE["bar_w"]) * self.scale, h


class ParametersLite(OnPlate, ParametersBlock):
    pass


class FavoritesLite(OnPlate, FavoritesBlock):
    """Nothing in it: it says so instead of an empty plate."""

    def _show(self):
        super()._show()
        if self._tr is not None and self.session is not None:
            cp.say(self.message, "" if self.here() else self._tr("lite.nothing"))
            self.message.setVisible(not self.here())


class RemindersLite(OnPlate, RemindersBlock):
    pass


PANELS = {ld.LIFE: (lb.LifeBlock, "resources"), ld.FIGHT: (lb.FightBlock, "combat"), ld.STATUSES: (lb.StatusBlock, "statuses"),
          ld.QUICK: (lb.QuickLite, "quick_access"), ld.ATTACKS: (AttacksLite, "combat"), ld.DEFENSE: (DefenseLite, "ac_block"),
          ld.RESOURCES: (ResourcesLite, "resources"), "parameters": (ParametersLite, "parameters"),
          "favorites": (FavoritesLite, "favorites"), "reminders": (RemindersLite, "reminders"),
          ld.BAR: (lb.BarBlock, "tabs"), ld.PILL: (lb.PillBlock, "resources")}


def build(lite, kind):
    """The block of a kind for the Lite window."""
    if kind in PANELS:
        cls, pid = PANELS[kind]
        return lb.make(cls, lite, pid)
    return lb.make(lb.PageBlock, lite, "tabs").build(kind)
