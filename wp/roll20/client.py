"""One browser of our own window (package 86 R): its profile folder <data>/roll20/<browser> (the login of Roll20 lives
there), the control port kept beside it, starting it, the state of the window and ONE throw. Nothing is repeated after
the lines may have left. Called from the worker thread only."""
import io
import json
import os
import socket
import subprocess
import time
from collections import namedtuple

from wp.roll20 import links, page
from wp.roll20.ws import HOST

FOLDER = "roll20"
NOTE = "wipefinder_port.json"
CLOSED, NO_GAME, READY = "closed", "no_game", "ready"
BUSY = "busy"                          # a window is starting or holds the profile: no second one
# the file a running browser holds in its profile folder (Chromium family, Firefox)
LOCKS = ("lockfile", "parent.lock")
# the outcomes of a throw: sent; the window is closed; no tab of the game; a game tab without a chat; the lines may or
# may not have left
OK, SHUT, NO_TAB, NO_CHAT, UNSURE = "ok", "closed", "no_game", "no_chat", "unsure"
Result = namedtuple("Result", "kind facts rolls why", defaults=((), ""))      # rolls: ((total, (face, ...)), ...) of the own message
ERRORS = (OSError, ValueError, KeyError, TypeError, AttributeError)
CHROMIUM_FLAGS = ("--no-first-run", "--no-default-browser-check", "--disable-background-timer-throttling",
                  "--disable-backgrounding-occluded-windows", "--disable-renderer-backgrounding")
# a fresh Firefox profile: no welcome pages, no slow timers in a minimized window
FIREFOX_PREFS = (("browser.aboutwelcome.enabled", "false"), ("browser.shell.checkDefaultBrowser", "false"),
                 ("browser.startup.homepage_override.mstone", '"ignore"'),
                 ("datareporting.policy.dataSubmissionPolicyBypassNotification", "true"),
                 ("dom.min_background_timeout_value", "4"),
                 ("dom.timeout.enable_budget_timer_throttling", "false"))


def free_port():
    with socket.socket() as s:
        s.bind((HOST, 0))
        return s.getsockname()[1]


def plain(path):
    """A browser does not take the long form of a path."""
    return path[4:] if path.startswith("\\\\?\\") else path


