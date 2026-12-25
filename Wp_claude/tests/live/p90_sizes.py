"""Package 90, point 5: the windows 1024 / 1366 / 1920 wide on a screen scaled 100 / 125 / 150 % (QT_SCALE_FACTOR of this program only),
offscreen: every hero, every big tab: cut words, too small targets, a page that has to be moved sideways, a window that does not
fit. Run: python Wp_claude/tests/live/p90_sizes.py; exit 1 = something was found."""
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
SIZES = ((1024, 768), (1366, 768), (1920, 1080))
FACTORS = ("1", "1.25", "1.5")


def one(factor):
    for p in (os.path.join(HERE, "..", "..", "tools"), os.path.join(HERE, "..", "core"), HERE):
        sys.path.insert(0, os.path.abspath(p))
    import ds_look_shots as look
    import p90_heroes
    from wp.app.session import Session
    from wp.storage import character_io as cio
    from wp.ui.window import MainWindow
    from PySide6.QtWidgets import QApplication
    app = QApplication.instance() or QApplication([])     # noqa: F841
    bad = 0
    with tempfile.TemporaryDirectory() as d:
        s = Session(os.path.join(d, "characters"), os.path.join(d, "settings"))
        os.makedirs(s.characters_dir, exist_ok=True)
        win = MainWindow(s, quiet=True, system_dark=True)
        win.set_setting("language", "ru")
        for h in p90_heroes.HEROES:
            cio.save(p90_heroes.build(h), os.path.join(s.characters_dir, h + ".json"))
        for w, high in SIZES:
            to = int(w / float(factor)), int(high / float(factor))
            win.resize(*to)
            win.show()
            for h in p90_heroes.HEROES:
                win.files.open_name(h)
                tabs = win.blocks["tabs"]
                for t in tabs.tabs:
                    tabs.select(t)
                    look.settle()
                    got = {k: v for k, v in look.problems(win).items() if v}
                    if got or (win.width(), win.height()) != to:
                        bad += 1
                        print("%s %dx%d (%dx%d, got %dx%d) %s %s: %s" % (factor, w, high, *to, win.width(), win.height(), h, t, ascii(got)[:400]))
    print("factor %s: found %d" % (factor, bad))
    sys.stdout.flush()
    os._exit(1 if bad else 0)


if __name__ == "__main__":
    if len(sys.argv) > 1:
        one(sys.argv[1])
    code = 0
    for f in FACTORS:
        code |= subprocess.run([sys.executable, os.path.abspath(__file__), f], env=dict(os.environ, QT_SCALE_FACTOR=f, QT_QPA_PLATFORM="offscreen")).returncode
    sys.exit(code)
