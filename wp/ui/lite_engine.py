"""The blocks of the new main screen that work for Lite without being seen (package 96.1): their data, commands, cards and messages are
used by the small parts (lite_parts.py), so nothing is written twice. blocks = the same names as win.blocks of the full window: while this
Lite is on they stand in their place, so a card finds its block whichever window it was opened from.

near(win, at, do) = do() and its card beside the part that was pressed, not beside the hidden block."""
import importlib

from PySide6.QtWidgets import QWidget

from wp.ui import components as cp

TYPES = {"resources": ("wp.ui.ns_resources", "NewResources"), "combat": ("wp.ui.ns_combat", "NewCombat"),
         "statuses": ("wp.ui.ns_statuses", "NewStatuses"), "ac_block": ("wp.ui.ns_cells", "NewAc"),
         "parameters": ("wp.ui.ns_cells", "NewParameters"), "identity": ("wp.ui.ns_head", "NewIdentity"),
         "reminders": ("wp.ui.ns_reminders", "NewReminders"), "tabs": ("wp.ui.lite_rest", "RestTabs")}
ALL = "all"
SIGNS = tuple(s for s in cp.KINDS["signs"].values() if s)


def plain(text):
    """A message without the sign its line has put before it."""
    return next((text[len(s):].strip() for s in SIGNS if text.startswith(s)), text)


class Speaks:
    """What a hidden block says is said by Lite."""
    lite = None

    def changed(self):
        self.stale = True
        if self.lite is not None:
            self.lite.adapt_soon()

    def tell(self, ok):
        text = plain(self.message.text()) if self.lite is not None and hasattr(self, "message") and not self.message.isHidden() else ""
        if text:
            self.lite.say(text, cp.WARNING if ok else cp.ERROR)

    def _result(self, r):
        got = super()._result(r)
        self.tell(r.ok)
        return got

    def run(self, command, **params):
        r = super().run(command, **params)
        if not hasattr(super(), "_result"):
            self.tell(r.ok)
        return r

    def say(self, text, state=""):
        super().say(text, state)
        if text and self.lite is not None:
            self.lite.say(text, state)


def make(name, lite, parent):
    module, cls = TYPES[name]
    base = getattr(importlib.import_module(module), cls)
    kind = base if name == "tabs" else type("Lite" + cls, (Speaks, base), {})
    b = kind(name, {"id": name, "size": (1, 1)}, dict(lite.win.shell, strips=()))
    b.lite = lite
    b.setParent(parent)
    b.attach(lite.win)
    return b


def light(block, tr, session):
    """The attacks are struck from the wheel here: their rows are not built after every press, only the cells of the class are asked for
    (lite_fight.class_cells)."""
    block._tr, block.session, block.win = tr, session, block.combat.win
    block.rows, block.mechs = (), {}


class Engine:
    def __init__(self, lite):
        self.lite, self.win = lite, lite.win
        self.store = QWidget(lite)
        self.store.hide()
        self.blocks = {}
        for name in TYPES:
            self.blocks[name] = make(name, lite, self.store)
        self.blocks["identity"].tight = True                     # the comfort stands among the counted things, there is no header here
        attacks = self.blocks["combat"].attacks_block
        attacks.show_rows = lambda tr, session: light(attacks, tr, session)
        self.blocks["resources"].take_reminders(self.blocks["reminders"])
        self.late = True

    def __getitem__(self, name):
        return self.blocks[name]

    def attacks(self):
        return self.blocks["combat"].attacks_block

    # ------------------------------------------------------------ in the place of the blocks of the window
    def on(self):
        self.win.blocks = self.blocks

    def off(self):
        self.win.expanded = None
        self.win.blocks = self.win.board.blocks

    def dress(self, colors, scale, tr):
        for b in self.blocks.values():
            b.scale = scale
            b.retranslate(tr)
            if hasattr(b, "set_scale"):
                b.set_scale(scale)
            b.apply_look(colors, scale, self.win.session)

    def refresh(self, topics=(ALL,)):
        for name, b in self.blocks.items():
            if ALL in topics or set(b.reads) & set(topics):
                if name == "identity":           # only its commands are asked, no header is seen
                    b.session = self.win.session
                    continue
                if name == "tabs" and not self.lite.rest_open:   # nobody sees them: they catch up when the window opens
                    self.late = True
                    b.session = self.win.session
                    continue
                b.refresh(self.win.session)

    def catch_up(self):
        if self.late:
            self.late = False
            self.blocks["tabs"].refresh(self.win.session)


def near(win, at, do):
    was = getattr(win, "card", None)
    got = do()
    card = getattr(win, "card", None)
    if card is not None and card is not was:
        card.least = 0
        card.place(at)
    return got
