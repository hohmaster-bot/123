"""Package 93 A6.2: three heroes from nothing with the REAL mouse: a Rejndzher of Ranniag to level 4, a Skaut of Ranniag to level 3, a
Mekhanik of Classic to level 3 (creation, combat of three rounds, both rests, levels, the shop, cells, wheels, Lite, undo). Prints
the numbers of every level; they are counted apart in PACKAGE93_REPORT.md.
Run (nobody touches the mouse): python Wp_claude/tests/live/p93_three.py [hero ...] [--quiet]. ASCII only."""
import p92_mouse as live
import p92_five as five
import p93_ranger as ranger

from wp.app import ui_data

HEROES = (
    dict(name="Ranger4", rules="ranniag", cls="reindzher", family=None, order=None, weapon="rn_longbow", levels=(2, 3, 4)),
    dict(name="Skaut3", rules="ranniag", cls="skaut", family=None, order=None, weapon="rn_longsword", levels=(2, 3)),
    dict(name="Mechanic3", rules="classic", cls="mekhanik", family=None, order=None, weapon="dagger", levels=(2, 3)),
)
climb = five.level_up


def level_up(p, h, level):
    """The button of the level, then the pack of the class level from the catalog, if there is one the level did not bring."""
    climb(p, h, level)
    pid = "%s_%d" % (h["cls"], level)
    entry = ui_data.catalog_entry(p.session, "packs", pid)
    have = {f.fid.split("@")[0] for f in p.session.character.feats}
    if entry and not {x.partition(":")[2] for x in entry["entries"]} <= have:
        ranger.rules(p, pid, "packs")
    print("     ", level, "abilities", sorted(f.fid for f in p.session.character.feats if f.source.startswith("class:")))


if __name__ == "__main__":
    names = [a for a in live.sys.argv[1:] if not a.startswith("--")]
    five.level_up = level_up
    five.HEROES = tuple(h for h in HEROES if not names or h["name"] in names)
    if "--quiet" in live.sys.argv:         # the same presses without the real mouse
        live.click, live.key = five.QTest.mouseClick, five.QTest.keyClick
        five.main()
    live.main([])
