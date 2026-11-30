"""The rule constants list editor (package 41 P4, owner decision 1): every rule setting of the character (the rule
switches and the numeric rule constants of wp/rules_data/constants.json: domain "rules" of the settings schema) with
its default, the character's value and the "changed" flag; a text search; a typed value is checked like a form field
(wp/app/forms.py) and saved by set_rule_setting, reset_rule_setting gives the default back (journal, undo). Qt-free.
rows(session, text, tr) -> ((key, label, value, default, changed, type), ...) sorted by the label.
field(session, key) -> the forms.Field of one setting; set_value(session, key, raw) / reset(session, key) -> results.
"""
from wp.app import forms
from wp.settings import schema as sch
from wp.settings import settings_view as sv

RULES = "rules"
KIND = {"int": forms.INT, "float": forms.NUMBER, "bool": forms.BOOL, "enum": forms.ENUM, "string": forms.TEXT,
        "list": forms.ANY, "map": forms.ANY}


def rows(session, text="", tr=None):
    t = (text or "").casefold()
    out = []
    for v in sv.list_settings(session.app, session.character):
        if v.domain != RULES:
            continue
        label = tr(v.label) if tr else v.label
        if t and t not in v.key.casefold() and t not in str(label).casefold():
            continue
        out.append((v.key, label, v.value, v.default, v.changed, v.type))
    return tuple(sorted(out, key=lambda r: (str(r[1]).casefold(), r[0])))


def field(session, key):
    spec = sch.KEYS[key]
    v = sv.get(session.app, session.character, key)
    kind = KIND.get(spec["type"], forms.ANY)
    low = spec.get("min") if kind == forms.INT else None
    high = spec.get("max") if kind == forms.INT else None
    return forms.Field(key, kind, v.value, tuple(spec.get("allowed", ())) or None, low, high, False)


def set_value(session, key, raw):
    """Raises forms.FormError for a bad value (nothing saved); else the result of set_rule_setting."""
    value = forms.parse(field(session, key), raw)
    if isinstance(value, tuple):
        value = list(value)
    return session.dispatch("set_rule_setting", key=key, value=value)


def reset(session, key):
    return session.dispatch("reset_rule_setting", key=key)
