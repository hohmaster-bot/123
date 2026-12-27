"""The words of the lines of an attack number (package 58; here since package 79b: the hover and the copied roll say
the same words), without Qt."""
FIXED = {"bab": "attack.line.bab", "size": "attack.line.size", "qualification": "attack.line.qualification",
         "bow_strength": "attack.line.bow_strength", "weak_str": "attack.line.weak_str",
         "pain": "attack.line.pain", "iterative": "attack.line.iterative",
         "two-weapon": "attack.line.twf",
         "special": "attack.line.special", "special_extra": "attack.line.special_extra",
         "way_aimed": "way.aimed",
         "pain: race bonus": "attack.line.pain_race", "damage stat: none": "attack.line.no_stat"}


def _or(tr, key, fallback):
    text = tr(key)
    return fallback if text == key else text


def line_label(tr, label):
    """A line label of attack_view as Russian words: "stat:str" -> Sila, "str:one" -> Sila (odna ruka), a bonus type
    -> its name."""
    if label in FIXED:
        return tr(FIXED[label])
    head, sep, tail = label.partition(":")
    if sep and head == "stat":
        return tr("stat." + tail)
    if sep:
        return tr("attack.line.stat_part", stat=tr("stat." + head), how=_or(tr, "attack.grip." + tail, tail))
    return _or(tr, "btype." + label, label)
