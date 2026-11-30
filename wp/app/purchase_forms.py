"""The structured training purchases (package 42 P3, Q320): purchases whose command needs more than one simple
choice (professionalism, learn a spell, a spell upgrade, buy a maneuver, the comfort exchange, the attention
conversions, the OT removal by comfort). Their inputs are data (wp/app/data/purchases.json "structured") and go
through the generic form engine (D40: form "purchase:<command>"): every field is checked before anything runs; the
command itself keeps every rule (price, refusal). Normal play, not the editor mode. Qt-free.

items() -> the structured purchases. fields(session, pid) -> [forms.Field] with the default texts.
plan(session, pid, raws) -> [(command, params)] (one command), or raises forms.FormError.
offer(session, pid, raws=None) -> (deltas, refusal): a dry run of the command on the open character (nothing is
    stored); deltas = ((field, change), ...) of the shown fields (training, attention, comfort, OV, OT, base points)
    that change; refusal = the FormError / CommandError (None when it can be bought).
"""
from wp.app import forms
from wp.app import purchases as pu

PREFIX = "purchase:"
DELTA_FIELDS = tuple(pu.DEF["deltas"])
_KINDS = {"int": forms.INT, "text": forms.TEXT, "bool3": forms.BOOL3, "enum": forms.ENUM, "table": forms.TABLE}


def items():
    return tuple(pu.DEF["structured"])


def item(pid):
    return next(x for x in items() if x["id"] == pid)


def texts(session, pid):
    """{key: shown text} of the choices of the enum fields ((value, text) pairs of the record sources)."""
    out = {}
    for d in item(pid).get("fields", ()):
        if d.get("choices") and not d["choices"].startswith(forms.CODE):
            out[d.get("column", d["key"])] = dict(pu.source_choices(session, d["choices"]) or ())
    return out


def _choices(session, src):
    if src.startswith(forms.CODE):
        return tuple(str(x) for x in forms._code_enum(src[len(forms.CODE):]))
    return tuple(v for v, _t in pu.source_choices(session, src) or ())


def fields(session, pid):
    out = []
    for d in item(pid).get("fields", ()):
        kind = _KINDS[d["kind"]]
        default = d.get("default", "")
        if kind == forms.TABLE:
            col = forms.Field(d["column"], forms.ENUM, None, ("",) + _choices(session, d["choices"]), None, None, True)
            tdef = {"columns": [d["column"]], "store": "tuple"}
            out.append(forms.Field(d["key"], kind, (), None, None, None, True, (col,), tdef))
            continue
        ch = forms.BOOL3_CHOICES if kind == forms.BOOL3 else (
            _choices(session, d["choices"]) if d.get("choices") else None)
        low, high = d.get("low"), d.get("high")
        if default == "" and kind == forms.ENUM and ch:
            default = ch[0]                      # a choice starts at the first value (as the dialog shows it)
        out.append(forms.Field(d["key"], kind, default if default != "" else None, ch, low, high, kind == forms.BOOL3))
    return out


def defaults(session, pid):
    """The raw texts of the default inputs."""
    return {f.key: (forms.text(f) if f.kind != forms.TABLE else []) for f in fields(session, pid)}


def plan(session, pid, raws):
    values = forms.parse_all(fields(session, pid), raws)
    return [(pid, {k: (list(v) if isinstance(v, tuple) else v) for k, v in values.items() if v is not None})]


def offer(session, pid, raws=None):
    from wp.commands import CommandError, dispatch
    ch = session.character
    if ch is None:
        return None, CommandError("no character", "no_character")
    try:
        (cmd, params), = plan(session, pid, defaults(session, pid) if raws is None else raws)
    except forms.FormError as e:
        return None, e
    try:
        r = dispatch(ch, cmd, **params)
    except CommandError as e:
        return None, e
    return tuple((f, getattr(r.state, f) - getattr(ch, f)) for f in DELTA_FIELDS
                 if getattr(r.state, f) != getattr(ch, f)), None
