"""Package 62 (owner 2026-12-14, Q440 d): ability damage / drain in PLAY, outside the editor mode. No Qt here.

The HP button "Take damage" offers, after the damage types, two groups: "ability damage: <ability>" and "drain:
<ability>". Choosing one sends the amount as POINTS to that ability through the same command as the sheet editor
(edit_ability: damage += n or permanent += n), so the package 61 balance loss (2 x damage, 3 x drain) happens and
nothing goes to HP. Restoring: "restore" lowers the damage (the short rest option "1 stat - 1 BP" and the long rest
do it too); "undrain" lowers the drain (narrative means only: no rest touches the drain, RULES/stats.md).

choice_id(kind, ability) / parse(choice) -> the combo value "ability_damage:str" and back.
params(ch, ability, points, kind, note) -> the edit_ability parameters.
hit_text(tr, info) -> "Uron Sile 2: Sila 14/16, balans -4" from the command info (also the journal line).
stats_line(tr, table) -> [(ability, "Sil 11", mark)] in the owner order (Sil, Lov, Vyn, Int, Mud, Khar).
"""
from wp.model.character import ABILITIES

DAMAGE, DRAIN, RESTORE, UNDRAIN = "damage", "drain", "restore", "undrain"
PREFIX = {DAMAGE: "ability_damage:", DRAIN: "ability_drain:"}


def choice_id(kind, ability):
    return PREFIX[kind] + ability


def choices(tr):
    """(value, label) of the two ability groups of the damage type list."""
    return [(choice_id(k, a), tr("ability_hit.group." + k, stat=tr("stat." + a))) for k in (DAMAGE, DRAIN)
            for a in ABILITIES]


def parse(choice):
    """(kind, ability) of a combo value, or None for a plain damage type."""
    for kind, pre in PREFIX.items():
        if str(choice or "").startswith(pre) and choice[len(pre):] in ABILITIES:
            return kind, choice[len(pre):]
    return None


def params(ch, ability, points, kind, note=""):
    ab = ch.ability(ability)
    n = max(0, int(points))
    if kind == DAMAGE:
        return {"name": ability, "damage": ab.damage + n, "note": str(note or "")}
    if kind == DRAIN:
        return {"name": ability, "permanent": ab.permanent + n, "note": str(note or "")}
    if kind == RESTORE:
        return {"name": ability, "damage": max(0, ab.damage - n)}
    return {"name": ability, "permanent": max(0, ab.permanent - n)}


def hit_text(tr, info):
    """The message / journal text of one ability change ("" when the info is no ability hit)."""
    info = dict(info or {})
    hit, a = info.get("hit"), info.get("ability")
    if hit not in (DAMAGE, DRAIN, RESTORE, UNDRAIN) or a not in ABILITIES:
        return ""
    text = tr("ability_hit.done." + hit, dat=tr("stat_dat." + a), gen=tr("stat_gen." + a), stat=tr("stat." + a),
              n=int(info.get("points", 0)), cur=int(info.get("current", 0)), max=int(info.get("max", 0)))
    lost = int(info.get("balance_lost", 0) or 0)
    text += tr("ability_hit.balance", n=lost) if lost else ""
    over = int(info.get("trauma_added", 0) or 0)     # package 63 (Q440 changed): the overflow -> OT and pain
    return text + (tr("ability_hit.overflow", n=over, pain=int(info.get("pain_added", 0) or 0)) if over else "")


def stats_line(tr, table):
    return [(a, tr("stat_short." + a) + " " + str(int(table[a]["current"])), table[a].get("mark", ""))
            for a in ABILITIES if a in table]


def parts_text(tr, row):
    """The marks of one ability in words: "uron -1, istoshchenie -1" ("" when none)."""
    out = []
    if row.get("damage"):
        out.append(tr("ability_hit.mark.damage", n=int(row["damage"])))
    if row.get("drain"):
        out.append(tr("ability_hit.mark.drain", n=int(row["drain"])))
    return ", ".join(out)


def when_text(at):
    """A Session stamp "20261214-130724-991" (wp/app/files.stamp) as "14.12.2026 13:07"; anything else as it is."""
    import time
    t = str(at or "")
    p = t.split("-")
    try:
        return time.strftime(WHEN_FORMAT, time.strptime(p[0] + p[1], STAMP_FORMAT)) if len(p) > 1 else t
    except ValueError:
        return t


STAMP_FORMAT = "%Y%m%d%H%M%S"           # the date and clock parts of files.stamp
WHEN_FORMAT = "%d.%m.%Y %H:%M"          # how the player reads it
