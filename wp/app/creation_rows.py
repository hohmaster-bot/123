"""The step of training of the creation window (package 82 B4): what each tile holds, the receipt and the shares of
the purse. Qt-free: texts come through `tr`, every price is a dry run of the command (never a second formula)."""
from dataclasses import dataclass

from wp.app import creation as cr
from wp.app import creation_gifts
from wp.app import grade_words as gw
from wp.app import mastery_data
from wp.app import purchases as pu
from wp.app import ui_data
from wp.model import grades
from wp.model import template as tpl
from wp.model.character import ABILITIES
from wp.rules_data import rules as rd

FREE_RACE, FREE_CLASS = "race", "class"
SET_LEVEL = "set_mastery"                 # "the level from the GM" in the drafts of package 87A2
TIERS = ("normal", "advanced", "specialized")


@dataclass
class Row:
    name: str
    state: str = ""
    detail: str = ""                  # the small line below
    mark: str = ""                    # a word beside the name (the tier of a skill, "free, from the race")
    value: str = ""                   # the number in bold
    price: object = None              # the price of the next step
    minus: object = None              # the key of the step "-" takes away
    plus: object = None               # (command, params) of "+" / "Buy"
    buy: bool = False                 # plus is "Buy" (a thing without steps)
    cross: object = None              # the key of the step the cross takes away
    menu: tuple = ()                  # ((text, command, params) or (text, "remove", key), ...): the tier of a skill
    pick: object = None               # (wid, slot): a weapon mastery bonus to choose
    group: str = ""                   # a sub-title of the tile
    ref: str = ""                     # what the gifts of the GM on this row stand on (creation_gifts.py)
    gift: object = None               # (command, params) of the button with the gift; None = the one of "plus"

    def given(self):
        return self.gift or self.plus


def tiles():
    return cr.data()["tiles"]


def tile_ids():
    return tuple(t["id"] for t in tiles())


def _tile_of_command(command):
    return next((t["id"] for t in tiles() if command in t.get("commands", ())), "")


def tile_of_training(session, tid):
    """The tile of a catalog training (shipped or own): its purchase command, its own id, else the last tile."""
    entry = ui_data.catalog_entry(session, "trainings", tid) or {}
    return (_tile_of_command(entry.get("purchase", ""))
            or next((t["id"] for t in tiles() if tid in t.get("trainings", ())), cr.data()["other_tile"]))


def tile_of(session, step):
    """The tile a choice belongs to ("" = none: a choice of the race or the class, a thing)."""
    cmd, params = step["cmd"], step["params"]
    if step["section"] == cr.THINGS:
        return ""
    if cmd in ("catalog_buy", "catalog_add", "pack_buy", "pack_add"):
        kind, eid = params.get("take", ("", ""))
        if kind == "trainings":
            return tile_of_training(session, eid)
        ref = "%s:%s" % (kind, eid)
        return (next((t["id"] for t in tiles() if ref in t.get("entries", ())), "")
                or next((t["id"] for t in tiles() if kind in t.get("kinds", ())), ""))
    return _tile_of_command(cmd)


# ------------------------------------------------------------------ names

def label(tr, key, fallback):
    text = tr(key)
    return fallback if text == key else text


def skill_name(tr, name):
    family, _, sub = name.partition(":")
    return label(tr, "skill." + family, family) + ": " + sub if sub else label(tr, "skill." + name, name)


def entry_name(session, kind, eid):
    entry = ui_data.catalog_entry(session, kind, eid) or {}
    return str(entry.get("name") or eid)


