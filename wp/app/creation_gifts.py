"""The gifts of the game master in the window "Creating a character" (package 87B B-1.14; RULES/creation.md "Gifts of the
GM"). Only there: a ready character has none, the editor mode changes it for nothing.

A gift is a choice of the draft with the mark "gm": the SAME purchase command, only the payment is left out
(wp/commands/base.giving; an unmet condition is a warning). Training and money are the choice POINTS. The result of the
choice keeps what it was: info["gift"] = {what, ref, name, was, now}, info["unmet"] = [(reason, values), ...].
ref = the record it stands on ("skills:perception"), so a row finds its gifts. After "Create" only the note is left.
"""
from collections import namedtuple

from wp.commands import CommandError, dispatch
from wp.commands.base import giving
from wp.core import decimals as dc
from wp.i18n import i18n
from wp.model import derived_view as dv
from wp.model import items as itm
from wp.model import mastery as mst

TRAINING, MONEY = "training", "money"
POINTS = (TRAINING, MONEY)
GIVE_POINTS = "gift_points"            # the choice of the draft: training or money from the GM
ENTRY = ("catalog_buy", "catalog_add")
TAKES = ENTRY + ("buy_training",)
PACKS = ("pack_buy", "pack_add", "buy_professionalism")
# the records a take can make -> the name of their id; the first new one is what was given
MADE = (("feats", "fid"), ("spells", "spid"), ("items", "iid"), ("maneuvers", "mid"), ("languages", "lid"), ("seeds", "sid"),
        ("statuses", "sid"), ("skills", "name"), ("organisations", "oid"), ("trainings", "tid"), ("creatures", "cid"))
Gift = namedtuple("Gift", "key what ref name was now note")


# ------------------------------------------------------------------ the giving

def run(ch, command, params):
    """The purchase for nothing. -> (the character, info of the choice)."""
    if command == GIVE_POINTS:
        return _points(ch, **params)
    with giving() as unmet:
        done = dispatch(ch, command, **params)
    info = {k: v for k, v in done.info.items() if k not in ("cost", "money")}
    info.update(gift=about(ch, done.state, command, params), unmet=[(e.reason, _values(e)) for e in unmet])
    return done.state, info


def _values(err):
    v = err.params.get("values", ())
    return tuple(v) if isinstance(v, (tuple, list)) else (v,)


def _points(ch, what=TRAINING, n=0, note=""):
    n = int(n) if what == TRAINING else dc.tidy(n)
    if what not in POINTS or n <= 0:
        raise CommandError("a number above 0", "out_of_range", values=("n", 1, None), min=1)
    new = (dispatch(ch, "edit_sheet", training=ch.training + n) if what == TRAINING
           else dispatch(ch, "set_money", value=dc.tidy(ch.coins + n))).state
    return new, {"gift": dict(_steps(what, "", "", "", n), note=str(note).strip()), "unmet": []}


def refusal(ch, command, params):
    """Why the GM cannot give it (the highest level, already there), or None. A condition is no reason: it warns."""
    try:
        run(ch, command, params)
    except CommandError as e:
        return e
    return None


# ------------------------------------------------------------------ the gifts of a draft

def of_draft(session):
    """The gifts of the draft that are applied now, in the order given."""
    out = []
    for s in session.draft["steps"]:
        r = session.result(s["key"]) if s.get("gm") else None
        if r is not None and r.ok and r.info.get("gift"):
            out.append(Gift(s["key"], **dict({"note": ""}, **r.info["gift"])))
    return tuple(out)


def on(session, ref):
    """The gifts that stand on one record."""
    return tuple(g for g in of_draft(session) if ref and g.ref == ref)


def points(session, what):
    """The training or money the GM gave in all."""
    return dc.tidy(sum(float(g.now) for g in of_draft(session) if g.what == what))


def noted(ch, kind, name, given):
    """The note of the new character: what the GM gave."""
    return dispatch(ch, "add_note", kind=kind, name=name, text="\n".join(given)).state


# ------------------------------------------------------------------ the words

SCORE, SKILL, TIER, MASTERY, COURSE = "score", "skill", "tier", "mastery", "course"
GRADES = ("shield_grade", "armor_grade")
STEP = "{} \u2192 {}"


def _skill_name(tr, name):
    from wp.app import creation_rows as rows
    return rows.skill_name(tr, name)


def _word(tr, what, value):
    """A step in words: a level of mastery, a tier, a grade; a number as it is."""
    if what == MASTERY:
        return tr("mastery.level.%s" % value)
    if what == TIER:
        return tr("tier." + value).lower()
    if what in GRADES:
        return tr("creation.%s.%s" % (what, value))
    return value


def name(tr, what, own):
    """What was given, without its steps."""
    if what == SCORE:
        own = tr("stat." + own)
    elif what in (SKILL, TIER):
        own = _skill_name(tr, own)
    elif what == COURSE and own:
        own = tr("exchange." + own)
    return tr("gift.what." + what, name=own)


def steps(tr, what, was, now):
    """"Amateur -> Skilled", or ""."""
    if what in POINTS:
        return "+" + now
    return STEP.format(_word(tr, what, was), _word(tr, what, now)) if was != now and now else ""


def text(tr, what, own, was="", now="", note=""):
    done = steps(tr, what, was, now)
    out = name(tr, what, own)
    out += (" " if what in POINTS else ", ") + done if done else ""
    return out + (" (%s)" % note if note else "")


