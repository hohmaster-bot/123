"""The draft of a new character (package 82, RULES/creation.md, ARCH/creation.md). Qt-free.

A draft is plain data: a LIST OF CHOICES, never a changed character. build(draft, session) makes the Character from
nothing by running the SAME commands the program uses, so no price and no number is counted a second time.

A step = {"key": int, "cmd": command id, "params": {...}, "of": "" | "race:<id>" | "class:<id>",
"section": "" | "things", "gm": true when the GM gives it (wp/app/creation_gifts.py)}. A catalog entry is kept by its id ({"take": [kind, id]}) and read from the catalog at
every build; a value that names a record an earlier step made (an item, a spell ...) is {"$ref": [key, collection, n]}.
A refused step stays in the draft, gives nothing and costs nothing (Built.results says why).
"""
import copy
import io
import json
import os
from dataclasses import dataclass, field, replace

from wp import version
from wp.app import creation_gifts as gifts
from wp.app import ui_data
from wp.catalog import store as cs
from wp.commands import CommandError
from wp.commands import dispatch as character_dispatch
from wp.commands import journal
from wp.core import training as tr
from wp.model import classes as klass
from wp.model import factory
from wp.model.character import ABILITIES, NAMED
from wp.rules_data import rules as rd

DATA_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "rules_data", "creation.json")
NOTES_KIND = "story"
STORY_NAME = 40                        # letters of the first line that name a story without a name
THINGS = "things"
OTHER_RACE, OTHER_CLASS = "creation_other_race", "creation_other_class"
NOT_IN_CATALOG, NEEDS_STEP = "creation_not_in_catalog", "creation_needs_step"
TYPED = ("bab", "fort", "ref", "will")      # typed only where the class has no growth of its own
CLASS_NUMBERS = ("bab", "fort", "ref", "will", "caster", "mana")
MADE = (("items", "iid"), ("spells", "spid"), ("maneuvers", "mid"), ("seeds", "sid"), ("languages", "lid"),
        ("feats", "fid"), ("statuses", "sid"))


def data():
    """rules_data/creation.json (read once)."""
    global _DATA
    if _DATA is None:
        with io.open(DATA_PATH, encoding="utf-8") as f:
            _DATA = json.load(f)
    return _DATA


_DATA = None


def rule_data(rules):
    """The numbers of a rule set; an own rule set starts like the default one of the others."""
    return data()["rules"].get(rules) or data()["rules"]["classic"]


def offered(ch, kind, eid):
    """Package 83 A11: letters are a rule of Ranniag only. Where everybody reads, the training "Literacy" is offered
    nowhere; a character who has it keeps it."""
    return not (kind == "feats" and eid == data()["literacy_feat"] and rule_data(ch.mechanics.mid)["literate"])


def new_draft(rules="", name=""):
    rules = rules or data()["default_rules"]
    per = rule_data(rules)
    return {"app": version.VERSION, "name": name, "rules": rules, "level": 1,
            "scores": {a: data()["start_score"] for a in ABILITIES}, "rolled": "", "hp_rolls": [],
            "training": per["training"], "money": per["money"], "notes": "",
            "race": {"id": "", "own": ""}, "class": {"id": "", "own": {}}, "steps": [], "counter": 0,
            "templates": {}, "template_choices": {},          # package 87C: {group: {"id", "tier"}}, {id: {ask: {"value", "label"}}}
            "drives": [], "quirks": [], "stories": [], "orgs": [], "food": {"count": 0, "weight_l": 0.0}}


def set_rules(draft, rules):
    """Another rule set: its starting training and money, unless the player typed others."""
    old, new = rule_data(draft["rules"]), rule_data(rules)
    for key in ("training", "money"):
        if draft[key] == old[key]:
            draft[key] = new[key]
    draft["rules"] = rules


def level_training(level):
    """What the level-ups of a new character above level 1 bring (progression.md: 100 x the new level)."""
    return sum(tr.level_up_training(n) for n in range(2, int(level) + 1))


# ------------------------------------------------------------------ recording a step

def plain(value):
    return json.loads(json.dumps(value, default=_jsonable))


def _jsonable(v):
    if hasattr(v, "items"):
        return dict(v)
    if isinstance(v, (set, frozenset, tuple)):
        return list(v)
    raise TypeError("not a draft value: %r" % (v,))


def pack_params(command, params):
    """params of a take command -> the stored form (the entry by its id)."""
    out = dict(params)
    if command in ("pack_buy", "pack_add") and out.get("pack"):
        out["take"] = ["packs", out.pop("pack")["id"]]
        out.pop("entries", None)
        out.pop("grants", None)
    elif command in ("catalog_buy", "catalog_add") and out.get("entry"):
        out["take"] = [out.pop("kind"), out.pop("entry")["id"]]
        for k in ("grants", "levels", "parents", "statuses"):
            out.pop(k, None)
    return plain(out)


