"""The contents of the read-only character sheet (package 66, part B; UI/DESIGN_SYSTEM.md section 8: the owner's sheet
"Charnik"): page(session, tr) -> (Section, ...) in the owner's order. No widgets here (wp/ui/sheet_window.py draws).

Every number is read from the SAME views the game screens use (session.view(...), the Sources view for the numbers
only the sheet shows, wp/model/sheet_sources.py); nothing is computed here. A section without rows is not returned
(principle 10: no mana, no drives, no injuries ... -> not there); nothing names a class, a race or a character.
Row: label, value (texts), number (the Sources number of the click and the hover, "" = none), name (its title there),
tip (a ready hover of a row without a number), mark ("" / "advanced" / "specialized" of a skill)."""
from collections import namedtuple

from wp.app import gear_data as gd, number_tips as nt, quick_more
from wp.app import attack_rows as ar
from wp.app import roll_text as rt
from wp.app import skill_rows as sr
from wp.i18n import numbers as num
from wp.ui import gear_logic as gl
from wp.ui import params_logic as pl
from wp.ui import tab_logic as tl

Row = namedtuple("Row", "label value number name tip mark", defaults=("", "", "", "", ""))
Section = namedtuple("Section", "sid title column rows")
FULL, LEFT, RIGHT, NAMES = "full", "left", "right", "names"      # names = full width, two columns of names
ORDER = ("title", "drives", "abilities", "parameters", "saves", "skills", "fight", "fight_numbers", "attacks", "attack_abilities",
         "defence_abilities", "gear", "feats", "racials", "class_abilities", "quirks")
COLUMN = {"title": FULL, "drives": FULL, "abilities": LEFT, "parameters": LEFT, "saves": LEFT, "skills": LEFT,
          "fight": RIGHT, "fight_numbers": RIGHT, "attacks": RIGHT, "attack_abilities": RIGHT, "defence_abilities": RIGHT, "gear": RIGHT,
          "feats": NAMES, "racials": NAMES, "class_abilities": NAMES, "quirks": NAMES}
FOUR = (("title", "abilities", "parameters"), ("saves", "fight", "fight_numbers", "attacks"),
        ("skills", "gear", "attack_abilities", "defence_abilities"), ("drives", "class_abilities", "racials", "feats", "quirks"))      # package 95.8: four columns
LONG = ("skills", "gear", "attacks", "drives", "class_abilities", "racials", "feats", "attack_abilities", "defence_abilities", "quirks")
ABILITIES = ("str", "dex", "con", "int", "wis", "cha")
SHEET = "sheet:"                       # the prefix of the numbers of wp/model/sheet_sources.py
RACE, CLASS, TEMPLATE = "race:", "class:", "template:"
PERCEPTION, SEARCH = "perception", "search"
STARS = {"advanced": "\u2605", "specialized": "\u272a"}
WEAPON, ARMOR, SHIELD, OTHER = "weapon", "armor", "shield", "other"
GEAR = (WEAPON, ARMOR, SHIELD, OTHER)
SHOWN = ("stat:", "save:", "skill:", "hp_max", "mana_max", "spirit_max", "balance_max", "bp_max", "speed")
ACTS = ("text", "flags", "triggers", "rerolls", "usage", "granted_maneuvers", "actives", "metamagic", "choice_kind")
BASE_SPEED = "base_speed:"             # what a race brings to the speed (Feat.brought)
Active = namedtuple("Active", "aid kind title text", defaults=("", ""))   # a row of the reminders view


class _Reader(object):
    """The views of one refresh, read once."""

    def __init__(self, session, tr):
        self.s, self.tr, self.ch = session, tr, session.character
        self.sheet, self.res = session.view("sheet"), session.view("resources")
        self.training, self.defense = session.view("training"), session.view("defense")
        self.klass, self.race, self.book = session.view("class"), session.view("race"), session.view("notebook")
        self.items = session.view("items")
        self.bonus = {n: (tier, b) for n, tier, _ranks, b in session.view("skills")}

    def t(self, key, **kw):
        return self.tr("char_sheet." + key, **kw)

    def total(self, number):
        return int(self.s.view("sources", number=number)["total"])

    def row(self, label, value, number=""):
        return Row(label, str(value), number, label)

    def pool(self, key, number):
        v = self.res[key]
        return self.row(self.tr("resource." + key), num.of(v["current"], v["max"]), number)

    def stat(self, nid, label=""):
        return self.row(label or self.tr("number." + nid), pl.number_of(self.sheet, self.items, nid)[0], nid)

    def own(self, nid, signed=False):
        n = self.total(SHEET + nid)
        return self.row(self.tr("number." + SHEET + nid), pl.signed(n) if signed else n, SHEET + nid)

    def text(self, text):
        """The text of a record as the hover; a catalog text that is still English says so (it is not hidden)."""
        text = str(text or "").strip()
        if text and not any("\u0400" <= c <= "\u04ff" for c in text):
            return self.t("english") + "\n" + text
        return text


