"""A throw of an ability or a spell as an attack row (package 87A2; model/throws.py), Qt-free: the same dict as a weapon
(app/attack_rows.py), so the text of the roll, "Damage" as a throw of its own, the crit and the switches of the damage work
with it without a word of their own. More keys: "hit" (the way of hitting, "" = no roll), "said" (words after the damage)."""
from wp.app import roll_lines as rls
from wp.app import spell_throws as spt
from wp.model import actives as ac
from wp.model import attack_view as av
from wp.model import class_view
from wp.model import throws as th

SAVES = ("fort", "ref", "will")
OWN_CASES = ("", "living", "self")     # package 95R: a healing of these cases may be the hero's own (roll_read.py)
OPTION = "@option"                     # the words of the chosen option stand here
HITS = th.HITS


def active(session, fid, aid):
    return ac.find(session.character, fid, aid)


def _row(ch, name, hit, parts, said, maxed=False, counts=None, hurts=True):
    """parts: ((dice, flat, type), ...): the first one is the damage of the throw, the others stand beside it; hurts =
    a damage roll (a healing takes no pain and no morale, package 91)."""
    total, hit_lines = th.to_hit(ch, hit, counts) if hit else (0, ())
    dice, flat, dtype = parts[0] if parts else ("", 0, "")
    flat, lines = th.damage(ch, flat, dice if hurts else "")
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
    row = _row(ch, f.title or f.fid, str(t.get("hit", "")), th.of_active(ch, a, choice, asked), said, counts=a.counts_attack)
    return row if save is None else dict(row, save_said=said[-1], under=rls.dc_line(tr, save[1], t.get("save", "")))


def of_thing(tr, ch, it):
    """[a row for every throw of a thing] (package 91): its own ones, then what its use gives by dice ("1d8+2 HP")."""
    from wp.core import dice as dc
    out = []
    for group in spt.groups(ch, it.throws):
        parts = tuple(("%dd%d" % (p["dice_count"], int(p["die_size"])) if p["dice_count"] else "", p["flat"],
                       p["damage_type"]) for p in group)
        row = _row(ch, it.name, "", parts, [spt.case_words(tr, group)], hurts=spt.what(group) in spt.HURTS)
        out += [dict(row, word=spt.word(tr, group) if spt.what(group) else "", apart=True)] * spt.times(group)
    for o in it.on_use:
        if o.resource == "hp" and dc.valid(o.dice):
            d = dc.parse(o.dice)
            row = _row(ch, it.name, "", (("%dd%d" % (d.count, d.size), d.bonus, ""),), [], hurts=False)
            out.append(dict(row, word=tr("spell_what.heal"), apart=True))
    return out


def active_ticks(ch):
    """((fid, aid, the active, the feat), ...) of what can be ticked for the next cast."""
    from wp.model import stance_view as stv
    return tuple((f.fid, a.aid, a, f) for f in ch.feats for a in f.actives if a.at_cast and not a.at_cast.get("always") and stv.reached(ch, f))


def keeps(ch, ticks):
    """Does a tick put the spell into a thing (package 91)?"""
    return any(a is not None and bool(a.at_cast.get("store")) for a in (ac.find(ch, fid, aid)[1] for fid, aid in ticks or ()))


def ticks_of(session):
    """What is ticked now and still on the sheet."""
    have = {(fid, aid) for fid, aid, _a, _f in active_ticks(session.character)}
    return tuple(t for t in getattr(session, "cast_ticks", ()) if t in have)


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


def notes(ch, ticks, circle=0):
    """The words of the ticks and of what goes with every cast ("always", package 91); {circle}, {circle2} = the circle of
    the spell, twice the circle."""
    from wp.model import stance_view as stv
    found = [ac.find(ch, fid, aid)[1] for fid, aid in ticks or ()]
    found += [a for f in ch.feats for a in f.actives if a.at_cast.get("always") and stv.reached(ch, f)] if circle else []
    return tuple(str(a.at_cast["note"]).replace("{circle}", str(circle)).replace("{circle2}", str(int(circle) + int(circle)))
                 for a in found if a is not None and a.at_cast.get("note"))


def of_spell(tr, ch, spell, ticks=(), metamagic="", case=0):
    """The row of a cast; None = the spell neither hits nor has a damage. case (package 91) = which of its throws
    (app/spell_throws.py). More keys: "word" (what is thrown, "" = damage), "times" (rays, missiles), "at_once" (it
    follows the cast), "apart" (no weapon attack: no switch of the damage works with it)."""
    f = next((x for x in ch.feats if x.fid == metamagic), None) if metamagic else None
    groups = spt.groups(ch, spell)
    found = groups[case] if case < len(groups) else ()
    hit = _hit(ch, spell, ticks)
    if not hit and not found:
        return None
    parts = tuple(("%dd%d" % (p["dice_count"], int(p["die_size"])) if p["dice_count"] else "", p["flat"],
                   p["damage_type"]) for p in found)
    hurts = not found or spt.what(found) in spt.HURTS
    meta = f.metamagic if f is not None else None
    changed = meta is not None and meta.damage_percent != type(meta)().damage_percent
    said = [spt.case_words(tr, found)] if found else []
    said += [tr("throw.percent", n=meta.damage_percent)] if changed and found else []
    said += [tr("spell_card.save", v=spell.save)] if spell.save and found else []
    row = _row(ch, spell.name, hit, parts, said + list(notes(ch, ticks, spell.circle)), bool(meta is not None and meta.damage_max),
               spell.counts_attack, hurts)
    row.update(gives=(spt.what(found), spt.case(found)) if found and spt.case(found) in OWN_CASES else ("", ""), word=spt.word(tr, found) if found and spt.what(found) else "", times=spt.times(found) if found else 1,
               at_once=bool(found) and spt.at_once(found), apart=not hit or not hurts)
    dc = sum(int(a.at_cast.get("dc") or 0) for a in (ac.find(ch, fid, aid)[1] for fid, aid in ticks or ()) if a is not None)
    row.update(under=rls.spell_line(tr, ch, spell, dc), save_said=tr("spell_card.save", v=spell.save))
    more = class_view.spell_hit(ch) if hit else ()           # package 90: the passion of the pyromancy
    return dict(row, to_hit=row["to_hit"] + sum(n for _x, n in more),
                hit_lines=tuple(row["hit_lines"]) + tuple(("bonuses", n, (name,)) for name, n in more)) if more else row

