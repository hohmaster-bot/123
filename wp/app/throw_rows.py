"""A throw of an ability or a spell as an attack row (package 87A2; model/throws.py), Qt-free: the same dict as a weapon
(app/attack_rows.py), so the text of the roll, "Damage" as a throw of its own, the crit and the switches of the damage work
with it without a word of their own. More keys: "hit" (the way of hitting, "" = no roll), "said" (words after the damage)."""
from wp.app import spell_data as sd
from wp.model import actives as ac
from wp.model import attack_view as av
from wp.model import class_view
from wp.model import throws as th

SAVES = ("fort", "ref", "will")
OPTION = "@option"                     # the words of the chosen option stand here
HITS = th.HITS


def active(session, fid, aid):
    return ac.find(session.character, fid, aid)


def _row(ch, name, hit, parts, said, maxed=False, counts=None):
    """parts: ((dice, flat, type), ...): the first one is the damage of the throw, the others stand beside it."""
    total, hit_lines = th.to_hit(ch, hit, counts) if hit else (0, ())
    dice, flat, dtype = parts[0] if parts else ("", 0, "")
    flat, lines = th.damage(ch, flat, dice)
    return {"kind": "throw", "name": name, "type": th.kind(hit), "group": "", "wkind": "", "to_hit": total, "damage": flat,
            "dice": dice, "types": (dtype,) if dtype else (), "parts": tuple((d, f, t, "", "") for d, f, t in parts[1:]),
            "crit_range": int(av.wpn.D20), "crit_mult": int(av.DEFAULT_CRIT_MULT), "lucky": th.lucky(ch),
            "crit_hint": av.crit_hint(av.DEFAULT_CRIT_MULT), "hit_lines": hit_lines, "damage_lines": lines,
            "iterative": th.penalty(ch, hit, counts) if hit else 0,
            "maxed": maxed, "hit": hit, "said": tuple(x for x in said if x), "available": True}


def save_words(tr, save, dc=None):
    """Half of the damage at a save by the reflexes; the other saves are only named: the text says what they do."""
    words = tr("throw.save." + save) if save in SAVES else ""
    return words if dc is None else tr("throw.dc", save=words, dc=dc)


def of_active(tr, ch, f, a, choice="", asked=None):
    """The row of a press of an ability; None = it throws nothing."""
    t = a.throw
    save = th.save_of(ch, a)
    if not t.get("count") and not t.get("hit") and save is None:
        return None
    words = dict(a.options).get(choice, "")
    said = [str(t.get("note", "")).replace(OPTION, words), save_words(tr, t.get("save", ""), save[1] if save else None)]
    if t.get("range"):
        said.insert(0, tr("throw.range", n=t["range"]))
    return _row(ch, f.title or f.fid, str(t.get("hit", "")), th.of_active(ch, a, choice, asked), said,
                counts=a.counts_attack)


def active_ticks(ch):
    """((fid, aid, the active, the feat), ...) of what can be ticked for the next cast."""
    from wp.model import stance_view as stv
    return tuple((f.fid, a.aid, a, f) for f in ch.feats for a in f.actives if a.at_cast and stv.reached(ch, f))


def ticks_of(session):
    """What is ticked now and still on the sheet."""
    have = {(fid, aid) for fid, aid, _a, _f in active_ticks(session.character)}
    return tuple(t for t in session.cast_ticks if t in have)


def toggle(session, fid, aid):
    key = (fid, aid)
    session.cast_ticks = tuple(t for t in session.cast_ticks if t != key) if key in session.cast_ticks \
        else session.cast_ticks + (key,)
    return key in session.cast_ticks


def _hit(ch, spell, ticks):
    """The way of hitting of a spell, changed by a tick ("a ray by a touch from near")."""
    hit = spell.hit
    for fid, aid in ticks or ():
        _f, a = ac.find(ch, fid, aid)
        if a is not None and hit and a.at_cast.get("from") == hit:
            hit = str(a.at_cast["hit"])
    return hit


def notes(ch, ticks):
    """The words of the ticks."""
    found = [ac.find(ch, fid, aid)[1] for fid, aid in ticks or ()]
    return tuple(str(a.at_cast["note"]) for a in found if a is not None and a.at_cast.get("note"))


class _Now:
    """spell_data reads the character of a session; here it is the one of the moment of the cast."""

    def __init__(self, ch):
        self.character = ch


def of_spell(tr, ch, spell, ticks=(), metamagic=""):
    """The row of a cast; None = the spell neither hits nor has a damage."""
    f = next((x for x in ch.feats if x.fid == metamagic), None) if metamagic else None
    found = sd.damage(_Now(ch), spell)
    hit = _hit(ch, spell, ticks)
    if not hit and not found:
        return None
    parts = tuple(("%dd%d" % (n, die) if n else "", flat, dtype) for n, die, flat, dtype, *_more in found)
    meta = f.metamagic if f is not None else None
    changed = meta is not None and meta.damage_percent != type(meta)().damage_percent
    said = [tr("throw.percent", n=meta.damage_percent)] if changed and found else []
    said += [tr("spell_card.save", v=spell.save)] if spell.save and found else []
    row = _row(ch, spell.name, hit, parts, said + list(notes(ch, ticks)), bool(meta is not None and meta.damage_max),
               spell.counts_attack)
    more = class_view.spell_hit(ch) if hit else ()           # package 90: the passion of the pyromancy
    return dict(row, to_hit=row["to_hit"] + sum(n for _x, n in more),
                hit_lines=tuple(row["hit_lines"]) + tuple(("bonuses", n, (name,)) for name, n in more)) if more else row

