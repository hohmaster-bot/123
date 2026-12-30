"""The lines of the tab "Training" of the new screen (package 95.6; the drawing ergo_training_downtime.html): one purchase = one line: what, its
choice, "14 -> 15", the price, and why it cannot be bought now. Qt-free; no rule of its own: every number is a dry run of the command.

lines(session, tr, values, every) -> ((group, (Line, ...)), ...). values = {key: the chosen value}. A line that could not be bought even with
plenty of training, whatever is chosen, is not there [OWNER "no such option = no row"]; every=True shows it with its reason."""
from dataclasses import dataclass, field, replace

from wp.app import actions
from wp.app import grade_words as gw
from wp.app import module_view
from wp.app import purchase_forms as pf
from wp.app import skill_rows
from wp.app import purchases as pu
from wp.app import ui_data
from wp.model import grades

CATALOG, QUALIFY, RACE = "catalog", "qualify", "race"
GROUPS = (("stats", ("buy_ability", "buy_hp", "buy_reaction")),
          ("skills", ("buy_skill_rank", "promote_skill", "buy_language", "make_language_native")),
          ("gear", ("buy_armor_grade", "buy_shield_grade", "buy_weapon_grade", "buy_combat_basics", QUALIFY)),
          ("magic", ("learn_spell", "buy_spell_upgrade", "buy_maneuver")),
          ("class", ("buy_professionalism",)),
          (RACE, (RACE,)),                               # package 102, A8: what the race opens stands with the race
          ("other", ("buy_base_slot", "buy_attention_course", "buy_seed", "sprout_seed", CATALOG)))
STRUCTURED = tuple(x["id"] for x in pf.items())          # their inputs: a window
WORDS = {"stats": "stat.", "exchanges": "exchange.", "skills": "skill."}
SPELLS = ("learn_spell", "buy_spell_upgrade")
ARROW = " \u2192 "
FIELDS = {"buy_reaction": "reactions", "buy_professionalism": "professionalism", "buy_base_slot": "base_slots"}
TEXT, LIST, NONE = "text", "list", ""


@dataclass
class Line:
    """key = the id; command + params = what the price button runs (window: it opens the window of the purchase instead)."""
    key: str
    name: str
    kind: str = NONE
    choices: tuple = ()
    value: str = ""
    change: str = ""
    price: object = None
    why: str = ""
    rule: str = ""
    facts: tuple = ()
    command: str = ""
    params: dict = field(default_factory=dict)
    window: bool = False
    tid: str = ""                      # the catalog training behind it
    taken: int = 0
    refusal: object = None


def caster(session):
    """The same question as for the tab "Magic": spells, or mana."""
    return bool(session.character.spells) or bool(session.view("resources")["mana"]["max"])


def rich(ch):
    return replace(ch, training=pu.PLENTY)


def after(ch, command, params):
    """(the character after the purchase with enough training, the refusal)."""
    from wp.commands import CommandError, dispatch
    try:
        return dispatch(rich(ch), command, **params).state, None
    except CommandError as e:
        return None, e


def shown_choice(tr, src, value, text):
    if src == "skills":
        return skill_rows.named(tr, value)
    return tr(WORDS.get(src, "") + str(value)) if src in WORDS else text


def number_of(tr, ch, pid, value):
    """What the purchase changes, as it stands on this character; None = it has no such number."""
    from wp.core import skills as sk
    from wp.model import ability_choice as ach
    from wp.model import attention
    from wp.model import derived_view as dv
    from wp.model import mastery as mst
    if pid == "buy_ability":
        return ch.abilities[value].base if value in ch.abilities else None
    if pid == "buy_hp":
        return dv.hit_die_hp(ch)
    if pid in ("buy_skill_rank", "promote_skill"):
        i = next((i for i, s in enumerate(ch.skills) if s.name == value), None)
        if i is None:
            return None
        s = replace(ch.skills[i], tier=ach.skills(ch)[i].tier)
        return sk.effective_ranks(s, ch.level) if pid == "buy_skill_rank" else tr("choice.tier." + s.tier)
    if pid in ("buy_weapon_grade", "buy_combat_basics"):
        return mst.level(ch, value) if value else None
    if pid in gw.OF_COMMAND:
        what = gw.OF_COMMAND[pid]
        return tr("creation.%s.%s" % (grades.FIELD[what], grades.grade(ch, what)))
    if pid == "buy_attention_course":
        return attention.course(ch, value) if value else None
    return getattr(ch, FIELDS[pid]) if pid in FIELDS else None


