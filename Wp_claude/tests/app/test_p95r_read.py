"""Package 95R B: the reading of the result of OUR OWN throw, tried against a local copy of the chat page (package 86) in a real browser
of this computer (headless). The page answers like Roll20: a message with inline rolls, the dice in the title. Expected values by hand:
the page is told the faces. No Qt, no internet, nothing of the owner's browser profiles.
Run: python Wp_claude/tests/app/test_p95r_read.py"""
import http.server
import json
import os
import re
import shutil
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

S = Suite("test_p95r_read")
TMP = tempfile.mkdtemp(prefix="wp_p95r_")
# the page: window.faces = the faces the dice will show; window.plan = what happens at the next sends ("delay" ms, "others" before ours,
# "lost" = no message, "tip" = the hover has moved the title away as the page does)
PAGE = """<html><body><div id="textchat"><div class="content"></div></div><div id="textchat-input">
<textarea title="Text Chat Input"></textarea><button id="chatSendBtn">Send</button></div><script>
window.faces = []; window.plan = []; window.sent = [];
const add = (cls, rolls, said) => { const m = document.createElement('div'); m.className = 'message general ' + cls;
  m.append(said); for (const [total, dice] of rolls) { const r = document.createElement('span'); r.className = 'inlinerollresult showtip';
    const t = 'Rolling = (' + dice.map(d => '<span class="basicdiceroll' + (d === 20 ? ' critsuccess' : '') + '">' + d + '</span>').join('+') + ')';
    r.setAttribute(window.tip || 'title', t); r.textContent = total; m.append(r, ' '); }
  document.querySelector('#textchat .content').append(m); };
const answer = (line) => (line.match(/\\[\\[.*?\\]\\]/g) || []).map(b => { const n = parseInt((b.match(/(\\d+)d/) || [0, 1])[1]);
  const dice = window.faces.splice(0, n); const plus = (b.replace(/\\[[^\\[\\]]*\\]/g, '').match(/[+-]\\d+(?!d)/g) || []).reduce((x, y) => x + parseInt(y), 0);
  return [dice.reduce((x, y) => x + y, 0) + plus, dice]; });
chatSendBtn.onclick = () => { const line = document.querySelector('textarea').value; window.sent.push(line);
  const p = window.plan.shift() || {}; const rolls = answer(line);
  for (const o of p.others || []) add('', o, 'Somebody secret');
  if (!p.lost) setTimeout(() => { add('you', rolls, 'My secret name'); for (const o of p.after || []) add('', o, 'x'); for (const o of p.own || []) add('you', o, 'x'); }, p.delay || 0); };
</script></body></html>""".encode("ascii")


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
GAME = "http://127.0.0.1:%d/editor" % SERVER.server_address[1]
KEPT = []


def chat():
    """One browser for all cases (a Chromium when there is one), its page loaded anew for each."""
    if not KEPT:
        found = br.find()
        b = next((x for x in found if x.family != FIREFOX), found[0])
        c = cl.Client(TMP, b, start=GAME, prefix=GAME, extra=("-headless",) if b.family == FIREFOX else ("--headless=new",))
        c.open()
        KEPT.append(c)
    c = KEPT[0]
    c.owed = {}
    end = time.monotonic() + 60
    while time.monotonic() < end:
        try:
            if c.state() == cl.READY and js(c, "String(typeof window.plan)") == "object":
                break
        except cl.ERRORS:
            pass
        time.sleep(0.2)
    js(c, "(document.querySelector('#textchat .content').textContent = '', window.faces = [], window.plan = [], window.sent = [], window.tip = 'title', 'x')")
    return c


def js(c, script):
    link, tabs = c.pages()
    return link.evaluate(c.game_tab(tabs), script)


def told(c, faces, plan=()):
    js(c, "(window.faces = %s, window.plan = %s, 'x')" % (json.dumps(list(faces)), json.dumps(list(plan))))


def read(c, line):
    return c.read(line, page.rolls_in(line))


BOW = "**A** Bow [[1d20+4[BAB]+1[Dex] ]], crit 20 x3"


@S.case("one", "the die 18 and +5: the total 23 and the face; what the player typed stays; the message was sent once",
        (cl.OK, ((23, (18,)),), "", ["half a word", 1]))
def _():
    c = chat()
    told(c, [18])
    js(c, "(document.querySelector('textarea').value = 'half a word', 'x')")
    r = read(c, BOW)
    return r.kind, r.rolls, r.why, json.loads(js(c, "JSON.stringify([document.querySelector('textarea').value, window.sent.length])"))


@S.case("others", "messages of others with as many rolls, before and after ours: passed over", ((9, (4,)),))
def _():
    c = chat()
    told(c, [4], [{"others": [[[99, [20]]], [[98, [19]]]], "after": [[[97, [18]]]], "delay": 250}])
    return read(c, BOW).rolls


@S.case("several", "one message with three rolls, one of three dice: (1d20+5, 3d6+2, 1d20)", ((25, (20,)), (12, (1, 3, 6)), (7, (7,))))
def _():
    c = chat()
    told(c, [20, 1, 3, 6, 7])
    return read(c, "**A** Bow [[1d20+5[x] ]], hurt [[3d6+2[x] ]], lucky [[1d20 ]]").rolls


