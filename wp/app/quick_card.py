"""The small card of a quick cell that holds a throw (package 94 C9), without Qt: an attack, a technique, a maneuver everybody has.
of(session, tr, cell, key) -> small_card.Card or None: any other cell keeps its words."""
from wp.app import number_cards as nc
from wp.app import quick_cells as qc
from wp.app import quick_more as qm
from wp.app import special_rows as sr
from wp.app import standard_rows as sdr

PLAIN = ("none", "cmb")                # a technique without a throw of an attack


def _find(rows, cell):
    return next((r for r in rows if r["id"] == cell["id"]), None)


def _card(session, tr, cell):
    kind = cell["kind"]
    if kind == qc.ATTACK:
        r = _find(qm.attacks(session), cell)
        return None if r is None else nc.whole(tr, session, r)
    if kind == qc.STANDARD:
        r = _find(sdr.rows(session, tr), cell)
        return None if r is None else nc.standard(tr, r)
    if kind == qc.MANEUVER:
        r = _find(qm.maneuvers(session), cell)
        if r is None or not r["rows"] or r["roll"] in PLAIN:
            return None
        card = nc.whole(tr, session, r["rows"][0], r["id"], hurts=r["damage_mode"] != "none")
        words = "; ".join(x for x in (sr.price_text(tr, r), sr.save_text(tr, r), r["text"], r["text_hit"]) if x)
        return card._replace(notes=card.notes + nc.note(words))
    return None


def of(session, tr, cell, key=""):
    card = _card(session, tr, cell) if cell else None
    return card if card is None or not key else card._replace(notes=card.notes + (tr("quick.tip_key", keys=key),))
