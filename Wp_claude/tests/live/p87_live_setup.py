"""Package 87A, rewritten in 87B: the data folder of the live check and the places of the new wheel of the attacks (json)
for p87_live.ps1. Run: python Wp_claude/tests/live/p87_live_setup.py <empty folder>. A rapier in the right hand, a dagger in
the bag, two techniques, an add-on after one movement, three potions, in combat."""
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
from wp.model.character import Item  # noqa: E402

NAME = "Live"


def items():
    light = dict(kind="weapon", groups=("fencing",), hands=1, finesse=True, damage_medium="1d4")
    return (Item(iid="dagger", name="Dagger", **light),
            Item(iid="potion", name="Potion", consumable=True, quantity=3, text="Heals 1d8."))


def places_of(session):
    """{place: (x, y) from the middle}: cell<n>.<part>, ring<n>.<boost>.<part>, mid.<part>."""
    arms = sw.arms(session, lambda k, **p: i18n.t(k, "ru", **p))
    page = sw.pages(sw.cells(session, lambda k, **p: i18n.t(k, "ru", **p), arms[0]))[0]
    disc, out = sw.Disc(1.0, len(page)), {}
    for i, cell in enumerate(page):
        out["cell%d.%s" % (i, sw.BOTH)] = sw.polar((disc.mid + disc.big) / 2, i * disc.step)
        for part, (a, b) in sw.half_spans(disc, i, cell).items():
            out["cell%d.%s" % (i, part)] = sw.polar((disc.big + disc.ring) / 2, (a + b) / 2)
        for (k, part), (a, b) in zip(sw.ring_parts(cell), sw.ring_spans(disc, i, cell)):
            out["ring%d.%d.%s" % (i, k, part)] = sw.polar((disc.ring + disc.reach) / 2, (a + b) / 2)
    far = disc.mid * 0.6
    out.update({"mid." + sw.BOTH: (0, far), "mid." + sw.HIT: (-far / 2, -far / 2), "mid." + sw.HURT: (far / 2, -far / 2)})
    return out, [c.name for c in page], [a.name for a in arms]


def main(folder):
    s, _w, _one, _two = fighter("live", techniques=2, tail=False, fight=False)
    boost = Status("Scout", sid="scout", active=False, strike={"dice": "1d8", "condition": "moved_ge:1"})
    ch = replace(s.character, statuses=s.character.statuses + (boost,), items=s.character.items + items())
    out = Session(os.path.join(folder, "characters"), os.path.join(folder, "settings"))
    out.new(NAME, ch)
    out.save()
    assert out.settings("settings_set", key="last_character", value=NAME).ok
    from wp.app import quick_cells as qc                   # five cells for the random run (p87b_random.ps1)
    row = [("item", "saw"), ("item", "knife"), ("item", "dagger"), ("item", "potion"), ("attack", "weapon:saw")]
    for i, (kind, oid) in enumerate(row):
        assert out.keep_layout(qc.CLASSIC, {qc.LAYOUT: qc.full(out)},
                               {qc.LAYOUT: qc.with_cell(out, i, {"kind": kind, "id": oid, "name": oid})}).ok
    out.dispatch("start_combat")
    places, cells, arms = places_of(out)
    with open(os.path.join(folder, "wheel.json"), "w", encoding="utf-8") as f:
        json.dump({k: [round(a) for a in v] for k, v in places.items()}, f, indent=1)
    print("cells", cells, "arms", arms)


if __name__ == "__main__":
    main(sys.argv[1])