@S.case("lines", "one message of several lines (package 95, 0b): sent once with its line breaks, both boxes read, a foreign one between passed over",
        (((23, (18,)), (7, (7,))), 1, True))
def _():
    c = chat()
    told(c, [18, 7], [{"others": [[[99, [20]], [98, [19]]]]}])
    line = page.ONE + "\n**Bow, aimed**\nHit - [[1d20+5[x] ]]\nLucky 18+ - [[1d20cs>18 ]]"
    assert page.lines_of(line) == [line]
    r = read(c, line)
    sent = json.loads(js(c, "JSON.stringify(window.sent)"))
    return r.rolls, len(sent), sent[0] == line


@S.case("slow", "an answer after 2.5 s is read", ((15, (10,)),))
def _():
    c = chat()
    told(c, [10], [{"delay": 2500}])
    return read(c, BOW).rolls


@S.case("none", "no answer: after 4 s (not 15) nothing is read, the line was sent once", ((), "late", True, "1"))
def _():
    c = chat()
    told(c, [10], [{"lost": True}])
    t0 = time.monotonic()
    r = read(c, BOW)
    return r.rolls, r.why, 3.5 < time.monotonic() - t0 < 7, js(c, "String(window.sent.length)")


@S.case("two", "two at once: the first answer comes late, after the second was sent: the second gets its OWN number (2, not 1)",
        (((), "late"), (((7, (2,)),), "")))
def _():
    c = chat()
    told(c, [1, 2], [{"delay": 4700}, {"delay": 1500}])
    first, second = read(c, BOW), read(c, BOW)
    return (first.rolls, first.why), (second.rolls, second.why)


@S.case("two own", "the player typed a roll himself at the same moment: two own messages, nobody knows which is ours: not read; the next one is", ((), "two", ((9, (4,)),)))
def _():
    c = chat()
    told(c, [18, 4], [{"own": [[[12, [7]]]]}])
    r = read(c, BOW)
    return r.rolls, r.why, read(c, BOW).rolls


@S.case("late between", "the late answer came between two throws: the next one is read at once", ("late", ((8, (3,)),)))
def _():
    c = chat()
    told(c, [1, 3], [{"delay": 4300}])
    first = read(c, BOW)
    time.sleep(1)
    return first.why, read(c, BOW).rolls


@S.case("lost", "the first message never came: whose the next one is nobody knows: not read, never the wrong number; after the time of owing it is",
        ("late", (), ((9, (4,)),)))
def _():
    c = chat()
    told(c, [1, 3, 4], [{"lost": True}])
    first, second = read(c, BOW), read(c, BOW)
    c.owed = {n: (left, known, since - c.times["owed_s"]) for n, (left, known, since) in c.owed.items()}
    return first.why, second.rolls, read(c, BOW).rolls


@S.case("moved title", "the page moves the hover into original-title: the dice are found there", ((23, (18,)),))
def _():
    c = chat()
    told(c, [18])
    js(c, "(window.tip = 'original-title', 'x')")
    return read(c, BOW).rolls


@S.case("numbers only", "what leaves the page: numbers, the words of the program itself; no text and no name of a message", (True, []))
def _():
    c = chat()
    told(c, [18], [{"others": [[[99, [20]]]]}])
    link, tabs = c.pages()
    raw = link.evaluate(c.game_tab(tabs), page.reader(BOW, 1, GAME, c.page))
    got = json.loads(raw)
    words = set(re.findall(r'"([a-z ]+)"', raw)) - {"result", "ok", "sent", "facts", "rolls", "why", "left", "known"} - set(got["facts"])
    return got["rolls"] == [[23, [18]]] and "secret" not in raw, sorted(words - {""})


@S.case("off", "the setting off: the script of before, which reads no roll, no die, no title, no text of a message", [])
def _():
    text = page.script(["x"], GAME, page.data(), look=True)
    body = page.SCRIPT
    return [w for w in ("textContent", "innerText", "innerHTML", "getAttribute", "a.selectors.roll", "s.roll", "s.own", "s.die", "s.title", "DOMParser") if w in body] \
        + [w for w in ("textContent", "DOMParser") if w in text]


@S.case("worker", "the thread: a read job gives the rolls, a plain throw none", [("read", ((23, (18,)),)), ("throw", ())])
def _():
    c = chat()
    told(c, [18, 5])
    w = wk.Worker(c, poll_s=0.5)
    w.put(wk.READ, (BOW,), "a")
    w.put(wk.THROW, (BOW,), "b")
    end = time.monotonic() + 20
    while len(w.results) < 2 and time.monotonic() < end:
        time.sleep(0.1)
    out = [(job, r.rolls) for job, _tag, r in w.results]
    w.stop(3)
    return out


def quit_():
    for c in KEPT:
        try:
            c.link().quit()
        except cl.ERRORS:
            pass
        c.close()
        try:
            c.process.wait(10)
        except subprocess.TimeoutExpired:
            subprocess.run(["taskkill", "/T", "/F", "/PID", str(c.process.pid)], capture_output=True)


if __name__ == "__main__":
    try:
        code = S.run()
    finally:
        quit_()
        SERVER.shutdown()
        shutil.rmtree(TMP, ignore_errors=True)
    sys.exit(code)
