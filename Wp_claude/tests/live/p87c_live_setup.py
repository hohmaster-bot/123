"""Package 87C: the data folder of the walk with the real mouse: a Tilahun, knight of the Vindicators, Mekhanik (axes), and an
Alazar (swords). Both are built by the draft of the creation window.
Run: python Wp_claude/tests/live/p87c_live_setup.py <empty folder> [til|ala]   then   python run_wp.py --data <folder>"""
import os
import shutil
import sys
from dataclasses import replace

HERE = os.path.dirname(os.path.abspath(__file__))
for p in (HERE, os.path.join(HERE, "..", "core"), os.path.join(HERE, "..", "model")):
    sys.path.insert(0, os.path.abspath(p))


def main(folder, hero="til"):
    import test_p87c_templates as t

    from wp.app import creation as cr
    from wp.app.session import Session
    from wp.storage import character_io as cio
    s = Session(os.path.join(folder, "characters"), os.path.join(folder, "settings"))
    os.makedirs(s.characters_dir, exist_ok=True)
    os.makedirs(os.path.join(s.user_dir, "catalogs"), exist_ok=True)
    shutil.copy(os.path.join(t.USER, "catalogs", "weapon_groups.json"), os.path.join(s.user_dir, "catalogs", "weapon_groups.json"))
    a = t.draft("tilahun", "full", "vindicators", "knight", [("vindicators", "group", "axes")])
    a.set_class("mekhanik")
    b = t.draft("alazar", "full", picks=[("alazar", "group", "swords")])
    for name, d in (("til", a), ("ala", b)):
        ch = replace(cr.finished(t.play(d).character, "", "", ""), spirit_current=20)
        cio.save(replace(ch, name=name.capitalize()), os.path.join(s.characters_dir, name + ".json"))
    for key, value in (("last_character", hero), ("language", "ru"), ("roll_damage_way", "apart")):
        assert s.settings("settings_set", key=key, value=value).ok, key


if __name__ == "__main__":
    main(*sys.argv[1:3])
