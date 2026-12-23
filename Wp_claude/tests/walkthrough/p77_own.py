"""Package 77 B, the owner's main goal: the player makes HIS OWN entries from the window, the program is not changed: a thing, a
weapon, a spell with a status, a status, a feat, an ability with charges, one with an own resource, a passive bonus, a choice of
options, a monthly ability, a natural attack, a race, a class. Every step makes one, puts it on the character and looks at the number
it changes. RESULTS = (kind, can, where it breaks) for CHECK77_PLAY.md."""
from p77_kit import pump
from p77_story import attack, catalog, find, fill, par, res, save, sheet, step

OPTIONS, OWN_CHOICE = ("\u041f\u0443\u0442\u044c \u043e\u0433\u043d\u044f", "\u041f\u0443\u0442\u044c \u0432\u043e\u0434\u044b"), "\u0414\u0430\u0440"
RESULTS = []
LABEL = "\u041c\u043e\u0451"                                      # the own catalog file
RING, SWORD, SPELL, FEAT = ("\u041a\u043e\u043b\u044c\u0446\u043e \u0441\u0438\u043b\u044b", "\u0421\u0432\u043e\u0439 \u043c\u0435\u0447",
                            "\u0421\u0432\u043e\u0451 \u0437\u0430\u043a\u043b\u0438\u043d\u0430\u043d\u0438\u0435", "\u0421\u0432\u043e\u0439 \u0444\u0438\u0442")
CHARGED, POOLED, PASSIVE, MONTHLY = ("\u0417\u0430\u0440\u044f\u0434\u044b", "\u042f\u0440\u043e\u0441\u0442\u044c", "\u0421\u0442\u043e\u0439\u043a\u043e\u0441\u0442\u044c",
                                     "\u0420\u0430\u0437 \u0432 \u043c\u0435\u0441\u044f\u0446")
HIDE = "\u0428\u043a\u0443\u0440\u0430"
RACE, CLASS = "\u0421\u0432\u043e\u044f \u0440\u0430\u0441\u0430", "\u0421\u0432\u043e\u0439 \u043a\u043b\u0430\u0441\u0441"


VIEWS = {"weapons": "weapon", "spells": "spell", "feats": "feat", "race_abilities": "race_ability", "classes": "class",
         "class_abilities": "class_ability"}


def own(p, catalog_kind, name, tables=(), **values):
    """A new entry of the own file: the type, "new entry", the form, Save."""
    p.editor(True)
    kind, cat = catalog_kind, catalog(p)
    packs = kind == "packs"
    if packs != cat.packs_tab():
        cat.show_packs(packs)
    if not packs:
        cat.kind.setCurrentIndex(cat.kind.findData(kind))
    p.type(cat.search, "")
    p.win.create_chooser = None
    p.click(cat.buttons["new_entry"], force=True)
    if p.win.create_chooser is not None:             # package 79b: the type first, then its form
        view = VIEWS.get(kind) or ("worn" if "slot" in values else "thing")
        chooser = p.win.create_chooser
        if "slot" in values:
            p.choose(chooser.slot, value=values.pop("slot"))
        p.click(chooser.buttons[view])
    d = p.win.form_dialog
    for sec in getattr(d, "sections", {}).values():  # a folded part is opened by its title
        if not sec.opened():
            p.click(sec.button)
    fill(p, d, name=name, **values)
    for key, rows in tables:
        t = d.widgets[key]
        for cells in rows:
            p.click(t.add_button, force=True)
            r = t.table.rowCount() - 1
            for k, v in cells.items():
                put(p, t, r, k, v)
    save(p, d)
    return find(p, kind, name, packs=packs)


def put(p, t, r, key, value):
    """A cell of a table of a form: a choice or a typed text."""
    c = [col.key for col in t.field.columns].index(key)
    w = t.table.cellWidget(r, c)
    if w is not None and w.findData(value) >= 0:
        p.choose(w, value=value)
    else:
        t.set_cell(r, key, value)


def effect(p, target, value, open_with, **more):
    """The effect editor of the picked row: a target in words, a number, Add."""
    d = open_with()
    d = d if hasattr(d, "offers") else p.win.effect_dialog
    word = next(w for tid, w in d.offers if tid == target)
    p.type(d.target.lineEdit(), word)
    p.type(d.value, str(value))
    for k, v in more.items():
        p.choose(getattr(d, k), value=v)
    p.click(d.buttons["add"], force=True)
    if d.message.text():
        raise RuntimeError("the effect: " + d.message.text())
    return d


