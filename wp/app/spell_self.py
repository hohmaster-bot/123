"""A spell of the catalog cast on the character (package 72 C, owner 2026-12-17: "Primenit' k sebe", enemy spells on the
character included). Qt-free.

statuses(entry) -> ((status entry, source), ...) for apply_status: every row of the spell's status block with its real
    effects (a debuff too: it is on this character now); a spell without a status block gives one plain status with the
    name of the spell.
on_cast(spell) -> the indexes of the rows a cast puts on the caster: the buffs; a debuff lies on the enemies and stays
    in the menu "Statuses" of the row.
"""
from wp.app import status_window as sw
from wp.core import effects as ef
from wp.model import spell_blocks

SOURCE = "spell:catalog:"


def statuses(entry):
    from wp.commands import status_cmds as sc
    eid, name, duration = str(entry["id"]), str(entry["name"]), str(entry.get("duration") or "")
    out = []
    for i, row in enumerate(spell_blocks.from_entry(entry)):
        sid = "spellcat_%s_%d" % (eid, i)
        out.append((dict(sc.row_entry(sw._Spell(eid, name, duration), row, i), id=sid), SOURCE + sid))
    if not out:
        sid = "spellcat_%s" % eid
        out.append(({"id": sid, "name": name, "source_kind": "spell", "duration_text": duration}, SOURCE + sid))
    return tuple(out)


def on_cast(spell):
    return tuple(i for i, row in enumerate(spell_blocks.of(spell) if spell is not None else ()) if row.kind != ef.DEBUFF)
