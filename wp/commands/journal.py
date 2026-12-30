"""Long journal (RULES/resources.md "Journal", package 14 H): every command that CHANGES the character is
logged by dispatch (commands/base.py). An entry stores ids and numbers only (no texts; the UI translates
by the kind / command ids through wp/i18n): order counter, kind, command id, short params, result,
combat round (0 = not in combat). No revert. rules_settings.log_limit: keep the last N (0 = unlimited).
"""
import contextlib
import contextvars
import dataclasses
from dataclasses import replace

from wp.model import natural
from wp.model.character import LogEntry

KIND = {
    "item": ("equip_item", "unequip_item", "equip_hands", "unequip_hands", "remove_item", "activate_item",
             "deactivate_item", "use_consumable", "set_item_masterwork", "set_ignore_bag_weight", "set_condition_tag",
             "change_item_charges", "set_item_charges", "set_delete_when_empty", "set_money", "set_food",
             "sell_item", "repair_item", "copy_unarmed", "start_card", "arm", "keep_hands", "take_hands", "drop_hands"),
    "item_damage": ("damage_item", "set_item_hp", "hit_item"),
    "spell": ("cast_spell", "stop_cast", "resolve_spell_failure"),
    "damage": ("take_damage", "take_hit", "damage_to_balance", "pay_hp_cost", "spend_balance"),
    "heal": ("restore", "set_value", "set_temp_hp", "restore_mana"),
    "status": ("add_status", "activate_status", "remove_status", "delete_status", "set_status_duration",
               "set_status_stacks", "set_status_attacks", "shed_status",
               "set_status_hidden", "set_status_favorite", "set_status_standing", "set_addon_free", "set_negative_state"),
    "charges": ("spend_charge", "set_charges", "restore_charges", "spend_pool", "restore_pool", "add_pool",
                "pool_action", "add_counter", "edit_counter", "change_counter", "move_counter", "remove_counter",
                "edit_pool", "remove_pool", "gauge", "set_pool_rule", "spend_bp", "restore_all_balance", "spend_reaction", "restore_reactions",
                "spend_reroll", "restore_reroll", "org_press"),
    "rest": ("short_rest", "long_rest", "long_rest_end_combat"),
    "injury": ("add_injury", "remove_injury", "set_injury_text"),
    "stance": ("set_active_stance",),
    "combat": ("creature_attack", "creature_throw", "creature_press", "creature_give", "creature_take", "start_combat", "end_combat", "tick", "use_attack", "use_maneuver", "reload_weapon", "after_attack", "free_attack", "set_iterative_count", "throw_damage",
               "move", "set_moves",
               "fight_cancel", "fight_return", "fight_rollback"),
    "purchase": ("buy_ability", "buy_skill_rank", "buy_hp", "buy_weapon_grade", "buy_base_slot", "buy_shield_grade",
                 "buy_armor_grade", "buy_language", "buy_combat_basics", "buy_maneuver", "buy_item_qualification",
                 "buy_attention_course", "share_attention_course", "buy_reaction", "buy_seed", "sprout_seed", "make_language_native",
                 "promote_skill", "buy_professionalism", "learn_spell", "buy_spell_upgrade", "add_feat",
                 "attention_to_training", "attention_to_base_points", "attention_quests", "tower_add", "tower_pour", "tower_set", "tower_remove", "tower_knowledge", "catalog_buy", "pack_buy"),
    "progression": ("level_up", "exchange_comfort", "set_hp_roll", "gain_fight_comfort", "mark_created"),
    "ot": ("remove_ot_comfort", "remove_ot_attention", "raise_heal_rating"),
    "edit": ("edit_sheet", "edit_ability", "edit_rules", "add_entry", "edit_entry", "remove_entry", "effect_add",
             "effect_change", "effect_remove", "catalog_add", "pack_add", "set_race_name", "remove_taken",
             "set_character_name", "take_org", "edit_org", "tick_org_line", "remove_org", "set_item_org",
             "set_mastery", "remove_mastery", "set_mastery_pick", "set_weapon_use", "set_weapon_continues", "set_group_grants",
               "follow_groups", "follow_entry", "change_options", "factory_choice"),
    "notebook": ("add_note", "change_lens", "set_drive_level", "drive_to_level", "burn_quirk"),
    "note": ("journal_note",),
    "template": ("add_template", "remove_template", "take_template", "drop_template", "choose_template"),
    "settings": ("set_rule_setting", "reset_rule_setting", "set_char_setting", "reset_char_setting",
                 "reset_settings_group"),
}
_BY_COMMAND = {c: k for k, cmds in KIND.items() for c in cmds}
OTHER = "other"
_PRIMITIVE = (bool, int, float, str, type(None))
_ID_FIELDS = ("sid", "iid", "fid", "mid", "pid", "rid", "jid", "lid", "oid", "name")


def kind_of(command):
    return _BY_COMMAND.get(command, OTHER)


