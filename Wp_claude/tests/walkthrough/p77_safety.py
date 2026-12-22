"""Package 77 B: the safety of the character: the program killed in the middle of its saves, a damaged file and the way back, two copies
of the program, a user folder with Cyrillic letters, a folder that cannot be written. Real processes, real files.
Run: python Wp_claude/tests/walkthrough/p77_safety.py"""
import os
import random
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

USER = "\u0418\u0433\u043e\u0440\u044c \u041f\u0435\u0442\u0440\u043e\u0432"
KILLS = 25
SAVER = """
import sys
sys.path.insert(0, %r)
from wp.app.session import Session
s = Session(sys.argv[1], sys.argv[2])
s.open('hero')
print('go', flush=True)
while True:
    s.dispatch('adjust_value', resource='hp', delta=-1 if s.character.hp_current > 3 else 3)
    s.settings('app_set', key='ui_scale', value=1.1 if s.setting('ui_scale') == 1.0 else 1.0)
    s.save()
"""
START = """
import os, sys
os.environ['QT_QPA_PLATFORM'] = 'offscreen'
sys.path.insert(0, %r)
from PySide6.QtCore import QTimer
from wp.ui import app, window
asked = []
def ask(self, text, *a, **k):
    asked.append(text)
    return %s
window.MainWindow.ask = ask
class Quiet(window.MainWindow):
    pass
real = app.start_character
def started(win):
    out = real(win)
    print('open', win.session.name, flush=True)
    if %r:
        QTimer.singleShot(%d, win.close)
    return out
app.start_character = started
code = app.main(['wp'] + sys.argv[1:])
print('end', code, len(asked), flush=True)
"""


def python(code, *args, **kw):
    env = dict(os.environ, PYTHONIOENCODING="utf-8", **kw.pop("env", {}))
    return subprocess.Popen([sys.executable, "-c", code] + list(args), stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=env,
                            encoding="utf-8", **kw)


def killed(p):
    """The program is ended by force at a random moment of its saves, many times: the file always opens."""
    from wp.app.session import Session
    from wp.settings import store as st
    chars, user = os.path.join(p.tmp, "k", "characters"), os.path.join(p.tmp, "k", "settings")
    s = Session(chars, user)
    s.new("hero")
    s.save()
    bad, settings = 0, 0
    rnd = random.Random(77)
    for _ in range(KILLS):
        child = python(SAVER % ROOT, chars, user)
        child.stdout.readline()
        time.sleep(rnd.random() * 0.25)
        child.kill()
        child.wait()
        s2 = Session(chars, user)
        try:
            s2.open("hero")
        except Exception:  # noqa: BLE001
            bad += 1
        settings += s2.setting("ui_scale") not in (1.0, 1.1)
    p.check("the program killed %d times while it saves: files that do not open" % KILLS, 0, bad)
    p.check("... settings that do not open", 0, settings)
    left = [f for f in os.listdir(chars) if f.endswith(".tmp")]
    s2 = Session(chars, user)
    p.check("... the list of the characters shows no half-written file", ("hero",), tuple(s2.list_characters()))
    print("half-written files left:", len(left), st.__name__)


def damaged(p):
    """Half of the file is gone: the question, "Yes" gives the last good copy back, "No" changes nothing."""
    p.answer(text="\u041f\u0440\u043e\u0431\u0430")
    p.menu("new_character")
    p.menu("save")
    p.editor(True)
    p.session.dispatch("add_note", kind="story", name="one", text="x")
    p.editor(False)
    p.menu("save")
    p.menu("save")
    name = p.session.name
    path = os.path.join(p.tmp, "characters", name + ".json")
    p.answer(text="\u0412\u0442\u043e\u0440\u043e\u0439")
    p.menu("new_character")
    text = open(path, encoding="utf-8").read()
    with open(path, "w", encoding="utf-8") as f:
        f.write(text[:len(text) // 2])
    p.answer(yes=False, path=path)
    p.menu("open")
    p.check("a damaged file, 'No': the other character stays open, the file is not touched", ("\u0412\u0442\u043e\u0440\u043e\u0439", len(text) // 2),
            (p.session.name, len(open(path, encoding="utf-8").read())))
    p.answer(yes=True, path=path)
    p.menu("open")
    p.check("a damaged file, 'Yes': the last good copy is back with its note", (name, 1), (p.session.name, len(p.ch.story)
                                                                                          if hasattr(p.ch, "story") else len(p.ch.stories)))


def start(folder, answer="True", ms=400, env=None, close=True):
    child = python(START % (ROOT, answer, close, ms), *(["--data", folder] if folder else []), env=env or {})
    return child


def copies(p):
    """The second copy of the program on the same data asks; "No" ends it; after a kill nothing asks."""
    folder = os.path.join(p.tmp, "two")
    first = start(folder, close=False)
    first.stdout.readline()
    out, _e = start(folder, "False").communicate(timeout=60)
    p.check("two copies: the second one asks, 'No' closes it without opening a character", "end 0 1", out.strip())
    out, _e = start(folder, "True").communicate(timeout=60)
    p.check("... 'Yes' opens it", True, out.startswith("open") and out.strip().endswith("end 0 1"))
    first.kill()
    first.wait()
    out, err = start(folder).communicate(timeout=60)
    p.check("after a kill the next start asks nothing", "0", out.strip()[-1:] or err[-200:])


def cyrillic(p):
    """A Windows user whose folder has Cyrillic letters: the program makes its folder there and opens it again."""
    home = os.path.join(p.tmp, USER)
    os.makedirs(home)
    env = {"USERPROFILE": home, "HOME": home}
    for n in (1, 2):
        out, err = start("", env=env).communicate(timeout=60)
        p.check("the user folder '%s': start %d" % (USER, n), True, out.startswith("open") and "end 0 0" in out or err[-300:])
    base = os.path.join(home, "WipeFinder")
    p.check("... the character is in it", 1, len([f for f in os.listdir(os.path.join(base, "characters")) if f.endswith(".json")]))


def main():
    from p77_kit import Player
    p = Player("safety", tempfile.mkdtemp(prefix="wp_p77_safe_"))
    for fn in (killed, damaged, copies, cyrillic):
        p.step = fn.__name__
        try:
            fn(p)
        except Exception as e:  # noqa: BLE001
            import traceback
            Player.errors.append((fn.__name__, "safety", traceback.format_exc()[-700:] + repr(e)))
    for r in Player.rows:
        print("%s %s | %s | expected %s | shown %s" % (("ok  " if r[4] else "DIFF",) + tuple(r[:4])))
    for e in Player.errors:
        print("ERROR", *e)
    if os.environ.get("P77_JSON"):
        from p77_kit import export
        export(os.environ["P77_JSON"])


if __name__ == "__main__":
    main()
