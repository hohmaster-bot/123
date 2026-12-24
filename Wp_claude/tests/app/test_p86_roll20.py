"""Package 86 R: throws into the chat, tried against a small local copy of the chat page with EVERY browser of this
computer (headless); the address check is switched to the copy only here. Expected values by hand from the package text.
No Qt, no internet, nothing of the owner's browser profiles.
Run: python Wp_claude/tests/app/test_p86_roll20.py"""
import http.server
import json
import os
import shutil
import socket
import subprocess
import sys
import tempfile
import threading
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402

from wp.roll20 import browsers as br  # noqa: E402
from wp.roll20 import client as cl  # noqa: E402
from wp.roll20 import page  # noqa: E402
from wp.roll20 import worker as wk  # noqa: E402
from wp.roll20.links import FIREFOX  # noqa: E402

S = Suite("test_p86_roll20")
TMP = tempfile.mkdtemp(prefix="wp_p86r_")
PAGE = (b'<html><body><div id="textchat"><div class="content"></div></div><div id="textchat-input">'
        b'<textarea title="Text Chat Input"></textarea><button id="chatSendBtn">Send</button></div>'
        b"<script>chatSendBtn.onclick=()=>{const d=document.createElement('div');d.className='message';"
        b"d.textContent=document.querySelector('textarea').value;document.querySelector('#textchat .content').append(d)}"
        b"</script></body></html>")
READ = ("JSON.stringify([[...document.querySelectorAll('#textchat .message')].map(d => d.textContent),"
        " document.querySelector('textarea').value])")
HEADLESS = {True: ("-headless",), False: ("--headless=new",)}
FOUND = br.find()


class Pages(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.send_header("Content-Type", "text/html")
        self.send_header("Content-Length", str(len(PAGE)))
        self.end_headers()
        self.wfile.write(PAGE)

    def log_message(self, *args):
        pass


SERVER = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Pages)
threading.Thread(target=SERVER.serve_forever, daemon=True).start()
BASE = "http://127.0.0.1:%d" % SERVER.server_address[1]
GAME = BASE + "/editor"


def client(browser, tag, start=GAME):
    extra = HEADLESS[browser.family == FIREFOX]
    return cl.Client(os.path.join(TMP, tag), browser, start=start, prefix=GAME, extra=extra)


def wait(c, states, seconds=40):
    end = time.monotonic() + seconds
    while time.monotonic() < end:
        got = c.state()
        if got in states:
            return got
        time.sleep(0.3)
    return c.state()


def loaded(c, seconds=60):
    """A fresh profile takes a while to show its first page: wait for the page itself."""
    end = time.monotonic() + seconds
    while time.monotonic() < end:
        try:
            link, tabs = c.pages()
            if link and tabs and link.evaluate(c.game_tab(tabs) or tabs[0][0],
                                               "String(!!document.querySelector('textarea'))") == "true":
                return True
        except cl.ERRORS:
            pass
        time.sleep(0.5)
    return False


def read(c):
    link, tabs = c.pages()
    return json.loads(link.evaluate(tabs[0][0] if c.game_tab(tabs) is None else c.game_tab(tabs), READ))


def run_js(c, script):
    link, tabs = c.pages()
    return link.evaluate(c.game_tab(tabs) or tabs[0][0], script)


def quit_(c):
    """Only what this test started: the browser is asked to close; its process tree is ended if it did not."""
    try:
        link = c.link()
        if link is not None:
            link.pages()
            link.quit()
    except cl.ERRORS:
        pass
    c.close()
    p = c.process
    if p is not None:
        try:
            p.wait(10)
        except subprocess.TimeoutExpired:
            subprocess.run(["taskkill", "/T", "/F", "/PID", str(p.pid)], capture_output=True)


def one_browser(browser):
    """The whole round with one browser; the facts as a dict."""
    out = {}
    c = client(browser, browser.bid)
    try:
        first, second = c.open(), c.open()                 # while it starts: no second browser
        out["pressed twice"] = (first, second is not True)
        out["ready"] = wait(c, (cl.READY,), 90)
        out["loaded"] = loaded(c)
        run_js(c, "(document.querySelector('textarea').value = 'my own words', 'x')")
        got = c.throw(["/r 1d20+5 \\ A", "/r 1d8 \\ \"B\" </script>"], look=True)
        out["two"] = (got.kind, got.facts.get("field"), got.facts.get("button"), got.facts.get("after"))
        out["there"] = read(c)
        c.close()                                  # the program goes: the window of the player stays
        again = client(browser, browser.bid)       # the program restarted: the same folder, the same window
        out["found again"] = (again.state(), again.open())
        again.close()
        w = wk.Worker(client(browser, browser.bid), poll_s=0.5)
        t0 = time.monotonic()
        for i in range(30):
            w.put(wk.THROW, ["n%02d" % i], i)
        out["queued at once"] = time.monotonic() - t0 < 0.5
        end = time.monotonic() + 60
        while len(w.results) < 30 and time.monotonic() < end:
            time.sleep(0.2)
        out["thirty"] = (len(w.results), {r.kind for _j, _t, r in w.results})
        w.stop(5)
        c.close()
        out["order"] = read(c)[0][2:] == ["n%02d" % i for i in range(30)]
        run_js(c, "(history.pushState({}, '', '/elsewhere'), 'x')")       # another address: nothing is sent
        got = c.throw(["no"])
        out["foreign"] = (got.kind, len(read(c)[0]))
        quit_(c)
        out["killed"] = (wait(c, (cl.CLOSED,), 20), c.throw(["x"]).kind)
    finally:
        quit_(c)
    return out


