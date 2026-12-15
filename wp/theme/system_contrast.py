"""Windows contrast themes (package 67, design addendum 1, item 11): while Windows runs one, the program shows the SYSTEM
colours, not an imitation by the dark theme, and no own theme overrides them. Pure: the UI gives the five colours.

build(theme, system) -> a theme whose every colour is one of system = {"window", "text", "highlight", "highlight_text",
"disabled"} (#rrggbb); the sizes stay those of `theme`. A state is told by the outline, the sign and the word, so
success / warning / danger are the plain text colour here.
"""
from wp.theme import contrast as ct

KEYS = ("window", "text", "highlight", "highlight_text", "disabled")
HIGHLIGHT = ("accent", "info", "action_square", "reaction_square", "hp", "balance", "mana", "spirit", "comfort", "pool",
             "bp", "pain", "ot", "morale", "block_border_edit")
ON_HIGHLIGHT = ("accent_text",)
TEXT = ("text", "muted", "border", "success", "warning", "danger", "chip_text", "button_secondary_text",
        "button_danger_text", "control_outline", "focus_ring", "tier_silver", "tier_gold", "icon_shape_default",
        "threshold_good", "threshold_warn", "threshold_bad", "hidden_mark", "stat_good", "stat_bad", "temp_hp",
        "tube_glass")
CLEAR = "tube_highlight"
TRANSPARENT = "00"


def build(theme, system):
    colors = {}
    for name in theme["colors"]:
        colors[name] = system["window"]
        if name in HIGHLIGHT:
            colors[name] = system["highlight"]
        elif name in ON_HIGHLIGHT:
            colors[name] = system["highlight_text"]
        elif name in TEXT or name.startswith("ac_"):
            colors[name] = system["text"]
    colors["warning"] = system["text"]
    colors["note_mark_text"] = system["window"]
    colors[CLEAR] = system["window"] + TRANSPARENT
    colors["disabled_text"] = system["disabled"]
    return dict(theme, id="system_contrast", name="", colors=colors, tube_gloss=0)


def readable(system):
    """The worst of the two text pairs of the system colours (a test; Windows lets the user choose any colours)."""
    return min(ct.contrast_ratio(system["text"], system["window"]),
               ct.contrast_ratio(system["highlight_text"], system["highlight"]))