def unpack_params(command, params, session):
    """The stored form -> the parameters of the command, read from the catalogs now; None = not in the catalog."""
    out = copy.deepcopy(params)
    take = out.pop("take", None)
    if take is None:
        return out
    got = ui_data.take_params(session, take[0], take[1])
    if got is None:
        return None
    out.update(got)
    return out


def owner_of(params):
    """"race:<id>" / "class:<id>" of a race or class ability being taken (params before pack_params): it goes away
    with its race or class. "" for everything else."""
    entry, kind = params.get("entry") or {}, params.get("kind")
    if kind == "race_abilities" and entry.get("race"):
        return "race:" + entry["race"]
    if kind == "class_abilities" and entry.get("class"):
        return "class:" + entry["class"]
    return ""


def add_step(draft, command, params, of="", section="", gm=False):
    """Append a choice; returns its key."""
    draft["counter"] = draft.get("counter", 0) + 1
    step = {"key": draft["counter"], "cmd": command, "params": params, "of": of, "section": section}
    draft["steps"].append(dict(step, gm=True) if gm else step)
    return draft["counter"]


def remove_step(draft, key):
    draft["steps"] = [s for s in draft["steps"] if s["key"] != key]


def step_of(draft, key):
    return next((s for s in draft["steps"] if s["key"] == key), None)


def _refs(value):
    if isinstance(value, dict):
        if "$ref" in value:
            return [value["$ref"][0]]
        return [k for v in value.values() for k in _refs(v)]
    if isinstance(value, list):
        return [k for v in value for k in _refs(v)]
    return []


def _resolve(value, made):
    """$ref values -> the ids this build gave; KeyError when the step that made the record made nothing."""
    if isinstance(value, dict):
        if "$ref" in value:
            key, coll, n = value["$ref"]
            return made[key][coll][n]
        return {k: _resolve(v, made) for k, v in value.items()}
    if isinstance(value, list):
        return [_resolve(v, made) for v in value]
    return value


def to_refs(params, made, command=""):
    """An id a step of this draft made -> {"$ref": ...}, so that it follows the step at the next build."""
    back = {i: {"$ref": [key, coll, n]} for key, colls in made.items() for coll, found in colls.items()
            for n, i in enumerate(found)}
    if command == "set_ability_choice":              # package 87A2: the chosen weapon is a thing of this draft
        weapon = back.get(params.get("value"))
        if weapon is not None and weapon["$ref"][1] == "items":
            params = dict(params, value=weapon)

    def walk(name, v):
        if isinstance(v, dict):
            return {k: walk(k, x) for k, x in v.items()}
        if isinstance(v, list):
            return [walk(name, x) for x in v]
        if name in ("iid", "spid", "mid", "seed_id", "lid", "fid", "sid") and v in back:
            return back[v]
        return v
    return {k: walk(k, v) for k, v in params.items()}


# ------------------------------------------------------------------ build

@dataclass
class StepResult:
    ok: bool = True
    reason: str = ""
    params: dict = field(default_factory=dict)
    cost: int = 0                      # training spent
    money: float = 0                   # money spent
    info: dict = field(default_factory=dict)
    made: dict = field(default_factory=dict)


@dataclass
class Built:
    character: object
    results: dict                      # step key -> StepResult
    failed: list                       # (command, reason, params) of a choice outside the steps (race, class ...)

    def refused(self):
        return [k for k, r in self.results.items() if not r.ok]


class _Run:
    def __init__(self):
        self.ch = factory.new_character()
        self.failed = []

    def do(self, command, **params):
        """A command on the character; a refusal is kept and nothing changes."""
        try:
            done = character_dispatch(self.ch, command, **params)
        except CommandError as e:
            self.failed.append((command, e.reason, dict(e.params)))
            return None
        self.ch = done.state
        return done


def _ids(ch):
    return {coll: [getattr(r, key) for r in getattr(ch, coll)] for coll, key in MADE}


def _templates(run, draft, session):
    """Package 87C S2: the family and the order, with the choices made for them; a rule set without templates gives nothing
    and takes nothing, the choice stays in the draft."""
    from wp.app import template_data as td
    for group in td.GROUPS:
        pick = draft.get("templates", {}).get(group) or {}
        if not pick.get("id"):
            continue
        params = td.take_params(session, pick["id"], pick.get("tier", ""), draft["rules"])
        if params is None:
            run.failed.append(("take_template", td.NO_TEMPLATES, {"values": (pick["id"],)}))
            continue
        if run.do("take_template", **params) is None:
            continue
        for key, got in draft.get("template_choices", {}).get(pick["id"], {}).items():
            if any(a.key == key for t in run.ch.templates if t.tid == pick["id"] for a in t.asks):
                run.do("choose_template", **td.choice_params(session, run.ch, pick["id"], key, got.get("value", ""), got.get("label", "")))