def change_of(tr, ch, new, pid, value):
    """"14 -> 15"."""
    was = number_of(tr, ch, pid, value)
    got = None if new is None else number_of(tr, new, pid, value)
    return "" if was is None or got is None else "%s%s%s" % (was, ARROW, got)


def facts_of(tr, session, new, pid, value, price):
    """What stands in the hover and in the card: the modifier that comes with a characteristic, the training that is left."""
    from wp.model import derived_view as dv
    ch, out = session.character, []
    if new is not None and pid == "buy_ability" and value in ch.abilities:
        a, b = dv.ability_mod(ch, value), dv.ability_mod(new, value)
        out.append((tr("ns.train.mod"), "%+d%s%+d" % (a, ARROW, b) if a != b else tr("ns.train.same", n="%+d" % a)))
    if price is not None:
        out.append((tr("ns.train.left"), str(ch.training - price)) if price <= ch.training else (tr("ns.train.missing"), str(price - ch.training)))
    return tuple(out)


def short(tr, session, price):
    """"There is 300, it takes 600" [OWNER]."""
    have = session.character.training
    return tr("ns.train.short", have=have, need=price) if isinstance(price, int) and price > have else ""


def _purchase(session, tr, pid, values, said, reason):
    src, name = pu.item(pid).get("choices"), tr("ns.train.name." + pid)
    found = pu.choices(session, pid)
    kind = TEXT if found is None else LIST if src else NONE
    if kind == LIST and not found:
        return None
    options = tuple((v, shown_choice(tr, src, v, t)) for v, t in found or ())
    value = values.get(pid, "")
    if src == WEAPONS:                                   # package 102, A12: asked by three short questions; at first the best trained one
        from wp.app import weapon_pick
        value = value or best_weapon(session)
        if value and value not in [v for v, _t in options]:
            options += ((value, weapon_pick.name_of(session, value)),)
        if not value:
            return Line(pid, name, kind, options, "", why=tr("weapon.choose"), rule=said, command=pid)
    if kind == LIST and value not in [v for v, _t in options]:
        value = first_possible(session, pid, options) if src != "weapons" else options[0][0]
    if src and not value:
        return Line(pid, name, kind, options, "", why=tr("ns.train.type_name"), rule=said, command=pid)
    params = pu.params(pid, value, session) if src else {}
    new, refusal = after(session.character, pid, params)
    price = None if new is None else pu.PLENTY - new.training
    return Line(pid, name, kind, options, value, change_of(tr, session.character, new, pid, value), price,
                reason(refusal) or short(tr, session, price), said, facts_of(tr, session, new, pid, value, price), pid, params, refusal=refusal)


WEAPONS = "weapons"


def best_weapon(session):
    """The trained node the row "Weapon" begins with: the highest one that can still grow, "" while nothing is learned."""
    from wp.core import weapons as wpn
    from wp.model import mastery as mst
    ch = session.character
    found = [e.gid for e in ch.weapons if not e.weapon.basic and 0 < mst.level(ch, e.gid) < wpn.MAX_LEVEL]
    return max(found, key=lambda w: mst.level(ch, w)) if found else ""


def race_of(session):
    """The name of the race of the hero, "" without one."""
    rid = next((str(f.source)[len("race:"):] for f in session.character.feats if str(f.source).startswith("race:")), "")
    return ui_data.race_labels(session).get(rid, "") if rid else ""


def of_race(ch, entry):
    """A training whose need is an ability of the race of this hero."""
    fid = str((entry or {}).get("unlock", "")).removeprefix("feat:")
    return bool(fid) and any(f.fid == fid and str(f.source).startswith("race:") for f in ch.feats)


