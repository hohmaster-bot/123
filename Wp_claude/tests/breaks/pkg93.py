"""Package 93: the breaks of the class that casts by its ability, the size in the general numbers and the quick check."""
M = ("model/test_p93_slots.py",)
ENTRIES = [
    dict(id="p93-bonus-slots", file="wp/model/classes.py",
         old="    return {c: n + ((mod - c) // step + 1 if mod >= c else 0) for c, n in enumerate(row, 1) if n >= 0}",
         new="    return {c: n for c, n in enumerate(row, 1) if n >= 0}", suites=M,
         rule="bonus slots of a high stat: circle c gets (mod - c) div 4 + 1"),
    dict(id="p93-typed-wins", file="wp/commands/mechanics_cmds.py",
         old="    return commit(replace(ch, slots=slots, slots_spent=spent),",
         new="    return commit(replace(ch, slots_spent=spent),", suites=M, rule="a number typed by hand wins over the table"),
    dict(id="p93-old-ranger", file="wp/storage/entry_fill.py",
         old="    ch = _classes(ch, app) if app and ch.class_info is not None else ch\n", new="", suites=M,
         rule="a Ranger of an older version loses the mana of its class record"),
    dict(id="p93-size-general", file="wp/model/screen_view.py",
         old='((("size", size),) if size else ())', new="()", suites=("model/test_p93_size.py",),
         rule="the size counts in the general melee and ranged numbers"),
    dict(id="p93-reload-effect", file="wp/model/weapon_props.py",
         old="    return max(0, base + _reload_effects(ch, item)) if base > 0 else 0", new="    return max(0, base)",
         suites=("model/test_p93_loading.py",), rule="Rapid Reload takes one action off the loading"),
    dict(id="p93-reload-rules", file="wp/model/weapon_props.py", old='kind.get(ch.mechanics.mid, kind.get("", 0))', new='kind.get("", 0)',
         suites=("model/test_p93_loading.py",), rule="the loading is of the kind in its rule set"),
    dict(id="p93-pack-buy", file="wp/ui/tab_catalogs.py", old='(p.get("entry") or {}).get("purchase")', new='p["entry"].get("purchase")',
         suites=("ui/test_p93_ui.py",), rule="Buy works for a ready pack too"),
]
