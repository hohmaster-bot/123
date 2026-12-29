"""Commands (D5): the only way to change a Character. The UI calls only these.

Usage: result = dispatch(ch, "take_damage", amount=10); new_ch = result.state
"""
from wp.commands.base import CHANGED, REGISTRY, CommandError, Result, dispatch  # noqa: F401
from wp.commands import (pack_cmds, remove_cmds, attack_cmds, combat_cmds, gear_cmds, item_cmds, maneuver_cmds,  # noqa: F401
                         pool_cmds, progression_cmds, resource_cmds, sheet_cmds, spell_cmds, training_cmds,
                         usage_cmds, tower_cmds, edit_cmds, notebook_cmds, settings_char_cmds, reaction_cmds, doll_cmds, class_cmds, action_cmds, xp_cmds, drive_cmds, screen_cmds, source_cmds, trigger_cmds, race_cmds,
                         catalog_training_cmds, comfort_cmds, reroll_cmds,
                         effect_cmds, catalog_take_cmds, mechanics_cmds, summon_cmds, active_cmds,
                         container_cmds, item_tab_cmds, status_cmds, morale_cmds, pool_action_cmds, counter_cmds,
                         hit_cmds, mastery_cmds, creation_cmds, special_cmds,
                         start_cmds, beast_cmds, standard_cmds, org_cmds, move_cmds, strike_cmds, arm_cmds, option_cmds, creature_cmds, creature_mind, template_cmds, weapon_cmds,
                         gauge_cmds, main_cmds, shop_cmds, entry_follow)  # (register)