WANT = {"pressed twice": (True, True), "ready": cl.READY, "loaded": True, "two": (cl.OK, 1, 1, 2), "there": [["/r 1d20+5 \\ A", "/r 1d8 \\ \"B\" </script>"],
        "my own words"], "found again": (cl.READY, False), "queued at once": True, "thirty": (30, {cl.OK}),
        "order": True, "foreign": (cl.NO_TAB, 32), "killed": (cl.CLOSED, cl.SHUT)}


def browser_case(browser):
    def got():
        out = one_browser(browser)
        return {k: out.get(k) for k in WANT if out.get(k) != WANT[k]}
    return got


for b in FOUND:
    S.case("chat-" + b.bid, "with %s: two lines once each in order, the typed text stays; found again after a restart; "
           "30 in a row all in order; another address gets nothing; killed = closed" % b.name, {})(browser_case(b))


@S.case("find", "the browsers: known folders and the registry; Opera GX by its folder; none = none",
        ([("opera_gx", "opera_gx"), ("edge", "chromium")], []))
def _():
    env = {"LOCALAPPDATA": "L", "ProgramFiles": "P", "ProgramFiles(x86)": "X"}
    there = {os.path.join("X", "Microsoft", "Edge", "Application", "msedge.exe"), "D:\\Opera GX\\opera.exe"}
    reg = {"opera.exe": ["D:\\Opera GX\\opera.exe"]}
    got = br.find(env, lambda exe: reg.get(exe, []), lambda p: p in there)
    return ([(x.bid, "opera_gx" if "GX" in x.path else x.family) for x in got],
            br.find({}, lambda exe: [], lambda p: False))


@S.case("taken", "the port of the note is held by something else: closed, a throw goes nowhere; no window yet: closed",
        (cl.CLOSED, cl.SHUT, cl.CLOSED))
def _():
    fake = br.Browser("chrome", "Chrome", "none.exe", "chromium")
    c = cl.Client(os.path.join(TMP, "taken"), fake, prefix=GAME)
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        s.listen(5)
        c.keep(port=s.getsockname()[1])
        first, second = c.state(), c.throw(["x"]).kind
    return first, second, cl.Client(os.path.join(TMP, "never"), fake).state()


@S.case("no-game", "a window without a tab of the game: nothing is sent", (cl.NO_GAME, cl.NO_TAB, 0))
def _():
    b = next((x for x in FOUND if x.bid == "edge"), FOUND[0])
    c = client(b, "nogame", start=BASE + "/login")
    try:
        c.open()
        state = wait(c, (cl.NO_GAME, cl.READY))
        loaded(c)
        kind = c.throw(["x"]).kind
        return state, kind, len(read(c)[0])
    finally:
        quit_(c)


@S.case("one-only", "a second press while the window starts, or with the profile held by a browser that does not answer, "
        "starts nothing", (True, cl.BUSY, 1, cl.BUSY, 0))
def _():
    fake = br.Browser("firefox", "Firefox", "f.exe", "firefox")
    made, none = [], []
    c = cl.Client(os.path.join(TMP, "one"), fake, launch=lambda args, **kw: made.append(args))
    first, second = c.open(), c.open()
    held = cl.Client(os.path.join(TMP, "held"), fake, launch=lambda args, **kw: none.append(args))
    os.makedirs(held.folder)
    lock = os.path.join(held.folder, "parent.lock")
    import ctypes
    api = ctypes.windll.kernel32
    api.CreateFileW.restype = ctypes.c_void_p
    handle = api.CreateFileW(lock, 0x40000000, 0, None, 4, 0x80, None)       # no sharing, as a browser does
    try:
        third = held.open()
    finally:
        api.CloseHandle(ctypes.c_void_p(handle))
    return first, second, len(made), third, len(none)


@S.case("command", "the window is started with its own profile folder in the data folder, a control port, the constant "
        "address; two browsers never share a folder", (True, True, True, True, True))
def _():
    made = []
    for bid, family in (("edge", "chromium"), ("firefox", "firefox")):
        c = cl.Client(os.path.join(TMP, "cmd"), br.Browser(bid, bid, bid + ".exe", family),
                      launch=lambda args, **kw: made.append(args))
        c.open()
    edge, fox = made
    return (edge[1] == "--user-data-dir=" + os.path.join(TMP, "cmd", "roll20", "edge"),
            edge[2].startswith("--remote-debugging-port=") and edge[-1] == page.START,
            fox[1:4] == ["-no-remote", "-profile", os.path.join(TMP, "cmd", "roll20", "firefox")],
            "--remote-debugging-port" in fox and fox[-1] == page.START,
            page.GAME == "https://app.roll20.net/editor" and page.START.startswith("https://app.roll20.net/"))


if __name__ == "__main__":
    code = S.run()
    SERVER.shutdown()
    shutil.rmtree(TMP, ignore_errors=True)
    sys.exit(code)
