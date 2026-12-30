"""Package 64 (owner 2026-12-15, Q448): the Journal tab line in the player's language, never the command id or raw
parameters ("Poluchen uron: 3 (ogon')" instead of "take_damage (amount=3)").

Every command has ONE i18n key journal.cmd.<command>: "<the command's name>: <details>" (the name is the part before
the first ":"; undo / redo name the command they undo by it). The details are placeholders {param} over the entry's
params and result (params first) and optional parts [ ... ] that are dropped when a value inside is empty (none,
"", 0, no, an empty list). Values are shown by name: a record id by the name the record had when the line was written
(LogEntry.names, wp/commands/journal.names_of), an id-like word by its i18n name (journal.value., the package 60
prefixes of i18n.shown, skill., rules. ...), yes / no by journal.yes / journal.no, a dict as "<field name> <value>"
(field names: journal.field., form.field., catalog.field., rules.). A command without its own text (there is none:
test_pkg64a checks every registered command) falls back to "<journal.cmd_other>: <values by name>", never English.
Tails added to any line: the state below 0 HP set by the command (package 64 P1), an ability hit in words (package 62).

text(entry, lang, ch) -> the line without the number; line(entry, lang, ch) -> "<seq>. <text>" (ch: the open character,
for the names of old lines); command_name(cmd, lang).
"""
import re

from wp.app import skill_rows
from wp.i18n import i18n

CMD = "journal.cmd."
OTHER = "journal.cmd_other"
UNDO = ("undo", "redo", "fight_cancel", "fight_return", "fight_rollback")
VALUE_PREFIXES = ("journal.value.",) + tuple(i18n.SHOWN_PREFIXES) + ("skill.", "damage_type.", "drive_type.", "btype.",
                                                                     "rules.", "tier.", "settings.", "std.maneuver.")
FIELD_PREFIXES = ("journal.field.", "form.field.", "catalog.field.", "rules.", "settings.")
_OPT = re.compile(r"\[([^\[\]]*)\]")
_PH = re.compile(r"\{([?!+]?)([a-z_0-9.]+)(?:@([a-z_]+))?\}")
_ID = re.compile(r"^[a-z][a-z0-9_.]*$")
_CLEAN = ((re.compile(r"\(\s*[,;]\s*"), "("), (re.compile(r"\s*\(\s*\)"), ""), (re.compile(r";\s*,\s*"), "; "),
          (re.compile(r"[:,;]\s*$"), ""), (re.compile(r"  +"), " "))
_TYPE_NAME = re.compile(r"^[A-Z][a-z]+(?:[A-Z][a-z]+)*$")   # a result value written as a type name before package 64
REST = "_rest"                         # placeholder: every param not named by the template ("<field> <value>, ...")
_HIDDEN = ("at", "source", "catalog", "swap", "asked")    # params never listed by {_rest} / the generic line


def _lookup(word, prefixes, lang):
    if isinstance(word, str) and _ID.match(word):
        for p in prefixes:
            text = i18n.raw(p + word, lang)
            if text:
                return text
    return None


def field_name(key, lang):
    return _lookup(str(key), FIELD_PREFIXES, lang) or str(key)


def _empty(v):
    return v is None or v is False or v == 0 or (isinstance(v, (str, tuple, list, dict)) and not v)


def shown(key, v, names, lang, ns=""):
    """One value by name (see the module text); ns: look up journal.value.<ns>.<value> first."""
    named = key in names and names[key]
    if named:                          # the record's own name (an injury named by its kind: "light" -> by ns)
        v = str(names[key])
    if ns and isinstance(v, str):
        found = _lookup(v, ("journal.value.%s." % ns, ns + "."), lang)
        if found:
            return found
    if named:
        return _lookup(v, VALUE_PREFIXES, lang) or v
    if isinstance(v, bool):
        return i18n.t("journal.yes" if v else "journal.no", lang)
    if isinstance(v, int):
        return str(v)
    if isinstance(v, float):
        return "%g" % v
    if isinstance(v, str) and ":" in v and _lookup(v.split(":", 1)[0], VALUE_PREFIXES, lang):
        head, tail = v.split(":", 1)   # "craft_3:kulinariya": a skill family and its sub-skill
        return "%s: %s" % (skill_rows.family_word(_lookup(head, VALUE_PREFIXES, lang)), tail)
    if isinstance(v, str):
        return _lookup(v, VALUE_PREFIXES, lang) or v
    if isinstance(v, (tuple, list)):                    # (option, params) pairs by their option
        return ", ".join(shown(key, x[0] if isinstance(x, (tuple, list)) and x else x, {}, lang, ns) for x in v
                         if not _empty(x))
    if isinstance(v, dict) and v.get("id") and (v.get("name") or v.get("title")):
        return str(v.get("name") or v.get("title"))     # a catalog record (an entry, a pack) by its name
    if isinstance(v, dict):
        return ", ".join("%s %s" % (field_name(k, lang), shown(k, x, {}, lang)) for k, x in sorted(v.items(), key=str)
                         if not _empty(x))
    return ""