def of(tr, g):
    return text(tr, g.what, g.name, g.was, g.now, g.note)


def hover(tr, g):
    """The hover of the mark: "from the GM: Amateur -> Skilled"."""
    done = steps(tr, g.what, g.was, g.now)
    return tr("gift.from") + (": " + done if done else "")


def summary(tr, session):
    """The gifts in words, equal ones together; for the question before "Create" and the note of the character."""
    found = {}
    for g in of_draft(session):
        found[of(tr, g)] = found.get(of(tr, g), 0) + 1
    return tuple(t if n == 1 else "%s \u00d7%d" % (t, n) for t, n in found.items())


def unmet_text(tr, session, info, lang):
    """The conditions a gift did not meet, one line each; "" = none."""
    from wp.app import ui_data
    out = []
    for why, values in info.get("unmet", ()):
        names = tuple(ui_data._feat_name(session, v) if isinstance(v, str) else v for v in values)
        out.append(tr("gift.unmet", why=i18n.text_for(CommandError("", why, values=names), lang)))
    return "\n".join(out)


# ------------------------------------------------------------------ what it was, in ids

def _skill(ch, name):
    from wp.model import ability_choice as ach
    return next(s for s in ach.skills(ch) if s.name == name)


def _made(a, b):
    """(collection, record) of the first new thing."""
    for coll, key in MADE:
        have = {getattr(x, key) for x in getattr(a, coll, ())}
        for x in getattr(b, coll, ()):
            if getattr(x, key) not in have:
                return coll, x
    return "", None


def _title(x):
    return str(getattr(x, "title", "") or getattr(x, "name", ""))


def about(a, b, do, p):
    """{what, ref, name, was, now} of a gift: a = the character before, b = after."""
    from wp.core import skills as sk
    from wp.model import grades
    from wp.model import trainings as trn
    entry = p.get("entry") if do in ENTRY else p.get("training")
    if do in TAKES and isinstance(entry, dict) and entry.get("purchase"):
        return about(a, b, entry["purchase"], dict(entry.get("params") or {}, **dict(p.get("params") or {})))
    if do == "buy_ability":
        n = p.get("name", "str")
        return _steps("score", "abilities:" + n, n, a.ability(n).base, b.ability(n).base)
    if do == "buy_skill_rank":
        n = p["name"]
        return _steps("skill", "skills:" + n, n, *(sk.effective_ranks(_skill(x, n), x.level) for x in (a, b)))
    if do == "promote_skill":
        n = p["name"]
        return _steps("tier", "skills:" + n, n, _skill(a, n).tier, _skill(b, n).tier)
    if do == "buy_hp":
        return _steps("hp", "hp", "", dv.hp_max(a), dv.hp_max(b))
    if do in ("buy_base_slot", "buy_reaction"):
        field = "base_slots" if do == "buy_base_slot" else "reactions"
        return _steps(field, field, "", getattr(a, field), getattr(b, field))
    if do == "buy_attention_course":
        from wp.model import attention
        n = p.get("exchange", "")
        get = (lambda x: attention.own(x, n)) if n else (lambda x: x.attention_course)
        return _steps("course", "course:" + n, n, get(a), get(b))
    if do in ("buy_weapon_grade", "buy_combat_basics", "set_mastery"):
        n = p["wid"]
        was = mst.level(a, n) if mst.node(a, n) is not None else 0
        return _steps("mastery", "weapons:" + n, mst.stored_title(b, n), was, mst.level(b, n))
    if do in ("buy_shield_grade", "buy_armor_grade"):
        get, field = (grades.shield, "shield_grade") if do == "buy_shield_grade" else (grades.armor, "armor_grade")
        return _steps(field, field, "", get(a), get(b))
    if do == "make_language_native":
        return _steps("native", "languages:" + p["lid"], next(x.name for x in b.languages if x.lid == p["lid"]))
    if do == "sprout_seed":
        return _steps("sprout", "seeds:" + p["seed_id"], next(x.name for x in b.seeds if x.sid == p["seed_id"]))
    if do == "buy_item_qualification":
        x, y = a.item(p["iid"]), b.item(p["iid"])
        return _steps("qualification", "items:" + p["iid"], y.name, itm.qualification_level(x), itm.qualification_level(y))
    if do == "buy_spell_upgrade":
        return _steps("upgrade", "spells:" + p["spid"], "%s: %s" % (next(x.name for x in b.spells if x.spid == p["spid"]),
                                                                    p.get("name", "")))
    if b.professionalism != a.professionalism:
        return _steps("professionalism", "professionalism", "", a.professionalism, b.professionalism)
    if entry and trn.units(b, entry["id"]) != trn.units(a, entry["id"]):
        return _steps("trainings", "trainings:" + entry["id"], str(entry.get("name") or entry["id"]),
                      trn.units(a, entry["id"]), trn.units(b, entry["id"]))
    if do in PACKS and p.get("pack"):
        coll, x = _made(a, b)
        ref = "%s:%s" % (coll, getattr(x, dict(MADE)[coll])) if coll else ""
        return _steps("feats", ref, str(p["pack"].get("name") or p["pack"]["id"]))
    coll, x = _made(a, b)
    if x is None:
        return _steps("other", "", str((entry or {}).get("name", "")))
    return _steps(coll, "%s:%s" % (coll, getattr(x, dict(MADE)[coll])), _title(x))


def _steps(what, ref, name, was="", now=""):
    return {"what": what, "ref": ref, "name": str(name), "was": str(was), "now": str(now)}
