"""Break registry: package 70 (RULES/items_tabs.md): an ordinary thing without a slot, the immaterial item, quantity and
charges, the plain money, old files."""
M, U = ("model/test_pkg70a.py",), ("ui/test_p70a.py",)
M69 = ("model/test_pkg69a.py",)
ITM, NUM, CC, IC = "wp/model/items.py", "wp/model/sheet_numbers.py", "wp/commands/container_cmds.py", "wp/commands/item_cmds.py"
TAB, USE, GEAR = "wp/commands/item_tab_cmds.py", "wp/model/usage.py", "wp/commands/gear_cmds.py"
RC, MONEY = "wp/storage/read_compat.py", "wp/model/money.py"
GL, TG, BASE, QI = "wp/ui/gear_logic.py", "wp/ui/tab_gear.py", "wp/ui/tab_base.py", "wp/ui/quick_item.py"

ENTRIES = [
    dict(id="p70-list-constant", file="wp/commands/settings_char_cmds.py",
         old="dict(rs.constants, **{key: _rule_value(value)})", new="dict(rs.constants, **{key: value})",
         suites=("model/test_pkg20.py",), rule="a constant that is a list survives save / load"),
    # ------------------------------------------------------------ A: ordinary and immaterial things
    dict(id="p70-slotless-wear", file=IC, old="    if not itm.slot_of(it):            # package 70 A", new="    if False:  #", suites=M,
         rule="a thing without a slot cannot be worn"),
    dict(id="p70-slotless-old-file", file=ITM, old="    return not immaterial(it) and bool(slot_of(it))", new="    return not immaterial(it)",
         suites=M, rule="an old file cannot wear a thing without a slot"),
    dict(id="p70-immaterial-place", file=ITM, old="    return immaterial(it) or (not worn(it) and not it.carried)",
         new="    return not worn(it) and not it.carried", suites=M + U, rule="an immaterial item is always at the base"),
    dict(id="p70-immaterial-weight", file=ITM, old="    return 0 if spent(it) or immaterial(it) else it.weight_l",
         new="    return 0 if spent(it) else it.weight_l", suites=M, rule="an immaterial item weighs 0"),
    dict(id="p70-immaterial-worn", file=ITM, old="    return not immaterial(it) and bool(slot_of(it))", new="    return bool(slot_of(it))",
         suites=M, rule="an immaterial item is not in the hands, whatever its card says"),
    dict(id="p70-base-bonus", file=NUM, old="    return [it for it in at_base(ch) if itm.immaterial(it)]", new="    return []", suites=M + U,
         rule="an immaterial item gives its bonus at the base"),
    dict(id="p70-stored", file=NUM, old="    return [it for it in at_base(ch) if itm.immaterial(it)]", new="    return at_base(ch)",
         suites=M + U, rule="any other thing at the base gives nothing"),
    dict(id="p70-new-immaterial", file=CC, old="        place, weight_l, slot = gv.BASE, 0, \"\"", new="        pass", suites=M,
         rule="a new immaterial item has no weight and no slot"),
    dict(id="p70-new-used-up", file=CC, old="    elif consumable and place == gv.BAG:\n        place = gv.POUCH", new="    elif False:\n        pass",
         suites=M + U, rule="a new thing with a quantity goes into the unload"),
    dict(id="p70-box-immaterial", file=QI, old="\"immaterial\": self.immaterial.isChecked()}", new="\"immaterial\": False}", suites=U,
         rule="the checkbox of the short form"),
    dict(id="p70-no-equip-button", file=GL, old="    if not fixed and slot not in (\"\", gd.POUCH_SLOT)", new="    if slot not in (gd.POUCH_SLOT,)",
         suites=U, rule="no Equip button for a thing that cannot be worn"),
    # ------------------------------------------------------------ B: quantity
    dict(id="p70-finite-bonus", file=NUM, old="itm.at_base(it) and works(ch, it) and not itm.spent(it)]", new="itm.at_base(it) and works(ch, it)]",
         suites=M + U, rule="a base bonus with a quantity stops at 0"),
    dict(id="p70-word-ran-out", file=GL, old="    return \"gear.base_spent\" if it.iid in gear[\"spent\"] else \"gear.base_bonus\"",
         new="    return \"gear.base_bonus\"", suites=U, rule="the Base tab says that the bonus ran out"),
    dict(id="p70-no-top", file=ITM, old="        return it.quantity, None\n", new="        return it.quantity, 1\n", suites=M + M69 + U,
         rule="a quantity has no maximum (more arrows are bought)"),
    dict(id="p70-delete-only-quantity", file=TAB, old="    if not itm.expendable(it):\n        raise CommandError(\"%s has no quantity\"",
         new="    if False:\n        raise CommandError(\"%s has no quantity\"", suites=M, rule="delete at 0 exists only for a quantity"),
    dict(id="p70-delete-charges", file=TAB, old="    return it.delete_when_empty and itm.spent(it)",
         new="    return it.delete_when_empty and (itm.counter_of(it) or (1,))[0] <= 0", suites=M, rule="charges at 0 never delete anything"),
    dict(id="p70-box-only-quantity", file=TG, old="self.EMPTY_BOX and it is not None and \"minus\" in fit and\n                                  it.iid in self.session.view(\"items\")[\"gear\"][\"expendable\"])",
         new="self.EMPTY_BOX and it is not None)", suites=U, rule="the checkbox is not shown for charges"),
    dict(id="p70-box-base", file=BASE, old="    EMPTY_BOX = True\n", new="", suites=U, rule="the checkbox works on the Base tab"),
    dict(id="p70-spent-charges", file=ITM, old="    return expendable(it) and it.quantity <= 0",
         new="    return it.quantity <= 0 or (charged(it) and it.usage.charges_current <= 0)", suites=M + U, rule="a wand at 0 is not spent"),
    # ------------------------------------------------------------ B: charges and their moments
    dict(id="p70-cycle-end", file=GEAR, old="    new = us.status_recharge(new, us.recharge(new, us.CYCLE_END), (us.CYCLE_END,))\n", new="",
         suites=M, rule="charges 'end of cycle' come back at the end of the cycle"),
    dict(id="p70-cycle-only", file="wp/commands/resource_cmds.py", old="us.recharge(new, us.LONG_REST, us.SHORT_REST)",
         new="us.recharge(new, us.LONG_REST, us.SHORT_REST, us.CYCLE_END)",
         suites=M + U, rule="they come back at no other moment"),
    # ------------------------------------------------------------ money, old files
    dict(id="p70-price-word", file=MONEY, old="_PRICE = re.compile(r\"^\\s*(\\d+)\")", new="_PRICE = re.compile(r\"^\\s*(\\d+)\\s*$\")", suites=M69,
         rule="'15 pr.' = 15: the word of a price is not read"),
    dict(id="p70-old-kind", file=RC, old="        it = replace(it, kind=\"\", base_buff=True)", new="        pass", suites=M,
         rule="the old kind 'base' = immaterial"),
    dict(id="p70-old-quantity", file=RC, old="    if _used_up(it):", new="    if False:", suites=M, rule="old used-up charges = a quantity"),
    dict(id="p70-old-charges", file=RC, old="    if not itm.charged(it) or it.usage.recharge != us.MANUAL or itm.immaterial(it):",
         new="    if not itm.charged(it) or itm.immaterial(it):", suites=M, rule="charges that come back stay charges"),
    dict(id="p70-old-money", file=RC, old="int(silver / SILVER_PER_GOLD)", new="int(silver)", suites=M, rule="the shown number of package 69 is kept"),
]