def _title(r):
    xp, c = r.training["experience"], r.klass["class"]
    out = [Row(r.t("rules"), r.res["mechanics"]["name"] or r.t("rules_classic")), Row(r.t("name"), r.sheet["name"]),
           Row(r.t("experience"), "%d / %d" % (xp["total"], xp["next_level_at"])), Row(r.t("level"), str(r.sheet["level"]))]
    if c:
        out.append(Row(r.t("class"), c["name"]))
    out += [Row(r.tr("template.group." + t.group), "%s (%s)" % (t.name, t.tier_name) if t.tier_name else t.name, tip=r.text(t.text))
            for t in r.ch.templates if t.group]           # package 87C S4
    if r.race["name"]:
        out.append(Row(r.t("race"), r.race["name"]))
    if r.race["type_tags"]:
        out.append(Row(r.t("type"), ", ".join(tl.label(r.tr, "char_sheet.tag." + t, t) for t in r.race["type_tags"])))
    langs = r.training["languages"]
    if langs:
        out.append(Row(r.t("languages"), ", ".join(
            r.t("native", name=x.name) if x.native else x.name for x in langs)))
    return [x for x in out if x.value.strip()]             # package 67: only what is filled


def _drives(r):
    out = [Row(d["name"], str(d["level"]), tip="\n".join(x for x in (d["principle"], d["note"]) if x))
           for d in r.book["drives"]]
    return out + [Row(r.t("court", name=c.name), r.t("court_value", level=c.level, tier=c.tier), tip=c.note)
                  for c in r.ch.courts]


def _abilities(r):
    out = []
    for a in ABILITIES:
        v = r.sheet["ability_table"][a]          # the maximum = the score without the damage and the drain
        out.append(r.row(r.tr("stat." + a), "%d / %d (%s)" % (v["current"], v["current"] + v["damage"] + v["drain"],
                                                              pl.signed(v["mod"])), "ability:" + a))
    return out


def _parameters(r):
    cells = r.defense["mode_cells"]
    out = [r.pool("hp", "hp_max")]
    out += [r.pool(k, k + "_max") for k in ("spirit", "mana") if r.res[k]["max"]]
    out += [r.pool("bp", SHEET + "bp_max"), r.pool("balance", "balance_max"), r.own("balance_regen"),
            r.row(r.tr("number.ot"), r.res["ot"], "ot")]           # package 70: a click on it opens the Injuries
    modes = r.defense["modes"]
    return out + [r.row(r.t("ac"), modes["front"], "ac:" + cells["front"]), r.own("touch"),
                  r.row(r.t("flat_footed"), modes["flat_footed"], "ac:" + cells["flat_footed"])]


def _saves(r):
    return [r.stat(n) for n in ("fort", "ref", "will")]


def _skill(r, name, with_mark=True):
    tier, bonus = r.bonus[name]
    return r.row(tl.skill_name(r.tr, name), pl.signed(bonus), "skill:" + name)._replace(
        mark=tier if with_mark and tier in STARS else "")


def _skills(r):
    """The others by the alphabet, then the knowledge, then the crafts (package 95 [OWNER])."""
    part = lambda n: next((i for i, p in enumerate(sr.PARTS) if p and n.startswith(p)), 0)       # noqa: E731
    return sorted((_skill(r, n) for n in r.bonus), key=lambda x: (part(x.number.split(":", 1)[1]), x.label.lower()))


def _fight(r):
    out = [r.stat("initiative")] + [_skill(r, n, False) for n in (PERCEPTION, SEARCH) if n in r.bonus]
    out.append(r.row(r.tr("number.speed"), int(r.sheet["speed"]), "speed"))     # the CURRENT speed: armor, load counted
    return out + [r.own("parry"), r.own("rest_heal"), r.own("professionalism")]


def _fight_numbers(r):
    xp = r.training["experience"]
    return [r.own("bab", True), r.stat("cmb"), r.stat("cmd"),
            Row(r.t("hit_dice"), r.t("dice", n=xp["level"], die=xp["hit_die"]), tip=r.tr(
                "hp_rolls.tip", rolls=", ".join(str(x) for x in xp["hp_rolls"]), die=xp["hit_die"])),
            r.stat("attack_melee"), r.stat("attack_ranged")]


