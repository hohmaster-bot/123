"""Break registry: package 60 (the Russian interface: refusal values shown by their names, the glossary words, the
Russian names of the shipped non-spell entries with the English kept, the wrapping button rows and the fitted table
columns of the Russian screens)."""
T = ("storage/test_i18n_p60.py",)
U = ("ui/test_p60.py",)

ENTRIES = [
    # P3: refusals show names and numbers, never ids
    dict(id="p60-shown-id", file="wp/i18n/i18n.py",
         old="            if text:\n                return text", new="            if text:\n                return value",
         suites=T, rule="an id inside a refusal (a resource, a slot ...) is shown by its name"),
    dict(id="p60-shown-list", file="wp/i18n/i18n.py",
         old='        return ", ".join(str(shown(v, lang)) for v in items)', new="        return str(value)",
         suites=T, rule="a list inside a refusal is shown as its names joined by commas"),
    dict(id="p60-text-for", file="wp/i18n/i18n.py",
         old='        params["values"] = tuple(shown(v, lang) for v in vals)', new='        params["values"] = vals',
         suites=T, rule="the refusal text passes every value through shown()"),
    dict(id="p60-slot-prefix", file="wp/i18n/i18n.py",
         old='"damage.", "slot.", "tier."', new='"damage.", "tier."',
         suites=T, rule="a slot id inside a refusal is shown by the slot name"),
    # P1: the glossary words and complete key sets
    dict(id="p60-glossary-cmb", file="wp/i18n/ru.json",
         old=' "param.cmb": "', new=' "param.cmb_x": "',
         suites=T, rule="package 60 glossary: CMB is the word BBM; ru.json and en.json have the same keys"),
    dict(id="p60-slot-name-key", file="wp/i18n/ru.json",
         old=' "slot.head": "', new=' "slot.head_x": "',
         suites=T, rule="every doll slot has its owner name in ru.json"),
    # P4: the English name of a renamed entry is kept
    dict(id="p60-name-en", file="wp/catalog/data/armor_shields.json",
         old='"name_en": "Leather armor"', new='"name_en": "Leather"',
         suites=T, rule="a renamed shipped entry keeps its English name in name_en"),
    dict(id="p60-id-from-en", file="wp/commands/catalog_take_cmds.py",
         old='    return entry.get("name_en") or entry["name"]', new='    return entry["name"]',
         suites=("model/test_pkg39c.py", "ui/test_p52.py"),
         rule="an item taken from the catalog keeps the id made from its English name (rope, not verevka)"),
    dict(id="p60-import-id-en", file="wp/catalog/catalog_cmds.py",
         old='cs.new_id(layers, fields.get("name_en") or fields["name"])', new='cs.new_id(layers, fields["name"])',
         suites=("storage/test_catalogs.py",), rule="an imported entry code gets its id from the English name"),
    # P6: the Russian screens are not cut
    dict(id="p60-flow-wrap", file="wp/ui/flow_layout.py",
         old="            if nx - self._gap > r.right() + 1 and line > 0:", new="            if False:",
         suites=U, rule="a button row wraps instead of pushing the window wider (no cut-off Russian buttons)"),
]
# fit_columns (wp/ui/flow_layout.py) has no entry: a check (package 60) showed the plain resizeColumnsToContents gives
# the same widths; the header "cut-offs" of the first P6 run were a measuring error of the test, fixed there.
