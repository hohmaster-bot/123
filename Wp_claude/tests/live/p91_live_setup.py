"""Package 91: the data folder of the walk with the real mouse. Two heroes: a Volshebnik of level 3 (Ray of Frost, Magic Missile,
Cure Light Wounds, the things of point 5) and a Mekhanik whose fuel is spent, with Alpha and an elemental.
Run: python Wp_claude/tests/live/p91_live_setup.py <empty folder> [hero]   then   python run_wp.py --data <folder>"""
import os
import sys
from dataclasses import replace

HERE = os.path.dirname(os.path.abspath(__file__))
for p in (HERE, os.path.join(HERE, "..", "core"), os.path.join(HERE, "..", "model")):
    sys.path.insert(0, os.path.abspath(p))


def heroes():
    import class_kit as k
    from wp.app import ui_data
    from wp.catalog import store
    from wp.commands import dispatch
    from wp.core.damage import Pool

    def spells(ch, *ids):
        rows = {e["id"]: e for e in store.load_shipped("spells").entries}
        for i in ids:
            ch = dispatch(ch, "learn_spell", **ui_data.spell_params(rows[i])).state if hasattr(ui_data, "spell_params") else \
                dispatch(ch, "catalog_add", kind="spells", entry=rows[i]).state
        return ch
    mage = k.taken(k.packed(k.hero(die=6, stats={"int": 16, "con": 14, "dex": 12}), "volshebnik_1"), "volsh_bond_jewelry_1",
                   "volsh_bond_book_3", "volsh_prof_science")
    mage = spells(replace(mage, name="Mage", level=3), "ray_of_frost", "magic_missile", "cure_light_wounds", "fireball")
    mage = replace(mage, mana_enabled=True, mana=Pool(12, 12))
    mek = k.packed(k.hero(die=6, stats={"int": 16, "dex": 14}), "mekhanik_1")
    mek = replace(k.taken(mek, "mekh_alpha"), name="Mek", level=3)
    mek = dispatch(mek, "create_creature", fields=dict(k.ABILITIES["mekh_alpha"]["creatures"][0])).state
    rows = {e["id"]: e for e in store.load_shipped("summon_templates").entries}
    mek = dispatch(mek, "summon_from_template", entry=rows["sample_elemental"]).state
    mek = replace(mek, pools=tuple(replace(p, current=0) if p.pid == "mekh_fuel" else p for p in mek.pools))
    return {"mage": mage, "mek": mek}


def main(folder, hero="mage"):
    from wp.app.session import Session
    from wp.storage import character_io as cio
    s = Session(os.path.join(folder, "characters"), os.path.join(folder, "settings"))
    os.makedirs(s.characters_dir, exist_ok=True)
    for name, ch in heroes().items():
        cio.save(ch, os.path.join(s.characters_dir, name + ".json"))
    for key, value in (("last_character", hero), ("language", "ru"), ("roll_damage_way", "apart")):
        assert s.settings("settings_set", key=key, value=value).ok, key


if __name__ == "__main__":
    main(*sys.argv[1:3])
