"""How a status ends: ONE field (package 72 D, owner 2026-12-17; RULES/buffs.md "When a status ends"). Qt-free.

The field holds either a number of rounds or one picked end: by hand (the default), the end of combat, the short rest,
the long rest. The record keeps two fields (duration, full_ticks); this module is the translation both ways:
- text_of(duration, full_ticks) -> the value the field shows: "5" or the id of an end;
- parse(raw) -> (duration, full_ticks); "" = by hand; a number below 1 or any other text raises EndError;
- picks(duration, full_ticks) -> the ends to choose from: PICKED, and the present value when it is an older kind the
  field does not offer (an instant status, "N rounds asked when it starts"), so that opening and saving changes nothing.
entry_text(entry) -> (i18n key, values): the end of a container entry in words; "statuses.off" for an inactive one.
nominal_tip(tr, entry): the hover line of a long spell status (package 58).
"""
from wp.core import effects as ef

BY_HAND, TICKS = ef.INFINITE, ef.TICKS
PICKED = ef.PICKED_ENDS
KEY = "status_end."                    # the i18n prefix of the ends


class EndError(ValueError):
    def __init__(self, raw):
        super().__init__("not a number of rounds and not an end: %r" % (raw,))
        self.raw = raw


def text_of(duration, full_ticks=0):
    if duration == TICKS and int(full_ticks or 0) > 0:
        return str(int(full_ticks))
    return duration or BY_HAND


def picks(duration=BY_HAND, full_ticks=0):
    now = text_of(duration, full_ticks)
    return PICKED if now in PICKED or now.isdigit() else PICKED + (now,)


def parse(raw):
    raw = str(raw if raw is not None else "").strip()
    if not raw:
        return BY_HAND, 0
    if raw in PICKED or raw in (TICKS, ef.INSTANT):
        return raw, 0
    if not raw.isdigit() or int(raw) < 1:
        raise EndError(raw)
    return TICKS, int(raw)


def params(raw):
    """The parameters of apply_status / spell_status for a field value: a number -> ticks, a picked end -> end."""
    duration, n = parse(raw)
    return {"ticks": n} if n else {"end": duration}


NL = "\n"                              # the line break of a hover text (package 58)
HAND_TEXT, NOMINAL_TEXT = "statuses.infinite", "statuses.nominal"
ROUNDS_TEXT, OFF_TEXT = "statuses.rounds", "statuses.off"
ATTACKS_TEXT = "statuses.attacks_left"
END_TEXTS = {ef.END_OF_COMBAT: "statuses.end_of_combat", ef.SHORT_REST: "statuses.short_rest",
             ef.LONG_REST: "statuses.long_rest"}


def entry_text(entry):
    rem = getattr(entry, "remaining", None)
    if not entry.active:
        return OFF_TEXT, ()
    kind = getattr(entry, "duration", None)
    if getattr(entry, "attacks", 0):                 # package 83 D5: "after N attacks"
        return ATTACKS_TEXT, (entry.attacks - entry.attacks_used,)
    if getattr(entry, "this_round", False):          # package 88: it goes at the next round, whatever else is written
        return "statuses.this_round", ()
    if kind == TICKS and isinstance(rem, int):
        return ROUNDS_TEXT, (rem,)
    if kind in END_TEXTS:
        return END_TEXTS[kind], ()
    if getattr(entry, "nominal_rounds", 0):          # package 58: a long spell status (more than 20 rounds)
        return NOMINAL_TEXT, ()
    return HAND_TEXT, ()


def nominal_tip(tr, entry):
    """Package 58 (owner 2026-12-09): "dlitel'nost': <the original text> (uslovno beskonechno)"; "" if not one."""
    n = getattr(entry, "nominal_rounds", 0)
    if not n:
        return ""
    text = getattr(entry, "duration_text", "") or tr("statuses.nominal_rounds", n=n)
    return tr("statuses.nominal_tip", text=text, n=n)
