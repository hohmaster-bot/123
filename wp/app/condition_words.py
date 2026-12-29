"""The condition of an effect in words (package 99, stage 1; the stored text stays the same: "moved_ge:2", several with "&"). Qt-free.

parts(text) -> ((kind, argument), ...): the kind is an id of KINDS, "" = a part the list does not know (its argument = the part as it
is written, it is kept). join(parts) -> the stored text. words(tr, ch, text) -> the condition as a player reads it.
choices(tr, ch, kind) -> ((value, words), ...) of a kind that is chosen from a list, () = typed.
"""
from wp.app import effect_text as et
from wp.model import effect_form as ef
from wp.model import grades

AND = "&"
AS_IS = ""
POOL, STANCE, WEARS = "pool_ge:", "stance:", "wears_le:"
PLAIN = ef.PLAIN_CONDITIONS
NUMBER = ef.NUMBER_CONDITIONS
TYPED = ("manual:", "status_tag:", "charges_left:")
KINDS = PLAIN + NUMBER + (POOL, STANCE, WEARS) + TYPED


def parts(text):
    out = []
    for part in str(text or "").split(AND):
        if not part:
            continue
        kind = next((k for k in KINDS if (part.startswith(k) if k.endswith(":") else part == k)), AS_IS)
        arg = part[len(kind):] if kind else part
        good = kind == AS_IS or ef.condition_ok(part) and (kind != POOL or pool_of(arg)[1] is not None)
        out.append((kind, arg) if good else (AS_IS, part))
    return tuple(out)


def join(found):
    return AND.join(kind + str(arg) for kind, arg in found if kind or arg)


def pool_of(arg):
    """("tempo", 2) of "tempo:2"."""
    pid, _sep, n = str(arg).rpartition(":")
    return (pid, int(n)) if pid and n.isdigit() else (str(arg), None)


def _pool_name(ch, pid):
    return next((p.name for p in (ch.pools if ch is not None else ()) if p.pid == pid), pid)


def _stances(ch):
    return tuple((f.fid, f.title or f.fid) for f in (ch.feats if ch is not None else ()) if f.is_stance)


def choices(tr, ch, kind):
    if kind == STANCE:
        return _stances(ch)
    if kind == WEARS:
        return tuple((g, tr("condition.wears." + g)) for g in grades.GRADES[grades.ARMOR])
    if kind == POOL:
        return tuple((p.pid, p.name) for p in (ch.pools if ch is not None else ()))
    return ()


def key(kind):
    return "condition." + kind.rstrip(":")


def pick_words(tr, kind):
    """The kind as a line of the list: the number is still open."""
    dots = "..."
    return tr(key(kind), n=dots, name=dots)


def _part(tr, ch, kind, arg):
    if kind == AS_IS:
        return arg
    if kind == POOL:
        pid, n = pool_of(arg)
        return tr(key(kind), name=_pool_name(ch, pid), n=n)
    name = arg
    if kind == STANCE:
        name = dict(_stances(ch)).get(arg) or et._named(ch, arg)
    if kind == WEARS:
        name = dict(choices(tr, ch, kind)).get(arg, arg)
    return tr(key(kind), n=arg, name=name)


def words(tr, ch, text):
    return tr("condition.and").join(_part(tr, ch, k, a) for k, a in parts(text))