def fx(p, cat, target, value, **more):
    """"Effects" of the picked catalog row (a dialog that is already open stays; the entry is saved to the own file)."""
    def go():
        p.click(cat.buttons["effects"], force=True)
        return p.win.effect_dialog
    return effect(p, target, value, go, **more)


def add(p, cat):
    p.click(cat.buttons["add"], force=True)
    return p.message()


def made(p, kind, ok, note=""):
    RESULTS.append((kind, bool(ok), note))
    p.check("own %s: made in the window, on the character, works" % kind, True, bool(ok))


@step("20", "own thing: a ring with +2 to Strength")
def s20(p):
    was = p.ch.abilities["str"].base if hasattr(p.ch.abilities, "keys") else 0
    cat = own(p, "items", RING, slot="fingers", weight_l="0.1")
    cat = find(p, "items", RING)
    fx(p, cat, "stat:str", 2)
    cat = find(p, "items", RING)
    add(p, cat)
    p.editor(False)
    it = next(i for i in p.ch.items if i.name == RING)
    before = par(p, "attack_melee")
    page = p.tab("inventory")
    r = next(k for k, x in enumerate(page.rows) if x[0] == it.iid)
    p.row(page.table, r)
    p.click(page.buttons["wear"] if "wear" in page.buttons else page.buttons["equip"], force=True)
    made(p, "item", int(par(p, "attack_melee").replace("\u2212", "-")) == int(before.replace("\u2212", "-")) + 1, "%s %s -> %s" % (was, before, par(p, "attack_melee")))


@step("21", "own weapon: d10, the group of the simple weapons, an attack of its own")
def s21(p):
    cat = own(p, "weapons", SWORD, tables=(("groups", ({"group": "basic_simple"},)),), kind="weapon", attack_kind="melee", damage_medium="1d10",
              dmg_type="slashing", crit_range=19, crit_mult=2, hands="1", weight_l="4")
    add(p, cat)
    p.editor(False)
    page = p.tab("inventory")
    it = next(i for i in p.ch.items if i.name == SWORD)
    r = next(k for k, x in enumerate(page.rows) if x[0] == it.iid)
    p.row(page.table, r)
    p.click(page.buttons["hands"], force=True)
    row = attack(p, SWORD)
    made(p, "weapon", "1d10" in " ".join(p.texts(p.win.blocks["attacks"])) if "attacks" in p.win.blocks else row is not None, str(row)[:80])


@step("22", "own spell with a status: +4 to the armor for 3 rounds")
def s22(p):
    cat = own(p, "spells", SPELL, tables=(("status_block", ({"name": SPELL, "kind": "buff", "rounds": "3", "text": "x"},)),), circle="1")
    add(p, cat)
    sp = p.tab("spells")
    r = next(k for k, x in enumerate(sp.rows) if x[2] == SPELL)
    p.row(sp.table, r)
    p.answer(yes=True, on_self=True)
    p.click(sp.buttons["cast"], force=True)
    made(p, "spell with a status", any(s.name == SPELL and s.active and s.remaining == 3 for s in p.ch.statuses), p.message()[:120])


@step("23", "own feat with +1 to the will")
def s23(p):
    cat = own(p, "feats", FEAT, cost="0")
    fx(p, cat, "save:will", 1)
    before = par(p, "will")
    cat = find(p, "feats", FEAT)
    add(p, cat)
    p.editor(False)
    made(p, "feat", par(p, "will") != before, "%s -> %s" % (before, par(p, "will")))


def ability(p, name, **kw):
    cl = p.tab("class")
    p.click(cl.buttons["add_own"], force=True)
    d = cl.own_dialog
    p.type(d.title, name)
    for k, v in kw.items():
        w = getattr(d, k)
        p.choose(w, value=v) if hasattr(w, "findData") else p.type(w, str(v))
    from p77_story import ok_of
    p.click(ok_of(d), force=True)
    f = next(f for f in p.ch.feats if f.title == name)
    cl = p.tab("class")
    p.row(cl.table, next(i for i, r in enumerate(cl.rows) if r[0] == f.fid))
    return cl, f.fid


def feat(p, fid):
    return next(f for f in p.ch.feats if f.fid == fid)


