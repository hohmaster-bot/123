"""An effect in words (package 69 A: the item tabs show readable names, never "stat:str +2"): "<target> <value>
(<type>)". The target: effect_target.<id> of the locale, else number.<id> / stat.<id>; a prefix target
("stat:str", "skill:climb", "resist:fire", "save:fort", "pool_max:ki", "const:<id>") by the name of its tail: the
ability, the skill, the damage type, the resource of the character, the rule label."""
TAIL = {"stat": ("stat.",), "check": ("stat.",), "skill": ("skill.",), "resist": ("damage.",), "absorber": ("resource.",),
        "percent": ("damage.",), "damage_part": ("damage.",), "save": ("number.",), "const": ("rules.",), "move": ("move.", "settings.move.", "param."),
        "maneuver": ("std.maneuver.",)}
WHOLE = ("effect_target.", "number.", "number.sheet:", "param.", "resource.")


def _first(tr, keys):
    for k in keys:
        text = tr(k)
        if text != k:
            return text
    return None


def target(tr, ch, name):
    """The target in words; an unknown one stays as written (a player's own formula target)."""
    name = str(name)
    head, sep, tail = name.partition(":")
    if not sep:
        return _first(tr, [p + name for p in WHOLE]) or name
    if head in ("pool_max", "absorber") and ch is not None:
        shown = next((p.name for p in ch.pools if p.pid == tail.split(":")[-1]), None)
    elif head == "skill" and ch is not None:
        shown = next((_first(tr, ["skill." + s.name]) or s.name for s in ch.skills if s.name == tail), None)
    else:
        shown = None
    shown = shown or _first(tr, [p + tail for p in TAIL.get(head, ())]) or tail
    if head in ("stat", "const", "skill") or head == "save" and shown != tail:
        return shown
    return "%s: %s" % (_first(tr, ["effect_target." + head]) or head, shown)


SAID = ("size", "stat_max", "load_light", "load_most", "sleep", "damage_mark", "activation_consumable_free", "free_charge",
        "half_damage", "shield_off", "crit_double", "cmd_shield")


def _named(ch, fid):
    from wp.model import mastery as mst
    found = next((f.title or f.fid for f in (ch.feats if ch is not None else ()) if f.fid == fid), "")
    return found or (mst.stored_title(ch, fid) if ch is not None else "") or fid       # queue task 65: a weapon group too


def _formula(tr, v):
    """A formula of the entry in words (package 87B): "stacks" is no word of the screen."""
    return str(v).replace("stacks", tr("effect.stacks")).replace("events", tr("effect.events"))


def _number(tr, v):
    """A growing number in words (package 99): "from level 5 +2", "+1 for every 4 BAB"; another formula as before."""
    from wp.app import grow_words as gw
    text = str(v)
    return gw.words(tr, text) if gw.read(text) and ("at(" in text or "/" in text) else value(_formula(tr, v))


def value(v):
    v = str(v)
    return v.replace("-", "\u2212", 1) if v.startswith("-") else v if v.startswith("+") else "+" + v


def effect(tr, ch, e):
    if e.note == "replace":            # package 74: the effect says what the number is
        return "%s = %s" % (target(tr, ch, e.target), e.value)
    head, _sep, tail = str(e.target).partition(":")
    if head in SAID:                   # package 87C: what these say is no bonus
        return tr("effect.said." + head, stat=_first(tr, ["stat." + tail]) or tail, n=e.value,
                  size=_first(tr, ["choice.size." + e.note]) or e.note, name=_named(ch, e.note or tail))
    kind = _first(tr, ["btype." + e.btype]) if e.btype not in ("", "flat") else None
    num = (" ".join([value(e.dice)] + [value(_formula(tr, e.value))] * bool(e.value)) if e.dice else   # package 73: "+1d6 +2"
           _number(tr, e.value)) if not e.stat_mod else "+" + tr("effect_target.stat_mod", stat=tr("stat." + e.stat_mod))
    tail = [x for x in (kind, e.dice, e.note) if x and (x != e.dice or e.stat_mod)]
    return "%s %s%s" % (target(tr, ch, e.target), num, " (%s)" % ", ".join(tail) if tail else "")


def acting(tr, ch, it):
    """The effects of the acting tab of an item, in words."""
    return [effect(tr, ch, e) for e in (it.effects_on if it.activated else it.effects_off)]