def _get(raw, path):
    """A value by its placeholder: "amount", or a field of a report inside the result: "report.hp_loss"."""
    v = raw
    for part in path.split("."):
        if not isinstance(v, dict) or part not in v:
            return None
        v = v[part]
    return v


def _flat(params):
    """The params with a "fields" dict (edit_sheet ...) opened into its own fields."""
    out = {}
    for k, v in params.items():
        if isinstance(v, dict) and not v.get("id"):
            out.update(v)
        else:
            out[k] = v
    return out


def _rest(params, used, names, lang):
    return ", ".join("%s = %s" % (field_name(k, lang), shown(k, v, names, lang)) for k, v in sorted(_flat(params).items())
                     if k not in used and k not in _HIDDEN and not _empty(v))


def signed(v):
    try:
        n = float(v)
    except (TypeError, ValueError):
        return str(v)
    text = ("%d" % n) if n == int(n) else ("%g" % abs(n))
    return ("+" + text) if n > 0 else ("\u2212" + text.lstrip("-")) if n < 0 else "0"


def _result(entry):
    """The result values; an old line's type name ("Ref" for a price, "DamageReport") counts as no value."""
    return {k: (None if isinstance(v, str) and k != "name" and _TYPE_NAME.match(v) else v) for k, v in dict(entry.result).items()}


def _names(entry, ch):
    """The names of the entry; an old line (no names) looks its ids up in the open character `ch`."""
    names = dict(getattr(entry, "names", {}) or {})
    if ch is not None:
        from wp.commands import journal
        cache = _INDEX.get(id(ch))
        if cache is None or cache[0] is not ch:
            _INDEX.clear()
            cache = _INDEX[id(ch)] = (ch, journal.index_of(ch))
        names = dict(journal.names_in(cache[1], dict(entry.params)), **names)
    return names


_INDEX = {}


def fill(template, entry, lang, ch=None):
    """The template with its optional parts kept / dropped and the placeholders shown by name (see the module)."""
    params, names = dict(entry.params), _names(entry, ch)
    said = _result(entry)
    raw = dict(said, **params)
    raw.update({k: said[k] for k, v in params.items()              # package 90: the numbers of the chosen statuses say
                if isinstance(v, (tuple, list)) and isinstance(said.get(k), str)})    # nothing, the result has the names
    used = set(k for _m, k, _n in _PH.findall(template))
    rest = _rest(params, used, names, lang)

    def value(key):
        return rest if key == REST else _get(raw, key)

    def opt(m):                        # {!key}: kept only when the value is empty; any other: only when it is not
        return "" if any(_empty(value(k)) != (mark == "!") for mark, k, _n in _PH.findall(m.group(1))) else m.group(1)

    def put(m):
        mark, key, ns = m.groups()
        if mark in ("?", "!"):         # a condition only: prints nothing
            return ""
        if key == REST:
            return rest
        v = _get(raw, key)
        if mark == "+":
            return signed(v)
        return shown(key.split(".")[-1], v, names if key in params else {}, lang, ns or "")
    text = _PH.sub(put, _OPT.sub(opt, template))
    for rx, to in _CLEAN:
        text = rx.sub(to, text)
    return text.strip()