def _own_choices(run, draft, session):
    """Package 88: the free choices of what a class ability just brought (each once, right after it came)."""
    from wp.app import template_data as td
    mine = {p.get("id") for p in draft.get("templates", {}).values()}
    for tid, rows in draft.get("template_choices", {}).items():
        t = next((x for x in run.ch.templates if x.tid == tid), None)
        if tid in mine or t is None:
            continue
        for a in t.asks:
            got = rows.get(a.key) or {}
            if got.get("value") and not a.value:
                run.do("choose_template", **td.choice_params(session, run.ch, tid, a.key, got["value"], got.get("label", "")))


def _race(run, draft, session):
    race = draft["race"]
    if race.get("id"):
        got = ui_data.take_params(session, "packs", race["id"])
        if got is None:
            run.failed.append(("pack_add", NOT_IN_CATALOG, {"values": (race["id"],)}))
        else:
            run.do("pack_add", **got)
    elif race.get("own"):
        run.do("set_race_name", name=race["own"])


def level_packs(session, cid, level):
    """The pack ids of the class levels the character has."""
    return [p for p in ("%s_%d" % (cid, n) for n in range(1, int(level) + 1))
            if ui_data.catalog_entry(session, "packs", p) is not None]


def _class(run, draft, session):
    choice = draft["class"]
    cid = choice.get("id", "")
    if cid == "own_class":
        own = choice.get("own", {})
        grown = {k: own[k] for k in ("bab_growth", "saves") if own.get(k)}       # package 102, A3: chosen; an older draft has typed numbers
        if run.do("set_own_class", name=own.get("name", ""), **grown) is None:
            return
        _class_numbers(run, {k: v for k, v in own.items() if not grown or k not in TYPED})
        if own.get("hit_die"):
            run.do("edit_sheet", hit_die=int(own["hit_die"]))
            die = klass.hit_die(run.ch)
            run.do("edit_sheet", hp_rolls=(die,) + tuple(run.ch.hp_rolls[1:]))
    elif cid:
        entry = ui_data.catalog_entry(session, "classes", cid)
        if entry is None:
            run.failed.append(("set_class", NOT_IN_CATALOG, {"values": (cid,)}))
        else:
            run.do("set_class", class_id=cid, catalog={cid: entry})
            _class_numbers(run, {k: v for k, v in choice.get("own", {}).items() if entry.get("typed_numbers") or k not in TYPED})


def _class_numbers(run, own):
    """The numbers the player copies from the table of the class (D-C1)."""
    numbers = {k: own[k] for k in CLASS_NUMBERS if own.get(k) not in (None, "", 0)}
    if numbers and run.ch.class_id:
        run.do("set_class_numbers", **numbers)


def _level(run, draft):
    level = max(1, int(draft["level"]))
    die = klass.hit_die(run.ch)
    rolls = [int(v) for v in draft.get("hp_rolls", ())[:level - 1] if v]
    run.do("edit_sheet", level=level, hp_rolls=(die,) + tuple(rolls))


def _order(draft, step):
    """0: a choice of the race or the class; 1: training; 2: things; 3: training spent on a thing of this draft. In each
    part the gifts of the GM come first (package 87A2 B2), unless a gift stands on something bought."""
    if step["cmd"] == gifts.GIVE_POINTS:         # the purse is full before anything is paid (package 87B)
        return -1, 0
    things = {s["key"] for s in draft["steps"] if s["section"] == THINGS}
    refs = set(_refs(step["params"]))
    named = str(step["params"].get("wid", "")).startswith(NAMED)
    if step["section"] != THINGS and (things & refs or named):
        part = 3
    else:
        part = 0 if step["of"] else 2 if step["section"] == THINGS else 1
    paid = {s["key"] for s in draft["steps"] if not s.get("gm")}
    return part, 0 if step.get("gm") and not (paid - things) & refs else 1


