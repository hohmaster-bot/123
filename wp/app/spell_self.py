"""A spell of the catalog cast on the character (package 72 C, owner 2026-12-17: "Primenit' k sebe", enemy spells on the
character included). Qt-free.

statuses(entry) -> ((status entry, source), ...) for apply_status: every row of the spell's status block with its real
    effects (a debuff too: it is on this character now); a spell without a status block gives one plain status with the
    name of the spell.
on_cast(spell) -> the indexes of the rows a cast puts on the caster: the buffs; a debuff lies on the enemies and stays
    in the menu "Statuses" of the row.
picks(spell) -> the rows of which the cast starts one: the kind of energy (queue task 40).
asks(spell) -> the cast has a buff and may go to somebody else: the window asks "On myself?" (package 75, owner).
quick_params(state, step, ask) -> the parameters of a step "cast_spell" of a quick button with its buffs in it (none when
    the armor may spoil the spell: only the player knows how the roll ended); ask(spell) = the question of the window,
    None = no window: on the caster.
"""
from wp.app import status_window as sw
from wp.core import effects as ef
from wp.model import spell_blocks
from wp.model.spell_view import ZERO_BALANCE  # noqa: F401 (run_action: the spell works, the balance drops)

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
    return tuple(i for i, row in enumerate(spell_blocks.of(spell) if spell is not None else ()) if row.kind != ef.DEBUFF and not row.pick)


def picks(spell):
    """((the index of the row, its word), ...): the cast starts ONE of them, the player says which ("fire")."""
    rows = spell_blocks.of(spell) if spell is not None else ()
    return tuple((i, row.name.rpartition(": ")[-1]) for i, row in enumerate(rows) if row.pick)


def asks(spell):
    return bool(on_cast(spell) or picks(spell)) and not spell_blocks.own_only(spell)


def quick_params(state, step, ask=None, pick=None):
    from wp.model import spell_view
    params = dict(step.get("params") or {})
    spid = params.get("spid")
    if step.get("command") != "cast_spell" or not spid or "on_self" in params or spell_view.view(state).failure_pct:
        return params
    sp = next((s for s in state.spells if s.spid == spid), None)
    rows = on_cast(sp)
    if rows and (ask is None or not asks(sp) or ask(sp.name)):
        params["on_self"] = rows
    found = picks(sp)
    if found and pick is not None and (ask is None or not asks(sp) or ask(sp.name)):
        i = pick(sp.name, found)
        params["on_self"] = rows + ((i,) if i is not None else ())
    return params
