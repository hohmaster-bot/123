"""The creation window without Qt (package 82): the choices a race and a class ask, the hints for a beginner, the
marks of the steps, what is still open, and what the last change did to the numbers."""
from wp.app import creation as cr
from wp.app import creation_rows as rows
from wp.app import module_view as mv
from wp.app import ui_data
from wp.catalog import store as cs
from wp.model import ability_choice as ach
from wp.model import class_view
from wp.model.character import ABILITIES
from wp.rules_data import rules as rd

STEPS = ("basics", "race", "class", "training", "history", "things")
EMPTY, DONE, QUESTION = "empty", "done", "question"
NUMBERS = ("hp", "bp", "balance", "ac", "melee", "ranged", "fort", "ref", "will", "spirit", "mana")


def entries(session, kind):
    return [e for e, _layer in cs.merged(session.catalog(kind))]


def drive_points():
    return int(rd.const("drives.start_points"))


def principle_level():
    return int(rd.const("narrative.principle_min_level"))


# ------------------------------------------------------------------ races and classes

def listed(session, kind):
    """The entries a chooser of the creation offers (package 86 F4: those of the chosen modules)."""
    return mv.listed(session, entries(session, kind), kind)


def races(session):
    """((id, name, own: a race of the chosen rule set), ...): the races of the rule set first."""
    mine = session.draft["rules"]
    found = [(e["id"], str(e.get("name") or e["id"]), e.get("module", "") == mine)
             for e in listed(session, "packs") if e.get("pack_kind") == "race"
             or e.get("pack_kind") == "race" and e["id"] == session.draft["race"].get("id")]
    return tuple(sorted(found, key=lambda x: (not x[2], x[1])))


def classes(session):
    """((id, name, sample), ...): the samples at the end. Package 92: those of the rule set, like the races (the classes of Godbound
    stood in the list of Ranniag); the chosen one stays in the list."""
    chosen = (session.draft.get("class") or {}).get("id") if getattr(session, "draft", None) else None
    mine = {e["id"] for e in listed(session, "classes")} | {chosen}
    found = [(e["id"], str(e.get("name") or e["id"]), bool(e.get("sample"))) for e in entries(session, "classes") if e["id"] in mine]
    return tuple(sorted(found, key=lambda x: (x[2], x[1])))


def race_abilities(session, rid):
    """(free: the entries of the race pack, paid: the priced abilities of the race)."""
    pack = ui_data.take_params(session, "packs", rid)
    free = [x["entry"] for x in pack["entries"]] if pack else []
    paid = [e for e in entries(session, "race_abilities") if e.get("race") == rid and e.get("price")]
    return free, paid


def race_trainings(session, rid):
    """The trainings this race opens (package 102, A7): their need is an ability of the race; bought in the step of the training."""
    mine = {"feat:" + e["id"] for e in entries(session, "race_abilities") if e.get("race") == rid} if rid else set()
    return [e for e in entries(session, "trainings") if e.get("unlock") in mine]


def class_abilities(session, cid):
    """The abilities of a class that are not options of a choice group and not professionalism, by level."""
    found = [e for e in entries(session, "class_abilities")
             if e.get("class") == cid and not e.get("group") and int(e.get("level", 1)) > 0]
    return sorted(found, key=lambda e: int(e.get("level", 1)))


def class_groups(session, cid):
    """((group, allowed, ((option id, name, min level, [ability entries], chosen), ...)), ...) of the class."""
    found = {}
    for e in entries(session, "class_abilities"):
        if e.get("class") == cid and e.get("group"):
            options = found.setdefault(e["group"], (e.get("pick", ""), {}))[1]
            options.setdefault(e.get("option") or e["id"], []).append(e)
    have = {class_view.base_id(f) for f in session.character.feats} | {f.fid for f in session.character.feats}
    out = []
    with rd.using(session.character):
        for group, (pick, options) in found.items():
            made = []
            for oid, abilities in options.items():
                pack = ui_data.catalog_entry(session, "packs", oid)
                name = str((pack or abilities[0]).get("name") or oid)
                made.append((oid, name, min(int(a.get("min_level") or 0) for a in abilities), abilities,
                             any(a["id"] in have for a in abilities)))
            out.append((group, class_view.allowed(session.character, pick), tuple(made)))
    return tuple(out)


def option_step(session, oid, last=False):
    """The key of the choice that took this class option (last = the last one of several), or None."""
    for s in reversed(session.draft["steps"]) if last else session.draft["steps"]:
        take = s["params"].get("take")
        if take and take[1] == oid and take[0] in ("packs", "class_abilities"):
            return s["key"]
    return None