def step_label(tr, session, step):
    """What a choice is, in words (the receipt and the refused lines)."""
    cmd, params, ch = step["cmd"], step["params"], session.character
    if params.get("take"):
        return entry_name(session, *params["take"])
    name = ""
    if cmd == "buy_ability":
        name = tr("stat." + params.get("name", "str"))
    elif cmd in ("buy_skill_rank", "promote_skill"):
        name = skill_name(tr, params.get("name", ""))
        if cmd == "promote_skill":
            name += " (%s)" % tr("tier." + params.get("to_tier", "advanced")).lower()
    elif cmd in ("buy_weapon_grade", "buy_combat_basics", SET_LEVEL):
        name = mastery_data.group_name(session, params.get("wid", ""))
        if cmd == SET_LEVEL:
            name += ": " + tr("mastery.level.%d" % int(params.get("grades") or 0))
    elif cmd == "buy_language":
        name = params.get("title") or params.get("lid", "")
    elif cmd == "make_language_native":
        name = next((x.name for x in ch.languages if x.lid == params.get("lid")), str(params.get("lid", "")))
    elif cmd == "buy_item_qualification":
        iid = params.get("iid")
        name = next((x.name for x in ch.items if x.iid == iid), "")
    elif cmd == "add_own_ability":
        name = params.get("title", "")
    else:
        name = str(params.get("name", ""))
    return tr("creation.step." + cmd, name=name)


# ------------------------------------------------------------------ helpers of the rows

def _steps(session, command, **match):
    """The accepted steps of a command whose params match, in the order taken."""
    out = []
    for s in session.draft["steps"]:
        r = session.result(s["key"])
        if s["cmd"] == command and r is not None and r.ok and all(s["params"].get(k) == v for k, v in match.items()):
            out.append(s)
    return out


def _last_key(session, command, **match):
    found = _steps(session, command, **match)
    return found[-1]["key"] if found else None


def made_by(session, collection, record_id):
    """The step that made the record with this id, or None (free from the race / the class)."""
    for s in session.draft["steps"]:
        r = session.result(s["key"])
        if r is not None and record_id in r.made.get(collection, ()):
            return s
    return None


def _ref(collection, oid):
    return "%s:%s" % (collection, oid)


def gifts_of(session, row):
    """The gifts that stand on a row, in the order given."""
    return creation_gifts.on(session, row.ref)


def _price(session, command, params):
    return pu.price_of(session.character, command, params)


TEMPLATE = "template"
BROUGHT = ("race:", "class:", TEMPLATE + ":")
GROUPS = {"race": "creation.group_race", "class": "creation.group_class", TEMPLATE: "template.title"}


def source_mark(tr, source):
    head = source.split(":", 1)[0]
    if head == TEMPLATE:
        return tr("template.mark")
    if head in (FREE_RACE, FREE_CLASS):
        return tr("creation.free_from_" + head)
    return ""


# ------------------------------------------------------------------ the tiles

def _weapons(tr, s):
    ch, out = s.character, []
    for wid, name, level, text, _next, free_slots, _open in mastery_data.rows(s):
        if not level and _last_key(s, "buy_weapon_grade", wid=wid) is None:
            continue
        params = mastery_data.node_params(s, wid)
        node = next((e for e in ch.weapons if e.weapon.name == wid), None)
        picks = [mastery_pick_text(tr, p) for p in (node.picks if node else ())]
        picks += list(mastery_data.taken_texts(s, wid).values())     # package 85: "... from the style X"
        given = any(a.kind == tpl.GROUP and a.value == wid for t in ch.templates for a in t.asks)
        out.append(Row(name, mark=tr("template.mark") if given else "", state=tr("creation.weapon_level", level=level, name=text), detail=", ".join(picks),
                       price=_price(s, "buy_weapon_grade", params), plus=("buy_weapon_grade", params),
                       minus=_last_key(s, "buy_weapon_grade", wid=wid) or _last_key(s, "buy_combat_basics", wid=wid)
                       or _last_key(s, SET_LEVEL, wid=wid), ref=_ref("weapons", wid), gift=("buy_weapon_grade", params),
                       pick=(wid, len(picks)) if free_slots else None))
    for grade, command in (("shield_grade", "buy_shield_grade"), ("armor_grade", "buy_armor_grade")):
        have = grades.grade(ch, gw.OF_COMMAND[command])      # package 87A2: a given one counts too
        price = _price(s, command, {})
        out.append(Row(tr("creation." + grade), state=gw.of_command(tr, ch, command),
                       price=price, plus=(command, {}) if price is not None else None, buy=not have or have == "none",
                       minus=_last_key(s, command), ref=grade, gift=(command, {})))
    return out


def mastery_pick_text(tr, pick):
    bonus = getattr(pick, "bonus", pick)
    return label(tr, "mastery.bonus." + str(bonus), str(bonus))


