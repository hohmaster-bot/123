"""Package 92: three more characters for the crash test, all of Godbound: a scout, a ranger with his wolf, a mechanic of the order of the
Pavians. build(id) -> the character (p90_heroes.build asks here first). ASCII only."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
for p in ("core", "model"):
    sys.path.insert(0, os.path.join(HERE, "..", p))
sys.path.insert(0, os.path.abspath(os.path.join(HERE, "..", "..", "..")))

HEROES = ("scout", "ranger", "order")
CLASSES = {"scout": "skaut", "ranger": "reindzher", "order": "mekhanik"}


def build(hid):
    import test_p88c as c
    from wp.catalog import store
    data = store.load_shipped("templates").entries
    tier = {e["id"]: e["tiers"][0]["id"] for e in data if e.get("tiers")}
    d = c.draft(CLASSES[hid], 6 if hid != "order" else 3, training=3000, scores=dict(str=16, dex=16, con=14, int=14))
    if hid == "scout":
        c.option(d, "class:skaut", "skaut_inst_hunt")
        c.option(d, "class:skaut", "skaut_inst_sprint")
        d.set_template("family", "gb_alazar", tier["gb_alazar"])
    elif hid == "ranger":
        c.prof(d)
        c.prof(d)
        d.set_template("family", "gb_tilahun", tier["gb_tilahun"])
        d.set_template("order", "gb_vindicators", tier["gb_vindicators"])
    else:
        c.prof(d)
        d.set_template("order", "gb_pavians", tier["gb_pavians"])
    s = c.played(d)
    steps = [("catalog_add", dict(kind="weapons", entry=next(e for e in store.load_shipped("weapons").entries if e["id"] == i)))
             for i in ("gb_battle_axe", "longbow", "dagger")]
    steps += [("catalog_add", dict(kind="armor_shields", entry=next(e for e in store.load_shipped("armor_shields").entries
                                                                    if e["id"] == "leather"))),
              ("add_experience", dict(amount=1500)), ("long_rest", {})]
    if hid == "ranger":
        wolf = next(e for e in store.load_shipped("summon_templates").entries if "wolf" in e["id"])
        steps += [("set_ability_choice", dict(fid="reind_foe", value="\u041d\u0435\u0436\u0438\u0442\u044c")),
                  ("summon_from_template", dict(entry=wolf, bond="reind_bond"))]
    for command, params in steps:
        r = s.dispatch(command, **params)
        assert r.ok, (hid, command, r.reason, r.params)
    return s.character