class Client:
    def __init__(self, base, browser, start=page.START, prefix=page.GAME, extra=(), launch=subprocess.Popen):
        self.browser, self.start_url, self.prefix, self.extra = browser, start, prefix, tuple(extra)
        self.folder = os.path.join(base, FOLDER, browser.bid)
        self.page = page.data()
        self.times = self.page["times"]
        self.launch, self.process, self._link = launch, None, None
        self.started = None                 # when the browser was started and has not answered yet
        self.owed = {}                      # {rolls in a line: (lines whose message was not seen, own messages known, since when)}

    # ------------------------------------------------------------ the note beside the profile
    def note(self):
        try:
            with io.open(os.path.join(self.folder, NOTE), encoding="ascii") as f:
                got = json.load(f)
            return got if isinstance(got, dict) else {}
        except (OSError, ValueError):
            return {}

    def keep(self, **values):
        got = dict(self.note(), **values)
        os.makedirs(self.folder, exist_ok=True)
        with io.open(os.path.join(self.folder, NOTE), "w", encoding="ascii") as f:
            json.dump(got, f)

    # ------------------------------------------------------------ the connection
    def link(self):
        """The connection to the port of the note; None when there was never one."""
        got = self.note()
        port = got.get("port")
        if not isinstance(port, int):
            return None
        if self._link is None or self._link.port != port:
            if self.browser.family == links.FIREFOX:
                self._link = links.Firefox(port, self.times, got.get("session", ""),
                                           lambda sid: self.keep(session=sid))
            else:
                self._link = links.Chromium(port, self.times)
        return self._link

    def pages(self):
        """(connection, tabs), or (None, ()) when the window is closed."""
        link = self.link()
        if link is None:
            return None, ()
        try:
            tabs = link.pages()
            if tabs:                           # a browser that just began may have no tab yet
                self.started = None
            return link, tabs
        except ERRORS:
            link.close()
            self._link = None
            return None, ()

    def game_tab(self, tabs):
        return next((key for key, url in tabs if url.startswith(self.prefix)), None)

    def state(self):
        link, tabs = self.pages()
        if link is None:
            return CLOSED
        return READY if self.game_tab(tabs) is not None else NO_GAME

    # ------------------------------------------------------------ the window
    def command(self, port):
        folder = plain(self.folder)
        if self.browser.family == links.FIREFOX:
            return [self.browser.path, "-no-remote", "-profile", folder, "--remote-debugging-port", str(port),
                    *self.extra, self.start_url]
        return [self.browser.path, "--user-data-dir=" + folder, "--remote-debugging-port=%d" % port,
                *CHROMIUM_FLAGS, *self.extra, self.start_url]

    def _prepare(self):
        os.makedirs(self.folder, exist_ok=True)
        prefs = os.path.join(self.folder, "user.js")
        if self.browser.family == links.FIREFOX and not os.path.exists(prefs):
            with io.open(prefs, "w", encoding="ascii") as f:
                f.write("".join('user_pref("%s", %s);\n' % p for p in FIREFOX_PREFS))

    def in_use(self):
        """A browser holds this profile: its lock file cannot be opened. A second browser with the same profile would
        only show an error (Firefox) or lose the control port (Chromium)."""
        for name in LOCKS:
            try:
                with open(os.path.join(self.folder, name), "rb"):
                    pass
            except PermissionError:
                return True
            except OSError:
                pass
        return False

    def starting(self):
        """Started a moment ago, or still running and not heard from yet."""
        if self.started is None:
            return False
        age = time.monotonic() - self.started
        if age < self.times["grace_s"]:
            return True
        return age < self.times["start_s"] and self.process is not None and self.process.poll() is None

    def start(self, port):
        self.started = time.monotonic()
        self._prepare()
        self.process = self.launch(self.command(port), stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                                   stderr=subprocess.DEVNULL)

    def open(self):
        """The window of Roll20: brought up when it is there, else started. True = it was started now; BUSY = it is
        on its way (or the profile is taken by a window that does not answer): nothing is started."""
        link, tabs = self.pages()
        if link is not None and tabs:
            key = self.game_tab(tabs) or tabs[0][0]
            try:
                link.front(key)
            except ERRORS:
                pass
            return False
        if self.starting():
            return BUSY
        if link is not None:                   # the browser runs without a window
            if self.browser.family == links.FIREFOX:
                try:
                    link.new_window(self.start_url)
                except ERRORS:
                    return BUSY
                return True
            self.start(link.port)              # Chromium: the same folder gets a new window
            return True
        if self.in_use():
            return BUSY
        port = free_port()
        self._link = None
        self.keep(port=port, session="")
        self.start(port)
        return True

    # ------------------------------------------------------------ one throw
    def throw(self, lines, look=False):
        link, tabs = self.pages()
        if link is None:
            return Result(SHUT, {})
        key = self.game_tab(tabs)
        if key is None:
            return Result(NO_TAB, {})
        try:
            got = json.loads(link.evaluate(key, page.script(lines, self.prefix, self.page, look)))
        except ERRORS:                         # the script may have run: never a second time
            link.close()
            self._link = None
            return Result(UNSURE, {})
        kind = {"ok": OK, "no chat": NO_CHAT, "foreign": NO_TAB}.get(got.get("result"), UNSURE)
        return Result(kind, got.get("facts") or {})

    def read(self, line, count):
        """One line sent and its own message read (package 95R). A line whose message did not come in time is owed for a while: it may
        still come before the message of the next line, so that one is not taken for the new throw."""
        link, tabs = self.pages()
        if link is None:
            return Result(SHUT, {})
        key = self.game_tab(tabs)
        if key is None:
            return Result(NO_TAB, {})
        now = time.monotonic()
        owed, known, since = self.owed.pop(count, (0, 0, now))
        if now - since >= self.times["owed_s"]:
            owed, since = 0, now
        try:
            got = json.loads(link.evaluate(key, page.reader(line, count, self.prefix, self.page, owed, known)))
        except ERRORS:                         # the script may have run: never a second time
            link.close()
            self._link = None
            self.owed[count] = (owed + 1, known, since)
            return Result(UNSURE, {}, (), "unsure")
        kind = {"ok": OK, "no chat": NO_CHAT, "foreign": NO_TAB}.get(got.get("result"), UNSURE)
        rolls, why = got.get("rolls") or (), str(got.get("why") or "")
        if kind == OK and got.get("left"):
            self.owed[count] = (int(got["left"]), int(got.get("known") or 0), since if owed else now)
        return Result(kind, got.get("facts") or {}, tuple((int(n), tuple(int(d) for d in dice)) for n, dice in rolls), why)

    def close(self):
        """The program goes: the connection is ended, the window of the player stays."""
        if self._link is not None:
            self._link.close()
            self._link = None