def skill_detail(tr, s, skill):
    """"rank 1, Strength +2, race +4": the parts of the bonus (the Sources of the skill)."""
    from wp.app import number_tips as nt
    rows = s.view("sources", number="skill:" + skill.name)["rows"]
    parts = ["%s %+d" % (nt.row_name(tr, s, r), r["value"]) for r in rows if r.get("counted", True) and r["value"]]
    return ", ".join(parts)


def _tier_menu(tr, s, skill):
    out = []
    at = TIERS.index(skill.tier)
    for to in TIERS[at + 1:]:
        price = _price(s, "promote_skill", {"name": skill.name, "to_tier": to})
        if price is not None:
            out.append((tr("creation.tier_up", tier=tr("tier." + to), price=price), "promote_skill",
                        {"name": skill.name, "to_tier": to}))
            out.append((tr("creation.tier_gift", tier=tr("tier." + to)), "gift",
                        {"do": "promote_skill", "params": {"name": skill.name, "to_tier": to}}))
    for step in reversed(_steps(s, "promote_skill", name=skill.name)[-1:]):
        out.append((tr("creation.tier_back", price=s.result(step["key"]).cost), "remove", step["key"]))
    return tuple(out)


def _skills(tr, s):
    out, given = [], {name for name, _tier in tpl.skill_tiers(s.character)}
    from wp.model import ability_choice as ach
    for skill, (name, tier, ranks, bonus) in zip(ach.skills(s.character), s.view("skills")):
        price = _price(s, "buy_skill_rank", {"name": name})
        taken = made_by_skill(s, name)
        out.append(Row(skill_name(tr, name), mark=tr("tier." + tier).lower() + (", " + tr("template.mark") if name in given else ""), value="%+d" % bonus,
                       detail=skill_detail(tr, s, skill), price=price,
                       plus=("buy_skill_rank", {"name": name}) if price is not None else None,
                       gift=("buy_skill_rank", {"name": name}),       # package 87B: at the end it is grey and says why
                       minus=_last_key(s, "buy_skill_rank", name=name), menu=_tier_menu(tr, s, skill), cross=taken,
                       ref=_ref("skills", name)))
    return out


def made_by_skill(s, name):
    """The key of the choice that put this skill on the sheet, or None (a starting skill, a free one)."""
    for step in s.draft["steps"]:
        take = step["params"].get("take")
        if take and take[0] == "skills":
            sub = step["params"].get("sub", "")
            if name == (take[1] + ":" + sub if sub else take[1]):
                return step["key"]
    return None


def illiterate(s):
    """True where the rule set starts illiterate and the character has not bought letters."""
    rules = cr.rule_data(s.draft["rules"])
    return not rules["literate"] and not any(f.fid == cr.data()["literacy_feat"] for f in s.character.feats)


def _languages(tr, s):
    out, ch = [], s.character
    for lg in ch.languages:
        step = made_by(s, "languages", lg.lid)
        native = _price(s, "make_language_native", {"lid": lg.lid}) if not lg.native else None
        out.append(Row(lg.name, state=tr("creation.native") if lg.native else "",
                       mark="" if step else tr("creation.free"), cross=step["key"] if step else None,
                       ref=_ref("languages", lg.lid),
                       menu=((tr("creation.make_native", price=native), "make_language_native", {"lid": lg.lid}),
                             (tr("creation.native_gift"), "gift", {"do": "make_language_native", "params": {"lid": lg.lid}}))
                       if native is not None else ()))
    if not cr.rule_data(s.draft["rules"])["literate"]:
        fid = cr.data()["literacy_feat"]
        if illiterate(s):
            entry = ui_data.take_params(s, "feats", fid)
            price = entry["entry"].get("cost") if entry else None
            out.append(Row(tr("creation.literacy"), state=tr("creation.illiterate"), price=price, buy=True,
                           plus=("catalog_buy", entry) if entry else None))
        else:
            step = made_by(s, "feats", fid)
            out.append(Row(tr("creation.literacy"), state=tr("creation.literate"), ref=_ref("feats", fid),
                           cross=step["key"] if step else None))
    return out