def option_command(session, oid):
    """(command, params) that takes a class option (an option pack or one ability)."""
    if ui_data.catalog_entry(session, "packs", oid) is not None:
        return "pack_add", ui_data.take_params(session, "packs", oid)
    return "catalog_add", ui_data.take_params(session, "class_abilities", oid)


def list_word(x):
    """The text key of a word of a list when it is an id the program knows (package 89B), else the word itself."""
    from wp.app import strikes
    return "stat." + x if x in ABILITIES else "damage_type." + x if x in strikes.damage_types() else x


def ability_choices(session, head):
    """((feat id, title, kind, chosen value, ((value, text key or text), ...)), ...) of the race or class abilities
    that ask a choice ("race" / "class")."""
    out = []
    ch = session.character
    for f in ch.feats:
        if f.choice_kind and f.source.startswith(head + ":"):
            values = ([(a, "stat." + a) for a in ABILITIES] if f.choice_kind == "stat"
                      else [(x, list_word(x)) for x, _w in ach.options(ch, "list", f)] if f.choice_kind == "list"
                      else list(ach.options(session.character, f.choice_kind)) if f.choice_kind in ("weapon", "held")
                      else list(ach.options(ch, "skill")))
            out.append((f.fid, f.title or f.fid, f.choice_kind, f.choice, tuple(values)))
    return tuple(out)


def race_hp(session):
    """The max HP the race gives: its race field and what its abilities add to "hp_max"."""
    ch = session.character
    feats = sum(int(e.value) for f in ch.feats if str(f.source).startswith("race:") for e in f.effects
                if e.target == "hp_max" and isinstance(e.value, (int, float)))
    return ch.hp_race + feats


def race_data(session, key):
    """The extra choices of the chosen race of a kind ("one_of" / "copy") from creation.json."""
    rid = session.draft["race"].get("id", "")
    return [c for c in cr.data()["race_choices"].get(rid, ()) if c["kind"] == key]


def one_of_taken(session, choice):
    """The "<kind>:<id>" of the option on the sheet, or ""."""
    have = {f.fid for f in session.character.feats}
    return next((o["entry"] for o in choice["options"] if o["entry"].split(":", 1)[1] in have), "")


def copies(session, choice):
    """{kind: the names of what the holder ability holds} of a "copy" choice."""
    holder = "feat:" + choice["holder"]
    out = {k: [] for k in choice["take"]}
    for s in session.draft["steps"]:
        take = s["params"].get("take")
        if take and take[0] in out and any(f.fid == take[1] and f.held_by == holder for f in session.character.feats):
            out[take[0]].append((s["key"], rows.entry_name(session, *take)))
    return out


def race_open(session):
    """True while a choice of the chosen race has no answer."""
    if any(not value for _f, _t, _k, value, _v in ability_choices(session, "race")):
        return True
    if any(not one_of_taken(session, c) for c in race_data(session, "one_of")):
        return True
    return any(not found for c in race_data(session, "copy") for found in copies(session, c).values())


def class_open(session):
    """The names of what still asks a choice (package 89B: said by name)."""
    asks = [title for _f, title, _k, value, _v in ability_choices(session, "class") if not value]
    cid = session.draft["class"].get("id", "")
    left = [g for g, allowed, options in class_groups(session, cid)
            if allowed is not None and _taken(session, g, options) < allowed] if cid else []
    return tuple(asks) + tuple("*" + g for g in left)


def open_words(tr, session):
    """"The class still asks a choice: Alpha, Inventions"."""
    names = [tr("creation.group." + x[1:]) if x.startswith("*") else x for x in class_open(session)]
    return "%s: %s" % (tr("creation.open.class_choice"), ", ".join(names))


def _taken(session, group, options):
    """How much of a choice group is taken: its options, or their points (package 89B)."""
    from wp.app import options_view as ov
    return ov.group(session, group)["taken"] if group in ov.GROUPS else sum(1 for o in options if o[4])


# ------------------------------------------------------------------ hints and open things

def mastery_penalty():
    return -int(rd.const("weapons.not_qualified_penalty"))


def _no_weapon(session):
    from wp.model import mastery as mst
    with rd.using(session.character):
        return not any(mst.level(session.character, e.weapon.name) for e in session.character.weapons)


def _no_spell(session):
    return rows.is_caster(session.character) and not session.character.spells