def command_name(cmd, lang):
    """The command's name: its journal text up to the first ":" (placeholders and optional parts removed)."""
    tpl = i18n.raw(CMD + str(cmd), lang) if cmd else None
    if not tpl:
        return i18n.t(OTHER, lang)
    head = tpl.split(":", 1)[0]
    return _PH.sub("", _OPT.sub("", head)).strip()


def _generic(entry, lang, ch=None):    # "<journal.cmd_other>: <field> = <value>, ..."
    vals = _rest(dict(entry.params), (), _names(entry, ch), lang)
    return i18n.t(OTHER, lang) + (": " + vals if vals else "")


def _tails(entry, lang, ch=None):
    res = dict(entry.result)
    out = ""
    if entry.command != "set_negative_state" and res.get("negative_state"):
        out += i18n.t("journal.tail.negative", lang, state=i18n.t("defense_row.negative_short." +
                                                                   str(res["negative_state"]), lang))
    if isinstance(res.get("changes"), dict):      # package 73: what a one-time part really changed
        from wp.app import change_text
        out += i18n.t("journal.tail.changes", lang, list=change_text.done(
            lambda key, **p: i18n.t(key, lang, **p), res, ch))
    if res.get("reactions_spent"):     # queue task 40: an immediate spell, a press for a reaction
        out += i18n.t("journal.tail.reactions", lang, n=res["reactions_spent"])
    if res.get("actions"):             # package 83 B: the actions the press spent
        out += i18n.t("journal.tail.actions", lang, n=res["actions"])
        if "actions_had" in res:
            out += i18n.t("journal.tail.actions_short", lang, need=res["actions"], had=res["actions_had"])
    paid = [i18n.t("special.price." + k, lang, n=res["paid_" + k], name=res.get("paid_name", ""))
            for k in ("balance", "spirit", "mana", "reactions", "pool", "charges") if res.get("paid_" + k)]
    if paid:                           # package 83 C: the price a special attack took and what it gave
        out += i18n.t("journal.tail.paid", lang, list=", ".join(paid))
    got = [i18n.t("special.gives." + k, lang, n=res.get("gave_" + k), name=res.get("gave_name", ""))
           for k in ("pool", "balance") if res.get("gave_" + k)]
    if res.get("gave_status"):
        got.append(i18n.t("special.gives.status", lang, name=res["gave_status"]))
    if got:
        out += i18n.t("journal.tail.gave", lang, list=", ".join(got))
    if entry.command == "end_mission" and "chance" in res:  # package 84 B: what happened to the things, with the rolls
        from wp.app import mission_text
        out += ". " + "; ".join(mission_text.full(lambda key, **p: i18n.t(key, lang, **p), res))
    if res.get("deleted"):             # package 69: "delete when it runs out"
        out += i18n.t("journal.tail.deleted", lang, names=", ".join(str(x) for x in res["deleted"]))
    return out


SHORT = "journal.short."


def text(entry, lang=i18n.BASE, ch=None):
    cmd = entry.command
    if cmd in UNDO:
        return i18n.t(CMD + cmd, lang, name=command_name(dict(entry.params).get("command"), lang))
    from wp.app import ability_hits as ah
    hit = ah.hit_text(lambda key, **p: i18n.t(key, lang, **p), entry.result)    # package 62: an ability hit
    if hit:
        return hit + _tails(entry, lang, ch)
    if cmd == "take_hit":              # package 73: the parts of the hit in words
        from wp.app import hit_data
        return hit_data.journal_text(lambda key, **p: i18n.t(key, lang, **p), entry) + _tails(entry, lang, ch)
    tpl = i18n.raw(CMD + cmd, lang)
    return (fill(tpl, entry, lang, ch) if tpl else _generic(entry, lang, ch)) + _tails(entry, lang, ch)


def brief(entry, lang=i18n.BASE, ch=None):
    """The line of the narrow log (package 95, point 10): the shorter words `journal.short.<command>`, no price; the whole one is text()."""
    tpl = i18n.raw(SHORT + entry.command, lang)
    return fill(tpl, entry, lang, ch) if tpl else ""


def line(entry, lang=i18n.BASE, ch=None):
    """ch: the open character (names of the ids of lines written before package 64)."""
    return "%d. %s" % (entry.seq, text(entry, lang, ch))