def _picked_feat(ch, f):
    """A feat the player chose for a template stands among the feats."""
    return any(a.kind == tpl.FEAT and a.value == f.fid for t in ch.templates for a in t.asks)


def _feats(tr, s):
    out, ch = [], s.character
    for f in ch.feats:
        if f.source.startswith(BROUGHT) and not _picked_feat(ch, f) or f.fid == cr.data()["literacy_feat"]:
            continue
        step = made_by(s, "feats", f.fid)
        out.append(Row(f.title or f.fid, state=tr("creation.stance") if f.is_stance else "", detail=short(f.text),
                       mark="" if step else source_mark(tr, f.source) or tr("creation.free"), ref=_ref("feats", f.fid),
                       cross=step["key"] if step else None))
    for m in ch.maneuvers:
        step = made_by(s, "maneuvers", m.mid)
        out.append(Row(m.name, state=tr("creation.maneuver"), ref=_ref("maneuvers", m.mid), cross=step["key"] if step else None,
                       mark="" if step else tr("creation.free")))
    return out


def short(text, most=90):
    line = str(text or "").strip().split("\n")[0]
    return line if len(line) <= most else line[:most].rsplit(" ", 1)[0] + " ..."


def _abilities(tr, s):
    out, ch = [], s.character
    for f in ch.feats:
        step = made_by(s, "feats", f.fid)
        written = f.source == "own" and step is not None and step["cmd"] == "add_own_ability"
        if not written and (not f.source.startswith(BROUGHT) or _picked_feat(ch, f)):
            continue
        cost = s.result(step["key"]).cost if step else 0
        given = bool(step and step.get("gm"))
        # a free choice of the race or the class is changed in its own step; a written one is removed here too
        cross = step["key"] if step and (cost or written or not step["of"] or given) else None
        state = tr("creation.from_level", level=f.class_level) if written and f.class_level > ch.level else ""
        out.append(Row(f.title or f.fid, detail=short(f.text), cross=cross, state=state,
                       mark="" if cost or written or given else source_mark(tr, f.source), ref=_ref("feats", f.fid),
                       group=tr(GROUPS.get(f.source.split(":", 1)[0], "creation.group_class"))))
    out.sort(key=lambda r: r.group != tr("creation.group_race"))
    prof = _last_key(s, "buy_professionalism")
    if ch.professionalism:
        out.append(Row(tr("creation.professionalism"), value=str(ch.professionalism), cross=prof,
                       ref="professionalism"))
    return out


def _magic(tr, s):
    out, ch = [], s.character
    for sp in ch.spells:
        step = made_by(s, "spells", sp.spid)
        cost = "" if sp.mana_cost is None else tr("creation.mana_cost", n=sp.mana_cost)
        out.append(Row(sp.name, state=", ".join(x for x in (tr("creation.circle", n=sp.circle), cost) if x),
                       detail=", ".join(u.name for u in sp.upgrades), ref=_ref("spells", sp.spid), cross=step["key"] if step else None,
                       mark="" if step else tr("creation.free")))
        for u in _steps(s, "buy_spell_upgrade"):
            if u["params"].get("spid") == sp.spid:
                out.append(Row("   + " + u["params"].get("name", ""), cross=u["key"]))
    return out


def _body(tr, s):
    out, ch = [], s.character
    view = s.view("sheet")["abilities"]
    for a in ABILITIES:
        price = _price(s, "buy_ability", {"name": a})
        bought = len(_steps(s, "buy_ability", name=a))
        shown = str(view[a][0]) if not bought else "%d \u2192 %d" % (view[a][0] - bought, view[a][0])
        out.append(Row(tr("stat." + a), value=shown, price=price, plus=("buy_ability", {"name": a}),
                       state=tr("creation.bought_plus", n=bought) if bought else "",
                       minus=_last_key(s, "buy_ability", name=a), ref=_ref("abilities", a)))
    res = s.view("resources")
    for title, command, value in (("creation.hp", "buy_hp", res["hp"]["max"]),
                                  ("creation.reaction", "buy_reaction", res["reactions"]["max"])):
        price = _price(s, command, {})
        out.append(Row(tr(title), value=str(value), price=price, plus=(command, {}) if price is not None else None,
                       minus=_last_key(s, command), ref="hp" if command == "buy_hp" else "reactions",
                       gift=(command, {})))
    for step in s.draft["steps"]:
        take = step["params"].get("take")
        if take and take[0] == "trainings" and tile_of_training(s, take[1]) == "body" and s.result(step["key"]).ok:
            out.append(Row(entry_name(s, *take), cross=step["key"], ref=_ref("trainings", take[1])))
    return out