def _apply(run, draft, step, session, made):
    of = step["of"]
    if of:
        what, _, rid = of.partition(":")
        current = draft["race"].get("id") if what == "race" else draft["class"].get("id")
        if rid != current:
            return StepResult(False, OTHER_RACE if what == "race" else OTHER_CLASS, {"values": (rid,)})
    try:
        params = _resolve(step["params"], made)
    except (KeyError, IndexError):
        return StepResult(False, NEEDS_STEP)
    params = unpack_params(step["cmd"], params, session)
    if params is None:
        return StepResult(False, NOT_IN_CATALOG, {"values": (str(step["params"]["take"][1]),)})
    before = run.ch
    ids_before = _ids(before)
    try:
        if step.get("gm"):
            run.ch, info = gifts.run(run.ch, step["cmd"], params)
        else:
            done = character_dispatch(run.ch, step["cmd"], **params)
            run.ch, info = done.state, dict(done.info)
    except CommandError as e:
        return StepResult(False, e.reason, dict(e.params))
    new = {coll: [i for i in found if i not in ids_before[coll]] for coll, found in _ids(run.ch).items()}
    return StepResult(cost=max(0, before.training - run.ch.training), money=max(0, before.coins - run.ch.coins),
                      info=info, made=new)


def _story(run, draft, session):
    for o in draft.get("orgs", ()):            # package 84: the brands taken in the step "History", with their ticks
        entry = ui_data.catalog_entry(session, "organizations", o.get("id", ""))
        taken = run.do("take_org", entry=entry) if entry is not None else None
        for lid in o.get("ticked", ()) if taken is not None else ():
            run.do("tick_org_line", oid=taken.info["oid"], lid=lid, on=True)
    for d in draft.get("drives", ()):
        run.do("add_drive", **d)
    for q in draft.get("quirks", ()):
        run.do("add_note", kind="quirk", name=q.get("name", ""), text=q.get("text", ""))
    for q in draft.get("stories", ()):         # package 102, A10: as many as he likes
        if q.get("name") or q.get("text"):
            run.do("add_note", kind="story", name=q.get("name") or q["text"].split("\n")[0][:STORY_NAME], text=q.get("text", ""))


def _start_cards(run, draft, session):
    """Package 93 5.3: the start things of the rule set (the fist of Ranniag instead of the common one)."""
    mine = {e["instead_of"]: e["id"] for e, _layer in cs.merged(session.catalog("weapons"))
            if e.get("instead_of") and e.get("module") == draft["rules"]}
    for it in run.ch.items:
        if it.wkind in mine:
            got = ui_data.take_params(session, "weapons", mine[it.wkind])
            run.do("start_card", iid=it.iid, entry=got["entry"], levels=got.get("levels"))


def build(draft, session, notes_title="", at=""):
    """-> Built: the character of the draft. notes_title: the name of the note the free notes go to."""
    run = _Run()
    results = {}
    with journal.stamped(at):
        entry = ui_data.catalog_entry(session, "mechanics", draft["rules"])
        if entry is not None:
            run.do("catalog_add", kind="mechanics", entry=entry, grants=[])
            _start_cards(run, draft, session)
        if draft["name"].strip():
            run.do("set_character_name", name=draft["name"].strip())
        for a in ABILITIES:
            run.do("edit_ability", name=a, base=int(draft["scores"].get(a, data()["start_score"])))
        _templates(run, draft, session)
        _race(run, draft, session)
        _class(run, draft, session)
        _level(run, draft)
        cid = draft["class"].get("id", "")
        if cid and cid != "own_class":
            for pid in level_packs(session, cid, run.ch.level):
                got = ui_data.take_params(session, "packs", pid)
                run.do("pack_add", **got)
        _own_choices(run, draft, session)
        run.do("edit_sheet", training=int(draft["training"]))
        run.do("set_money", value=draft["money"])
        made = {}
        for step in sorted(draft["steps"], key=lambda s: _order(draft, s)):
            res = results[step["key"]] = _apply(run, draft, step, session, made)
            made[step["key"]] = res.made
            _own_choices(run, draft, session)
        _story(run, draft, session)
        if draft.get("notes", "").strip() and notes_title:
            run.do("add_note", kind=NOTES_KIND, name=notes_title, text=draft["notes"].strip())
        food = draft.get("food", {})
        if food.get("count"):                  # beside what was bought in a shop (package 93 5.6)
            run.do("set_food", count=run.ch.food_count + food["count"], weight_l=food.get("weight_l", 0.0))
    return Built(run.ch, results, run.failed)


def made_by(built):
    """{step key: {collection: [ids]}} of a build (for to_refs)."""
    return {k: r.made for k, r in built.results.items() if r.made}


def finished(ch, race, cls, at):
    """The character as "Create" gives it: full resources, no training left, one journal line with the time `at`."""
    with journal.stamped(at):
        return character_dispatch(full(ch), "mark_created", race=race, cls=cls).state


def full(ch):
    """A ready character: every resource full (the long rest of the rules: balance, BP, mana, slots, charges) and
    HP at its maximum."""
    from wp.model import derived_view as dv
    ch = character_dispatch(ch, "long_rest").state
    with rd.using(ch):
        return replace(ch, hp_current=dv.hp_max(ch))