HINTS = {"no_weapon_mastery": _no_weapon, "caster_without_spell": _no_spell, "illiterate": rows.illiterate,
         "training_left": lambda s: s.character.training > 0}


def hints(tr, session):
    """((id, text), ...): quiet hints for a beginner, never a block (rules of the hints: creation.json)."""
    left = session.character.training
    return tuple((h["id"], tr("creation.hints." + h["id"], n=mastery_penalty(), left=left))
                 for h in cr.data()["hints"] if HINTS[h["when"]](session))


def drives_left(draft):
    return drive_points() - sum(int(d.get("level", 0)) for d in draft["drives"])


def missing_principles(draft):
    return [d for d in draft["drives"] if int(d.get("level", 0)) >= principle_level() and not d.get("principle")]


def missing_rolls(draft):
    return sum(1 for i in range(int(draft["level"]) - 1) if i >= len(draft["hp_rolls"]) or not draft["hp_rolls"][i])


def things_refused(session):
    return [s for s in session.draft["steps"] if s["section"] == cr.THINGS and not session.result(s["key"]).ok]


def training_refused(session):
    return [s for s in session.draft["steps"] if s["section"] != cr.THINGS and not session.result(s["key"]).ok]


def marks(tr, session):
    """((step id, mark, the words of its tooltip), ...)."""
    d, ch = session.draft, session.character
    out = []

    def add(step, empty, questions):
        questions = [q for q in questions if q]
        if questions:
            out.append((step, QUESTION, "; ".join(questions)))
        else:
            out.append((step, EMPTY if empty else DONE, tr("creation.mark_empty" if empty else "creation.mark_done")))

    add("basics", not d["name"].strip(), [missing_rolls(d) and tr("creation.open.rolls", n=missing_rolls(d))])
    race = d["race"].get("id") or d["race"].get("own")
    add("race", not race, [race and race_open(session) and tr("creation.open.race_choice")])
    cls = d["class"].get("id")
    add("class", not cls, [cls and class_open(session) and open_words(tr, session)])
    refused = training_refused(session)
    add("training", ch.training == d["training"], [free_open(tr, session), refused and tr("creation.open.refused", n=len(refused))])
    story = d["drives"] or d["quirks"]
    add("history", not story, [
        story and drives_left(d) > 0 and tr("creation.open.drives", n=drives_left(d)),
        missing_principles(d) and tr("creation.open.principle")])
    things = [s for s in d["steps"] if s["section"] == cr.THINGS]
    refused = things_refused(session)
    add("things", not things, [refused and tr("creation.open.refused", n=len(refused))])
    return tuple(out)


def free_open(tr, session):
    """Package 87C S3: the free choices of the templates still without an answer, by name; "" = none."""
    from wp.app import template_data as td
    left = td.missing(session)
    return tr("template.open", list=", ".join(left)) if left else ""


def open_items(tr, session):
    """The lines of the question window of "Create": what is open (training left is said first, always)."""
    d, ch = session.draft, session.character
    out = []
    if ch.training > 0:
        out.append(tr("creation.open.training", n=ch.training))
    if not (d["race"].get("id") or d["race"].get("own")):
        out.append(tr("creation.open.no_race"))
    elif race_open(session):
        out.append(tr("creation.open.race_choice"))
    if not d["class"].get("id"):
        out.append(tr("creation.open.no_class"))
    elif class_open(session):
        out.append(open_words(tr, session))
    if drives_left(d) > 0:
        out.append(tr("creation.open.drives", n=drives_left(d)))
    if missing_principles(d):
        out.append(tr("creation.open.principle"))
    if missing_rolls(d):
        out.append(tr("creation.open.rolls", n=missing_rolls(d)))
    if ch.coins:
        out.append(tr("creation.open.money", n=ch.coins))
    out += [x for x in (free_open(tr, session),) if x]
    for s in training_refused(session) + things_refused(session):
        from wp.i18n import i18n
        r = session.result(s["key"])
        out.append(tr("creation.open.refused_line", name=rows.step_label(tr, session, s),
                      why=i18n.text_for(r, session.setting("language"))))
    out += [text for hid, text in hints(tr, session) if hid != "training_left"]
    return tuple(out)


# ------------------------------------------------------------------ the line under every step

def change_text(tr, before, after):
    """What the last change did: "AC 11 -> 15; HP 8 -> 10", "" when no number moved."""
    if not before:
        return ""
    parts = [tr("creation.changed", name=tr("creation.num." + k), old=before[k], new=after[k])
             for k in NUMBERS + ("training", "money") if before[k] != after[k]]
    return "; ".join(parts)