def _step_ref(step):
    """The record of a history choice a gift stands on: a course, a training, a qualification."""
    p = step["params"]
    if step["cmd"] == "buy_attention_course":
        return "course:" + p.get("exchange", "")
    if p.get("take"):
        return _ref(*p["take"])
    return _ref("items", p["iid"]) if step["cmd"] == "buy_item_qualification" and isinstance(p.get("iid"), str) else ""


def _history(tr, s):
    out, ch = [], s.character
    for seed in ch.seeds:
        step = made_by(s, "seeds", seed.sid)
        price = _price(s, "sprout_seed", {"seed_id": seed.sid}) if not seed.sprouted else None
        out.append(Row(seed.name, state=tr("creation.seed_sprouted" if seed.sprouted else "creation.seed"),
                       price=price, plus=("sprout_seed", {"seed_id": seed.sid}) if price is not None else None,
                       gift=None if seed.sprouted else ("sprout_seed", {"seed_id": seed.sid}),
                       buy=True, cross=step["key"] if step else None, ref=_ref("seeds", seed.sid)))
    if ch.base_slots:
        out.append(Row(tr("creation.base_slots"), value=str(ch.base_slots), minus=_last_key(s, "buy_base_slot"),
                       ref="base_slots", price=_price(s, "buy_base_slot", {}), plus=("buy_base_slot", {})))
    for step in s.draft["steps"]:
        if step["section"] != cr.THINGS and tile_of(s, step) == "history" and s.result(step["key"]).ok:
            if step["cmd"] not in ("buy_seed", "buy_base_slot", "sprout_seed"):
                out.append(Row(step_label(tr, s, step), cross=step["key"], ref=_step_ref(step)))
    return out


BUILDERS = {"weapons": _weapons, "skills": _skills, "languages": _languages, "feats": _feats, "abilities": _abilities,
            "magic": _magic, "body": _body, "history": _history}


def rows(tr, session, tile):
    with rd.using(session.character):
        return BUILDERS[tile](tr, session)


def is_caster(ch):
    from wp.model import classes as klass
    with rd.using(ch):
        return bool(klass.spellbook(ch) or klass.mana(ch) > 0 or (klass.info(ch) and klass.info(ch).caster))


def order(session):
    """The tiles, what matters for the class first."""
    ids = tile_ids()
    first = tuple(cr.data()["caster_first"]) if is_caster(session.character) else ()
    return first + tuple(t for t in ids if t not in first)


# ------------------------------------------------------------------ the purse and the receipt

def receipt(tr, session):
    """((tile, ((key, label, price, refusal or None), ...), sum), ...) of the choices that cost or could not be."""
    lines = {t: [] for t in order(session)}
    for step in session.draft["steps"]:
        if step["section"] == cr.THINGS:
            continue
        r = session.result(step["key"])
        if r.ok and not r.cost:
            continue
        tile = tile_of(session, step) or ("abilities" if step["of"] else cr.data()["other_tile"])
        lines.setdefault(tile, []).append((step["key"], step_label(tr, session, step), r.cost,
                                           None if r.ok else r))
    return tuple((t, tuple(v), sum(x[2] for x in v)) for t, v in lines.items() if v)


def spent(tr, session):
    """{tile: training spent in it}."""
    return {tile: total for tile, _lines, total in receipt(tr, session) if total}


def race_name(tr, session, draft):
    rid = draft["race"].get("id")
    if rid:
        return entry_name(session, "packs", rid)
    return draft["race"].get("own") or tr("creation.no_race")


def class_name(tr, session, draft):
    cid = draft["class"].get("id")
    if cid == "own_class":
        return draft["class"].get("own", {}).get("name") or tr("creation.own_class")
    return entry_name(session, "classes", cid) if cid else tr("creation.no_class")
