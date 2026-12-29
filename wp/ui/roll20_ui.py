"""Package 86 R: the window side of the throws into Roll20: the setting, the mark "Roll20" (the menu bar of the main
window, the bar of Lite), the messages and the facts of "Check". The talking to the browser is wp/roll20, in a thread of
its own: nothing here waits for it."""
import os

from PySide6.QtCore import QObject, QTimer
from PySide6.QtWidgets import QPushButton

from wp.app import roll_read as rr
from wp.app.session import SETTINGS_TOPICS
from wp.roll20 import browsers as br
from wp.roll20 import client as cl
from wp.roll20 import page
from wp.roll20 import worker as wk
from wp.ui import components as cp
from wp.ui import read_ui

TARGET, BROWSER, ROLL20 = "roll_target", "roll20_browser", "roll20"
FILES = "roll20_files"                       # package 87A: {browser id: the file the player pointed at}
TARGETS = ("copy", ROLL20)
DOT = "\u25cf"
TICK_MS = 200
TEST_ROLL = "WipeFinder [[1d20 ]]"
LEAVE_S = 1                                  # s: how long the program waits for the thread when it goes


class Unread(str):
    """The words of a throw that cannot be read: the old look, or several lines."""


class Thrower(QObject):
    def __init__(self, win):
        super().__init__(win)
        self.win, self.worker, self.bid, self.found = win, None, "", None
        self.marks, self.listeners, self.facts = [], [], ""
        self.timer = QTimer(self)
        self.timer.setInterval(TICK_MS)
        self.timer.timeout.connect(self.tick)
        self.corner = self.new_mark()
        win.menuBar().setCornerWidget(self.corner)
        win.session.subscribe(self.on_topics)
        self.sync()

    # ------------------------------------------------------------ what is chosen
    def on(self):
        return not self.win.preview and self.win.session.setting(TARGET) == ROLL20

    def browsers(self):
        if self.found is None:
            self.found = br.find(own=dict(self.win.session.setting(FILES)))
        return self.found

    def look_again(self):
        """The browsers of now, without a restart of the program (package 87A)."""
        self.found = None
        self.sync()
        return self.browsers()

    def point_at(self, path):
        """The file of a browser in an unusual folder: it is kept and chosen; False = none of the five."""
        got = br.of_file(path)
        if got is None:
            self.say(self.win.tr("roll20.wrong_file"))
            return False
        self.win.set_setting(FILES, dict(self.win.session.setting(FILES), **{got[0]: got[1]}))
        self.found = None
        self.win.set_setting(BROWSER, got[0])
        return True

    def listed(self):
        """((id, the words, is it on this computer), ...): always all five, Firefox last."""
        tr, have = self.win.tr, {b.bid for b in self.browsers()}
        out = []
        for bid in br.SHOWN:
            name = br.named(bid)
            if bid not in have:
                name = tr("roll20.not_here", name=name)
            elif bid == "firefox":
                name = tr("roll20.firefox", name=name)
            out.append((bid, name, bid in have))
        return tuple(out)

    def browser(self):
        want = self.win.session.setting(BROWSER)
        found = self.browsers()
        return next((b for b in found if b.bid == want), found[0] if found else None)

    def make(self, browser):
        """The thread of this browser; the profile folder is in the data folder of the program (tests replace this)."""
        return wk.Worker(cl.Client(os.path.dirname(self.win.session.user_dir), browser))

    def ensure(self):
        browser = self.browser()
        if browser is None:
            return None
        if self.worker is None or self.bid != browser.bid:
            self.stop()
            self.worker, self.bid = self.make(browser), browser.bid
        return self.worker

    def stop(self, wait_s=0):
        if self.worker is not None:
            self.worker.stop(wait_s)
            self.worker = None

    def on_topics(self, topics):
        if tuple(topics) == SETTINGS_TOPICS:
            self.sync()

    def sync(self):
        """The setting of now: the thread runs only while throwing is chosen."""
        if self.on():
            self.ensure()
            self.timer.start()
        else:
            self.timer.stop()
            self.stop()
        self.show_marks()

    def state(self):
        return self.worker.state if self.worker is not None else cl.CLOSED

    # ------------------------------------------------------------ the presses
    def say(self, text, state=cp.WARNING):
        from wp.ui import roll_copy
        roll_copy.say(self.win, text, state)

    def send(self, job, lines=(), tag=None):
        if not self.on():
            return False
        worker = self.ensure()
        if worker is None:
            self.say(self.win.tr("roll20.no_browser"))
            return False
        worker.put(job, lines, tag)
        self.timer.start()
        return True

    def throw(self, text, what, press=None):
        """The text just copied goes into the chat too (roll_copy.put, the one place of it). Package 95R: with the reading on its own
        message is read (press = what was thrown); a line that cannot be read is thrown as before and says so."""
        lines = page.lines_of(text)
        if press is not None and lines and rr.on(self.win.session) and "[[" in text:
            if rr.can_read(text):
                return self.send(wk.READ, lines, (what, press))
            return self.send(wk.THROW, lines, Unread(what))
        return bool(lines) and self.send(wk.THROW, lines, what)

    def open(self):
        return self.send(wk.OPEN)

    def check(self):
        return self.send(wk.CHECK, (TEST_ROLL,))

    def try_reading(self):
        """The button "Check the reading": one line of its own; it switches the setting on when the number came back."""
        self.facts = self.win.tr("roll_read.wait")
        self.tell()
        return self.send(wk.TRY, (read_ui.check_line(self.win.tr),))

    def tell(self):
        for listener in self.listeners:
            listener()

    # ------------------------------------------------------------ what came back
    def facts_of(self, result):
        tr = self.win.tr
        if result.kind == cl.SHUT:
            return tr("roll20.facts.closed")
        if result.kind == cl.NO_TAB:
            return tr("roll20.facts.no_game", address=page.GAME)
        got = result.facts
        if "field" not in got:
            return tr("roll20.facts.unsure")
        return tr("roll20.facts.chat", field=got.get("field", 0), button=got.get("button", 0),
                  before=got.get("messages", 0), after=got.get("after", got.get("messages", 0)))

    def report(self, job, tag, result):
        tr = self.win.tr
        if job == wk.READ and result.kind == cl.OK:
            what, press = tag
            return read_ui.arrived(self.win, what, press, result) if result.rolls else self.say(tr("roll_read.unread"))
        if job in (wk.THROW, wk.READ):
            if result.kind == cl.OK and isinstance(tag, Unread):
                self.say(tr("roll_read.unread"))
            elif result.kind == cl.OK:
                self.say(tr("roll20.thrown", what=tag), "")
            else:
                self.say(tr("roll20.unsure" if result.kind == cl.UNSURE else "roll20.not_thrown"))
        elif job == wk.OPEN and result.kind in (wk.FAILED, cl.BUSY):
            self.say(tr("roll20.busy" if result.kind == cl.BUSY else "roll20.no_start"))
        elif job == wk.CHECK:
            self.facts = self.facts_of(result)
            self.tell()
        elif job == wk.TRY:
            self.facts = read_ui.tried(self, result)
            self.tell()

    def tick(self):
        if self.worker is None:
            return
        while self.worker.results:
            self.report(*self.worker.results.popleft())
        self.show_marks()

    # ------------------------------------------------------------ the mark
    def new_mark(self):
        b = QPushButton()
        b.setObjectName("roll20")
        b.clicked.connect(lambda _=False: self.open())
        self.marks.append(b)
        return b

    def show_marks(self):
        tr, on, state = self.win.tr, self.on(), self.state()
        for b in self.marks:
            b.setVisible(on)
            b.setText("%s %s" % (DOT, tr("roll20.mark")))
            b.setToolTip(tr("roll20.state." + state))
            if b.property("state") != state:
                b.setProperty("state", state)
                cp.repolish(b)


def throw(win, text, what, press=None):
    """roll_copy.put: the copied roll into the chat, when that is chosen."""
    thrower = getattr(win, "roll20", None)
    return thrower is not None and thrower.throw(text, what, press)