def short(v, depth=0):
    """Ids and numbers only: primitives as they are, records by their id, small dataclasses (reports) as a
    dict of their primitive fields; anything else by its type name."""
    if isinstance(v, _PRIMITIVE):
        return v
    if isinstance(v, (tuple, list)):
        return tuple(short(x, depth + 1) for x in v) if depth < 2 else len(v)
    if isinstance(v, dict):
        return {str(k): short(x, depth + 1) for k, x in v.items()} if depth < 2 else len(v)
    if dataclasses.is_dataclass(v) and not isinstance(v, type):
        for f in _ID_FIELDS:
            if hasattr(v, f) and isinstance(getattr(v, f), str) and getattr(v, f):
                return getattr(v, f)
        if depth < 2:                  # package 64: a report inside the result keeps its numbers (the journal line)
            return {f.name: short(getattr(v, f.name), depth + 1) for f in dataclasses.fields(v)
                    if isinstance(getattr(v, f.name), _PRIMITIVE + (tuple,)) or _number(getattr(v, f.name))}
    if _number(v):                     # package 64: a rule constant (rules_data Ref: a price) by its number
        return int(v)
    return type(v).__name__


def _number(v):
    return not isinstance(v, (_PRIMITIVE, type)) and hasattr(v, "__index__")


_AT = contextvars.ContextVar("journal_at", default="")


def current_stamp():
    """The time stamp of the command running now ("" outside a Session; package 62: the drain entries)."""
    return _AT.get()


@contextlib.contextmanager
def stamped(at):
    """Journal lines written inside get the time stamp `at` (the Session clock; package 27 E)."""
    token = _AT.set(at)
    try:
        yield
    finally:
        _AT.reset(token)


_NAME_FIELDS = ("name", "title", "label")
_REF_KEYS = ("ref", "status", "entry", "record", "pack", "training", "template", "holder", "a", "b", "off")
_POOL = "resource"                     # package 90: "pool:<pid>" names a pool of an ability; "hp" is a word of the program
_SKIP = ("log",)                       # the journal itself is never searched for names
_DEPTH = 2


def _record_name(r):
    for f in _NAME_FIELDS:
        v = getattr(r, f, None)
        if isinstance(v, str) and v:
            return v
    return ""


def _named(key, v):
    """Is this param the id of a record."""
    return key.endswith("id") or key in _REF_KEYS or (key == _POOL and isinstance(v, str) and ":" in v)


def _walk(v, out, depth=0):
    """id -> name of every named record (a str field ending in "id" of a dataclass with a name / title / label)."""
    if isinstance(v, (tuple, list)):
        for x in v:
            _walk(x, out, depth)
    elif isinstance(v, dict):
        for x in v.values():
            _walk(x, out, depth)
    elif dataclasses.is_dataclass(v) and not isinstance(v, type):
        name = _record_name(v)
        for f in dataclasses.fields(v):
            x = getattr(v, f.name)
            if name and f.name.endswith("id") and isinstance(x, str) and x:
                out.setdefault(x, name)
            elif name and dataclasses.is_dataclass(x) and isinstance(getattr(x, "name", None), str) and x.name:
                out.setdefault(x.name, name)   # a titled wrapper: WeaponEntry(weapon.name = the id, title)
            elif depth < _DEPTH and f.name not in _SKIP and isinstance(x, (tuple, list, dict)):
                _walk(x, out, depth + 1)


_LAST = [None, None]                       # the character of the last index and the index (package 77: every row of the
                                           # spell tab asks a dry run of the same character)


def _names(ch, out):
    _walk(ch, out)
    out.update((r.rid, natural.name(ch, r.rid)) for r in natural.records(ch))    # no record of their own (package 76)


def _index(ch):
    if _LAST[0] is not ch:
        out = {}
        _names(ch, out)
        _LAST[:] = [ch, out]
    return _LAST[1]


def names_of(states, params):
    """Package 64 (Q448): {param: the record's name} for the id params (looked up in the states before / after)."""
    wanted = {k: (v if isinstance(v, str) else short(v)) for k, v in params.items()
              if _named(k, v)}
    wanted = {k: v for k, v in wanted.items() if isinstance(v, str) and v}
    if not wanted:
        return {}
    index = _index(states[0])
    if any(find(index, v) is None for v in wanted.values()):          # a record this command made
        index = dict(index)
        for ch in states[1:]:
            _names(ch, index)
    return names_in(index, wanted)


def index_of(ch):
    """id -> name of every named record of the character (journal_text: old lines written before package 64)."""
    out = {}
    _walk(ch, out)
    return out


def find(index, v):
    """The name of an id. Package 87B: an id the program counts by itself is a word before the id of a record
    ("weapon:<iid>", "feat:<fid>", "<sid>:<choice>"): the record it names; None = no such record."""
    if v in index:
        return index[v]
    head, _sep, tail = v.partition(":")
    while tail:
        if tail in index:
            return index[tail]
        tail = tail.partition(":")[2] or (tail.rpartition(":")[0] if ":" in tail else "")
    return index.get(head) if head != v else None


def names_in(index, params):
    found = {k: find(index, v) for k, v in params.items() if _named(k, v) and isinstance(v, str)}
    return {k: name for k, name in found.items() if name is not None and name != params[k]}


def record(before, result, command, params):
    """The result with a journal entry appended to its state (called by dispatch for changed states)."""
    ch = result.state
    entry = LogEntry(seq=before.log_seq + 1, command=command, kind=kind_of(command),
                     params={k: short(v) for k, v in params.items()}, result=short(dict(result.info)),
                     round=ch.combat_round if ch.in_combat else 0, at=_AT.get(), names=names_of((before, ch), params))
    log = ch.log + (entry,)
    limit = ch.rules_settings.log_limit
    if limit > 0:
        log = log[-limit:]
    return replace(result, state=replace(ch, log=log, log_seq=entry.seq), entry=entry)
