"""Package 87D: the data folder of the walk with the real mouse: a hero of Godbound with money and training, no group yet.
Run: python Wp_claude/tests/live/p87d_live_setup.py <empty folder>   then   python run_wp.py --data <folder>"""
import os
import sys
from dataclasses import replace

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
sys.path.insert(0, ROOT)


def main(folder):
    from wp.app.session import Session
    from wp.storage import character_io as cio
    s = Session(os.path.join(folder, "characters"), os.path.join(folder, "settings"))
    os.makedirs(s.characters_dir, exist_ok=True)
    s.new("Archer")
    ch = s.character
    ch = replace(ch, mechanics=replace(ch.mechanics, mid="godbound"), training=20000, level=5, balance_bonus=40,
                 abilities=dict(ch.abilities, str=replace(ch.abilities["str"], base=16), dex=replace(ch.abilities["dex"], base=16)))
    cio.save(ch, os.path.join(s.characters_dir, "archer.json"))
    for key, value in (("last_character", "archer"), ("language", "ru"), ("roll_damage_way", "apart")):
        assert s.settings("settings_set", key=key, value=value).ok, key


if __name__ == "__main__":
    main(sys.argv[1])