def _attacks(r):
    """The attacks with their damage: "+7 . 1d6+2"."""
    return [Row(a["name"] or r.tr("attack.unarmed"), "%s \u00b7 %s" % (pl.signed(a["to_hit"]), rt.damage_formula(r.tr, a))) for a in ar.rows(r.s) if "to_hit" in a]


def _attack_abilities(r):
    out = [Row(name) for name in quick_more.maneuver_names(r.s, r.tr).values()]
    return out + [Row(a.title, tip=r.text(a.text))
                  for a in (Active(*x[:len(Active._fields)]) for x in r.s.reminders_view()["actives"])]


def _defence_abilities(r):
    from wp.ui.combat_defense import entry_lines, type_name
    d, tr = r.defense["defense"], r.tr
    out = []
    if d.dr:
        out.append(Row(tr("defense_row.dr", value=d.dr), tip="\n".join(entry_lines(tr, r.s, d.dr_entries))))
    for kind, v in sorted(dict(d.resist).items()):
        out.append(Row(tr("defense_row.resist", type=type_name(tr, kind), value=v),
                       tip="\n".join(entry_lines(tr, r.s, dict(d.resist_entries).get(kind, ())))))
    out += [Row(tr("defense_row.percent", type=type_name(tr, kind), value="%+d" % v)) for kind, v in d.percent]
    if d.spell_resistance:
        out.append(Row(tr("defense_row.sr", value=d.spell_resistance),
                       tip="\n".join(entry_lines(tr, r.s, d.sr_entries))))
    return out


def gear_kind(it):
    """weapon / armor / shield / other, by the fields of the item card."""
    if it.shield_type or it.kind == SHIELD:
        return SHIELD
    if it.armor_type:
        return ARMOR
    return WEAPON if it.kind == WEAPON else OTHER


def _gear(r):
    places = r.items["gear"]["places"]
    out = []
    for kind in GEAR:
        for it in r.ch.items:
            place = places[it.iid]
            if gear_kind(it) != kind or place == gd.BASE:      # what lies at the base is on the tab "Base"
                continue
            name = it.name + (" \u00d7%d" % it.quantity if it.quantity > 1 else "")
            out.append(Row(name, r.t("gear." + kind), tip="\n".join(
                x for x in (gl.place_text(r.tr, it, place), r.text(it.text)) if x)))
    return out


def only_numbers(feat):
    """Package 67 (Q481): an ability that holds nothing but numbers standing elsewhere on the sheet (scores, mana, speed,
    the type of the race): no text, nothing to use, no conditional effect. An entry without anything is not one."""
    brought = [b for b in feat.brought if not b.startswith(BASE_SPEED)]
    if any(getattr(feat, name) for name in ACTS) or brought:
        return False
    if any(not str(e.target).startswith(SHOWN) or e.condition or e.situational for e in feat.effects):
        return False
    return bool(feat.effects or feat.type_tags or feat.brought)


def _feats(prefix):
    def rows(r):
        out = []
        for f in r.ch.feats:
            kind = next((p for p in (RACE, CLASS) if f.source.startswith(p)), CLASS if f.source.startswith(TEMPLATE) else "")
            if kind == prefix and not (kind == RACE and only_numbers(f)):
                out.append(Row(f.title or f.fid, tip=r.text(f.text)))
        return out
    return rows


def _quirks(r):
    return [Row(name, tip=r.text(text)) for kind in ("quirk", "story")
            for _id, name, _state, text in tl.narrative_rows(r.ch, kind)]


ROWS = {"title": _title, "drives": _drives, "abilities": _abilities, "parameters": _parameters, "saves": _saves,
        "skills": _skills, "fight": _fight, "fight_numbers": _fight_numbers, "attacks": _attacks, "attack_abilities": _attack_abilities,
        "defence_abilities": _defence_abilities, "gear": _gear, "feats": _feats(""), "racials": _feats("race:"),
        "class_abilities": _feats(CLASS), "quirks": _quirks}


def page(session, tr):
    """The sections of the open character that are not empty, in the owner's order; () without a character."""
    if session.character is None:
        return ()
    r = _Reader(session, tr)
    out = []
    for sid in ORDER:
        rows = tuple(ROWS[sid](r))
        if rows:
            out.append(Section(sid, tr("char_sheet.section." + sid), COLUMN[sid], rows))
    return tuple(out)


def hover(session, tr, row):
    """The hover of one row: the sources of its number (the same text as in the game), else its own text; a skill mark
    is named by a word (never only by the star)."""
    word = tr("tier." + ("specialized.full" if row.mark == "specialized" else row.mark)) if row.mark else ""
    if row.number:
        return nt.tip(tr, session, row.number, value_text=row.value, extra=(word,) if word else (), name=row.name)
    return row.tip