@step("24", "own abilities: with charges, a passive one, on / off, monthly")
def s24(p):
    cl, fid = ability(p, CHARGED, mode="active", charges=3, recharge="short_rest")
    p.check("3 charges", 3, feat(p, fid).usage.charges_current)
    q = p.win.blocks["quick_access"].panel
    d = q.open_chooser(3)
    p.click(d.kinds["ability"], force=True)
    p.type(d.search, CHARGED)
    d.list.setCurrentRow(0)
    p.click(d.ok, force=True)
    q.press(3)
    pump()
    made(p, "ability with charges", feat(p, fid).usage.charges_current == 2, "used from the quick panel: 3 -> %d" % feat(p, fid).usage.charges_current)
    before = par(p, "fort")
    cl, fid = ability(p, PASSIVE, mode="permanent")
    effect(p, "save:fort", 1, lambda: (p.click(cl.buttons["effects"], force=True), p.win.effect_dialog)[1])
    made(p, "passive bonus", par(p, "fort") != before, "%s -> %s" % (before, par(p, "fort")))
    cl, fid = ability(p, MONTHLY, mode="active", charges=1, recharge="cycle_end")
    made(p, "monthly ability", feat(p, fid).usage.recharge == "cycle_end")


@step("25", "own ability with an own resource; a natural attack")
def s25(p):
    p.editor(True)
    cl, fid = ability(p, POOLED, mode="permanent")
    p.click(cl.buttons["own_edit"], force=True)
    d = p.win.form_dialog
    t = d.widgets["pools"]
    p.click(t.add_button, force=True)
    put(p, t, 0, "name", POOLED)
    put(p, t, 0, "max", "4")
    t = d.widgets["natural_attacks"]
    p.click(t.add_button, force=True)
    for k, v in (("name", "\u041a\u043e\u0433\u0442\u0438"), ("dice", "1d6"), ("damage_type", "slashing"), ("damage_mult", "1.5")):
        put(p, t, 0, k, v)
    save(p, d)
    p.editor(False)
    p.check("the own resource is in the block of the resources", True, POOLED in p.texts(p.win.blocks["resources"]))
    made(p, "ability with an own resource", (p.ch.pools[-1].name, p.ch.pools[-1].current) == (POOLED, 4))
    row = attack(p, "\u041a\u043e\u0433\u0442\u0438")
    text = " ".join(v.text() for v in row.values() if hasattr(v, "text"))
    made(p, "natural attack", "1d6+6" in text, "Str 16 + 2 of the ring = +4 x 1.5 = +6: " + text)


@step("26", "own race: a pack with an own ability")
def s26(p):
    cat = own(p, "race_abilities", HIDE, race="svoya")
    fx(p, cat, "save:fort", 1)
    hide = "race_abilities:" + cat.selected().id
    p.editor(True)
    cat = own(p, "packs", RACE, tables=(("entries", ({"entry": hide},)),), pack_kind="race")
    add(p, cat)
    made(p, "race", (p.tab("race").name.text(), any(f.title == HIDE for f in p.ch.feats)) == (RACE, True), p.tab("race").name.text())


@step("27", "own class")
def s27(p):
    p.answer(text="\u041f\u0451\u0442\u0440")
    p.menu("new_character")
    p.editor(True)
    d10 = own(p, "classes", CLASS, hit_die=10, bab_growth="good")
    add(p, d10)
    p.editor(False)
    p.check("own class d10: HP 10, melee attack +1", ((10, 10), "+1"), (res(p, "hp"), par(p, "attack_melee")))
    made(p, "class", p.ch.class_info.name == CLASS)


@step("28", "own choice of options: two own options of a class, one may be taken")
def s28(p):
    cid = p.ch.class_info.cid
    for name in OPTIONS:
        p.editor(True)
        cat = own(p, "class_abilities", name, **{"class": cid, "group": "svoy_vybor", "pick": "1", "option": name})
        add(p, cat)
    text = p.win.page_windows["catalogs"].message.text()
    p.editor(False)
    made(p, "choice of options", OPTIONS[1] in text and "2" in text, "one of two may be taken, the second one: a warning, never a refusal")
    p.editor(True)
    cat = own(p, "class_abilities", OWN_CHOICE, **{"class": cid, "choice": "stat"})
    add(p, cat)
    d = p.win.choices_dialog
    fid = next(iter(d.combos))
    p.choose(d.combos[fid], value="str")
    from p77_story import ok_of
    p.click(ok_of(d), force=True)
    p.editor(False)
    p.check("an own ability that asks a stat: the answer is kept", "str", next(f.choice for f in p.ch.feats if f.fid == fid))