def first_possible(session, pid, options):
    """The first choice that can be bought at all: the line begins with something that works."""
    for v, _t in options:
        if after(session.character, pid, pu.params(pid, v, session))[1] is None:
            return v
    return options[0][0]


def _window(session, tr, pid, said, reason):
    from wp.app import forms
    _deltas, refusal = pf.offer(session, pid)
    real = refusal is not None and not isinstance(refusal, forms.FormError)
    price = pu.price_of(session.character, pid, _defaults(session, pid)) if real else None
    if real and price is None:                         # refused for another reason than the training (or the empty name)
        why = reason(refusal)
    else:
        why = short(tr, session, price)
    was = number_of(tr, session.character, pid, "")
    return Line(pid, tr("ns.train.name." + pid), change="" if was is None else str(was), why=why, rule=said, command=pid, window=True,
                refusal=refusal if real and price is None else None)


def _defaults(session, pid):
    from wp.app import forms
    try:
        return pf.plan(session, pid, pf.defaults(session, pid))[0][1]
    except forms.FormError:
        return {}


def _qualify(session, tr, reason):
    from wp.model import items as itm
    out = []
    for it in session.character.items:
        top, level = itm.top_level(it), itm.qualification_level(it)
        if top <= level:
            continue
        params = {"iid": it.iid, "to_level": level + 1}
        new, refusal = after(session.character, "buy_item_qualification", params)
        price = None if new is None else pu.PLENTY - new.training
        out.append(Line(QUALIFY + ":" + it.iid, tr("training.qualify_row", name=it.name), change="%d%s%d" % (level, ARROW, level + 1), price=price,
                        why=reason(refusal) or short(tr, session, price), facts=facts_of(tr, session, new, QUALIFY, "", price),
                        command="buy_item_qualification", params=params, refusal=refusal))
    return out


def _catalog(session, tr, every, texts, race=False):
    out = []
    for tid, name, module, price, units, limit, ok, why in session.view("trainings"):
        entry = ui_data.catalog_entry(session, "trainings", tid)
        if (entry or {}).get("purchase") or not (ok or every or units) or of_race(session.character, entry) != race:
            continue
        facts = [(tr("ns.train.limit"), str(limit))] if limit is not None else []
        if (entry or {}).get("module") not in module_view.COMMON:
            facts.append((tr("ns.train.module"), ui_data.module_name(module)))
        paid = price if isinstance(price, int) else None
        out.append(Line(tid, name, change="%d%s%d" % (units, ARROW, units + 1) if ok else str(units), price=price,
                        why="" if ok and not short(tr, session, paid) else short(tr, session, paid) if ok else ui_data.lock_text(session, tr, why),
                        rule=texts.get(tid, ""), facts=tuple(facts) + facts_of(tr, session, None, CATALOG, "", paid), command="buy_training",
                        params={"training": entry, "units": 1}, tid=tid, taken=units))
    return out


def lines(session, tr, values, reason, every=False):
    """reason(refusal) -> its words in the language of the window ("" for None)."""
    texts, said = ui_data.training_texts(session, tr), {}
    for tid, *_rest in session.view("trainings"):
        pid = (ui_data.catalog_entry(session, "trainings", tid) or {}).get("purchase")
        if pid and texts.get(tid):
            said.setdefault(pid, texts[tid])
    out = []
    for group, ids in GROUPS:
        here = []
        for pid in ids:
            if pid == CATALOG:
                here += _catalog(session, tr, every, texts)
            elif pid == RACE:
                here += _catalog(session, tr, every, texts, True)
            elif pid == QUALIFY:
                here += _qualify(session, tr, reason)
            else:
                one = (_window if pid in STRUCTURED else _purchase)(session, tr, pid, *(() if pid in STRUCTURED else (values,)), said.get(pid, ""), reason)
                if group == "magic" and pid in SPELLS and not every and not caster(session):
                    continue
                if one is not None and (every or one.refusal is None or one.kind == LIST):
                    here.append(one)
        if here:
            out.append((group, tuple(here)))
    return tuple(out)


def course(session):
    return actions.course_price(session)
