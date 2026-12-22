"""The structured training purchases (package 42 P3, Q320): purchases whose command needs more than one simple
choice (professionalism, learn a spell, a spell upgrade, buy a maneuver, the comfort exchange, the attention
conversions, the OT removal by comfort). Their inputs are data (wp/app/data/purchases.json "structured") and go
through the generic form engine (D40: form "purchase:<command>"): every field is checked before anything runs; the
command itself keeps every rule (price, refusal). Normal play, not the editor mode. Qt-free.

items() -> the structured purchases. fields(session, pid) -> [forms.Field] with the default texts.
Package 55 (GP07, Q356): pid may also be a simple purchase (its one choice becomes one field) or "catalog:<training
id>": a catalog training entry with "purchase" (the command), "params" (fixed parameters) and "fields" (its inputs;
default: the inputs of that purchase); the same command runs (DESIGN.md 7: one code path per action).
plan(session, pid, raws) -> [(command, params)] (one command), or raises forms.FormError.
offer(session, pid, raws=None) -> (deltas, refusal): a dry run of the command on the open character (nothing is
    stored); deltas = ((field, change), ...) of the shown fields (training, attention, comfort, OV, OT, base points)
    that change; refusal = the FormError / CommandError (None when it can be bought).
"""
from wp.app import form_enums, forms
from wp.app import purchases as pu

PREFIX = "purchase:"
DELTA_FIELDS = tuple(pu.DEF["deltas"])
_KINDS = {"int": forms.INT, "text": forms.TEXT, "bool3": forms.BOOL3, "enum": forms.ENUM, "table": forms.TABLE}


def items():
    return tuple(pu.DEF["structured"])


CATALOG = "catalog:"                   # package 55: a catalog training that runs a purchase command


def item(pid):
    return next(x for x in items() if x["id"] == pid)


def _simple(pid):
    """The form spec of a purchase of the purchases row: its one choice as a field (a typed text or a list)."""
    x = next((x for x in pu.ITEMS if x["id"] == pid), None)
    if x is None or not x.get("param"):
        return {"id": pid, "fields": []}
    if x.get("choices") == pu.TEXT:
        return {"id": pid, "fields": [{"key": x["param"], "kind": "text"}]}
    return {"id": pid, "fields": [{"key": x["param"], "kind": "enum", "choices": x["choices"]}]}


def entry(session, pid):
    """The catalog training entry of a "catalog:<id>" pid (None for a plain purchase id or a gone entry)."""
    if not pid.startswith(CATALOG):
        return None
    from wp.app import ui_data
    return ui_data.catalog_entry(session, "trainings", pid[len(CATALOG):])


def spec(session, pid):
    """{"id": the command, "fields": [field definitions], "fixed": {parameters}} of a purchase."""
    e = entry(session, pid)
    if pid.startswith(CATALOG):
        cmd = str((e or {}).get("purchase", ""))
        base = spec(session, cmd) if cmd else {"id": "", "fields": []}
        fields = (e or {}).get("fields")
        return {"id": cmd, "fields": list(base["fields"] if fields is None else fields),
                "fixed": dict((e or {}).get("params") or {})}
    x = next((x for x in items() if x["id"] == pid), None)
    return dict(x, fixed={}) if x is not None else dict(_simple(pid), fixed={})


def texts(session, pid, tr=None):
    """{key: shown text} of the choices of the enum fields ((value, text) pairs of the record sources); package 55:
    the six stats by their names when tr is given."""
    out = {}
    for d in spec(session, pid).get("fields", ()):
        if d.get("choices") and not d["choices"].startswith(forms.CODE):
            pairs = dict(pu.source_choices(session, d["choices"]) or ())
            if d["choices"] == "stats" and tr is not None:
                pairs = {v: tr("stat." + v) for v in pairs}
            out[d.get("column", d["key"])] = pairs
    return out


def title(session, pid, tr):
    """The dialog title: the catalog entry name, else the purchase name."""
    e = entry(session, pid)
    return str(e.get("name") or e["id"]) if e else tr("purchase." + pid)


def _choices(session, src):
    if src.startswith(forms.CODE):
        return tuple(str(x) for x in form_enums.of(session, src[len(forms.CODE):]))
    return tuple(v for v, _t in pu.source_choices(session, src) or ())


def fields(session, pid):
    out = []
    for d in spec(session, pid).get("fields", ()):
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
    sp = spec(session, pid)
    values = forms.parse_all(fields(session, pid), raws)
    params = dict(sp.get("fixed") or {})
    params.update({k: (list(v) if isinstance(v, tuple) else v) for k, v in values.items() if v is not None})
    return [(sp["id"], pu.with_nodes(session, sp["id"], params))]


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
