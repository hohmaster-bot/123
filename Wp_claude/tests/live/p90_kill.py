"""Package 90, point 3: the program is killed WHILE it saves, many times, at a random moment. The character and the settings must be
whole after each time and open again. Only in a temporary folder. Run: python Wp_claude/tests/live/p90_kill.py [--times 40] [--seed 1]"""
import argparse
import os
import random
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.abspath(os.path.join(HERE, "..", "..", "..")))
READY = "ready"


def child(folder):
    from wp.app.session import Session
    s = Session(os.path.join(folder, "characters"), os.path.join(folder, "settings"))
    s.open("witch")
    print(READY, flush=True)
    n = 0
    while True:
        n += 1
        s.dispatch("set_character_name", name="Name %d" % n)
        s.save()
        s.settings("set_setting", key="ui_scale", value=(1.0, 1.1)[n % 2])


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--times", type=int, default=40)
    a.add_argument("--seed", type=int, default=1)
    a.add_argument("--child", default="")
    a = a.parse_args()
    if a.child:
        return child(a.child)
    import p90_heroes
    from wp.app.session import Session
    dice, bad, names = random.Random(a.seed), [], set()
    with tempfile.TemporaryDirectory() as d:
        p90_heroes.write(d)
        for i in range(a.times):
            p = subprocess.Popen([sys.executable, os.path.abspath(__file__), "--child", d], stdout=subprocess.PIPE, text=True)
            p.stdout.readline()
            time.sleep(dice.random() * 0.4)
            p.kill()
            p.wait()
            try:
                s = Session(os.path.join(d, "characters"), os.path.join(d, "settings"))
                s.open("witch")
                names.add(s.character.name)
                if not s.character.feats or s.setting("ui_scale") not in (1.0, 1.1):
                    bad.append((i, "something is lost"))
            except Exception as e:      # noqa: BLE001 - the finding
                bad.append((i, repr(e)[:200]))
        left = [n for _r, _d, fs in os.walk(d) for n in fs if n.endswith(".tmp")]
    print("killed %d times, seed %d: broken %s, different names kept %d, temporary files left %d" % (a.times, a.seed, bad, len(names), len(left)))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
