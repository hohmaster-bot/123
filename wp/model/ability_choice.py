"""Effects on a target the player chooses (package 48, Q354 was a bug: RULES/classes.md "Kompetenciya famil'yara").

A catalog ability may say what the player chooses for it (entry field "choice": "skill"); its effects name the chosen
target with the placeholder "@choice" (e.g. target "skill:@choice"). The feat stores the kind (Feat.choice_kind) and
the player's pick (Feat.choice, a skill name of the character) as base data; the target is put together on read:
- effects(f): the feat's effects with "@choice" replaced by the pick; while nothing is chosen the placeholder effects
  count for nothing (they are left out);
- missing(ch): ((feat id, kind), ...) of the abilities whose choice is still empty (the class view warns
  "choice_needed"; the app warns, never blocks).
The command set_ability_choice(fid, value) stores the pick (wp/commands/class_cmds.py).
"""
from dataclasses import replace

PLACEHOLDER = "@choice"
KINDS = ("skill",)


def effects(f):
    out = []
    for e in f.effects:
        if PLACEHOLDER not in e.target:
            out.append(e)
        elif f.choice:
            out.append(replace(e, target=e.target.replace(PLACEHOLDER, f.choice)))
    return tuple(out)


def missing(ch):
    return tuple((f.fid, f.choice_kind) for f in ch.feats if f.choice_kind and not f.choice)
