"""What the pages "Drives" and "Narrative" of the new screen show (package 100; the drawing ergo/ux11_drives.html). Qt-free.

drives(session, lang): every type of the catalog in its order, with a record or without (level 0), then the own ones.
quests(session, tr, lang): the notes and the quests of the drives in one list: one record, two places."""
from typing import NamedTuple

from wp.app import ui_data
from wp.commands import drive_cmds as dc

TYPE, OWN, DRIVE = "type:", "own:", "drive:"
TAKEN, CLOSED, NONE = dc.TAKEN, dc.CLOSED, dc.NONE
NOTHING_YET = "drive_level.0.obligation"     # a type without a record stands at level 0


class Row(NamedTuple):
    key: str                           # stays the same when the first press makes the record
    did: str                           # "" = no record yet
    dtype: str
    name: str
    about: str                         # the description of the type
    own: bool
    view: dict                         # drive_cmds.drive_view; {} without a record

    @property
    def level(self):
        return self.view.get("level", 0)


class Quest(NamedTuple):
    key: str
    oid: str
    name: str
    giver: str
    text: str
    done: bool
    drive: bool                        # it is the quest of a drive


def type_name(entry, lang):
    return (entry.get("name_i18n") or {}).get(lang) or entry.get("name") or entry["id"]


def _drive_name(d, entry, lang):
    """A record named by its type is said as the type is; a name the player gave stays."""
    names = {entry["id"], entry.get("name")} | set((entry.get("name_i18n") or {}).values())
    return type_name(entry, lang) if d["name"] in names else d["name"]


def drives(session, lang):
    have, out, seen = session.view("notebook")["drives"], [], set()
    for e in ui_data.catalog_all(session, "drive_types"):
        mine = [d for d in have if d["type"] == e["id"]]
        about = str(e.get("description") or "")
        for i, d in enumerate(mine or [None]):
            key = TYPE + e["id"] if i == 0 else OWN + d["did"]
            out.append(Row(key, d["did"] if d else "", e["id"], _drive_name(d, e, lang) if d else type_name(e, lang), about, False, d or {}))
        seen |= {d["did"] for d in mine}
    return out + [Row(OWN + d["did"], d["did"], d["type"], d["name"], "", True, d) for d in have if d["did"] not in seen]


def missing(view):
    """(the key of the one short word at the right of a row, its tone); the first thing that is missing wins."""
    for on, key, tone in ((view.get("principle_missing"), "taboo", "warn"), (view.get("quest_missing"), "quest", "warn"),
                          (view.get("quest_state") == TAKEN, "taken", "good"), (view.get("obsessed"), "obsessed", "warn")):
        if on:
            return key, tone
    return "", ""


def price(session, now, level):
    """What a press on a digit costs: (comfort, is there enough); the editor mode is free."""
    if session.editor_mode:
        return 0, True
    cost = dc.price(session.character, now, level)
    return cost, session.character.comfort_current >= cost


def _giver(ch, tr, giver, names):
    """The giver of a quest is the id of a court, a drive or a lens, or free words."""
    for kind, records, key in (("court", ch.courts, "cid"), ("drive", ch.drives, "did"), ("lens", ch.lenses, "lid")):
        got = next((r for r in records if getattr(r, key) == giver), None)
        if got is not None:
            return tr("ns.story.from." + kind, name=names.get(giver, got.name) if kind == "drive" else got.name)
    return giver


def quests(session, tr, lang):
    """The notes, then the quests of the drives that are taken or closed."""
    ch, rows = session.character, [r for r in drives(session, lang) if r.did]
    names = {r.did: r.name for r in rows}
    out = [Quest(q.qid, q.qid, q.name, _giver(ch, tr, q.giver, names) if q.giver else "", q.text, q.done, False) for q in ch.quests]
    for r in rows:
        if r.view["quest_state"] != NONE:
            first, _nl, rest = r.view["quest"].strip().partition("\n")
            out.append(Quest(DRIVE + r.did, r.did, first or tr("tabs_page.drives.quest_title"), tr("ns.story.from.drive", name=r.name), rest,
                             r.view["quest_state"] == CLOSED, True))
    return out
