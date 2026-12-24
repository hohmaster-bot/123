"""Package 87A: the data folder of the live check and the places of the wheel of the attacks (json) for p87_live.ps1.
Run: python Wp_claude/tests/live/p87_live_setup.py <empty folder>. Two blades, two techniques, an add-on after one movement."""
import json
import os
import sys
from dataclasses import replace

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "ui"))
from _p87_kit import fighter  # noqa: E402

from wp.app import strike_wheel as sw  # noqa: E402
from wp.app.session import Session  # noqa: E402
from wp.core.effects import Status  # noqa: E402
from wp.i18n import i18n  # noqa: E402


def main(folder):
    s, _w, _one, _two = fighter("live", techniques=2, tail=False, fight=False)
    boost = Status("Scout", sid="scout", active=False, strike={"dice": "1d8", "condition": "moved_ge:1"})
    ch = replace(s.character, statuses=s.character.statuses + (boost,))
    out = Session(os.path.join(folder, "characters"), os.path.join(folder, "settings"))
    out.new("Live", ch)
    out.save()
    assert out.settings("settings_set", key="last_character", value="Live").ok
    out.dispatch("start_combat")
    found = sw.kinds(out, lambda k, **p: i18n.t(k, "ru", **p))
    disc, places = sw.Disc(1.0, len(found)), {}
    for i, kind in enumerate(found):
        places["kind%d" % i] = sw.polar((disc.mid + disc.kinds) / 2, i * disc.step)
        for k, weapon in enumerate(kind.weapons):
            span = sw.row(disc, i, len(kind.weapons))[k]
            x, y, wide, _high = sw.box(disc, span)
            places["kind%d.%s" % (i, weapon.name)] = (x + wide / 2, y + sw.NAME_H / 2)
            for part, at in sw.circles(disc, span, weapon).items():
                places["kind%d.%s.%s" % (i, weapon.name, part)] = at
    side = disc.circle + sw.GAP / 2
    places.update({"mid." + sw.HIT: (-side, 0), "mid." + sw.HURT: (side, 0), "mid.boost": (0, disc.circle), "mid": (0, disc.mid - 4)})
    with open(os.path.join(folder, "wheel.json"), "w", encoding="utf-8") as f:
        json.dump({k: [round(a) for a in v] for k, v in places.items()}, f, indent=1)
    print([(k.name, [w.name for w in k.weapons]) for k in found], sorted(places))


if __name__ == "__main__":
    main(sys.argv[1])
