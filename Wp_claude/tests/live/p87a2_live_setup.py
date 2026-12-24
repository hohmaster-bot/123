"""Package 87A2: the data folder of the live check: the hero "Proba 87" (in Russian), an Otstupnik with a saw, the secrets
"Simplify", "Sonic strike", "Contact fight" and Shocking Grasp, in combat. Never the owner's folder.
Run: python Wp_claude/tests/live/p87a2_live_setup.py <empty folder>"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", ".."))
for p in ("ui", "core"):
    sys.path.insert(0, os.path.join(HERE, "..", p))
import class_kit as ck  # noqa: E402
import test_p87c as spells  # noqa: E402
from test_p79be import weapon  # noqa: E402

from wp.app.session import Session  # noqa: E402

NAME = "\u041f\u0440\u043e\u0431\u0430 87"


def main(folder):
    s, w = spells.hero("live87a2", "shocking_grasp", fight=False)
    weapon(s, w, "Saw", damage_medium="2d6")
    ch = ck.taken(s.character, "otst_simplify", "otst_sonic", "otst_contact")
    out = Session(os.path.join(folder, "characters"), os.path.join(folder, "settings"))
    out.new(NAME, ch)
    out.save()
    assert out.settings("settings_set", key="last_character", value=NAME).ok
    print(out.character.level, len(out.character.spells), len(out.character.items))


if __name__ == "__main__":
    main(sys.argv[1])
