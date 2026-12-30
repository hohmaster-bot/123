"""The Session of a draft (package 82, ARCH/creation.md): the existing parts of the program (catalog lists, cards,
hover, the forms of own entries) work on it, and every command they send becomes a CHOICE of the draft; the character
is built again. It never writes a character. Settings and catalogs are the ones of the program's Session."""
import copy
from dataclasses import replace

from wp.app import creation as cr
from wp.app import creation_gifts as gifts
from wp.app.session import TOPICS, ALL, DispatchResult, Session, topics_of
from wp.commands import CommandError
from wp.commands import dispatch as character_dispatch
from wp.commands import journal
from wp.model.character import ABILITIES
from wp.rules_data import rules as rd

CHANGED_TOPICS = (ALL,)                 # a rebuild: every block reads again
# a command that replaces an earlier choice about the same thing: {command: the params that name the thing}
REPLACES = {"set_mastery_pick": ("wid", "slot"), "set_ability_choice": ("fid",), "set_held_by": ("oid",),
            "set_weapon_use": ("wid",), "set_weapon_continues": ("iid",), "set_item_org": ("iid",)}
PLACING = ("equip_item", "unequip_item", "equip_hands", "unequip_hands", "move_item", "move_hand_item")
THING_COMMANDS = ("catalog_buy", "catalog_add", "add_own_item")
ITEM_KINDS = ("weapons", "armor_shields", "items")


class DraftSession(Session):
    going_back = False

    def __init__(self, real, draft, notes_title=""):
        self.real = real
        self.draft = draft
        self.notes_title = notes_title
        self.characters_dir, self.user_dir, self.clock = real.characters_dir, real.user_dir, real.clock
        self.character, self.name, self.dirty_since = None, "", None
        self._subscribers = []
        self._forget_steps()
        self.editor_mode = False
        self.notes = ()
        self.ask_focus = self.ask_typed = self.ask_on_self = self.ask_negative_state = None
        self.section = ""                  # "things" while the step of the things is open
        self.built = None
        self.past, self.future, self.kept = [], [], None         # package 87B: the draft before every change
        self.rebuild(tell=False)
        self.kept = copy.deepcopy(self.draft)

    # the settings, the themes and the catalogs are the program's own
    app = property(lambda self: self.real.app)
    themes = property(lambda self: self.real.themes)
    _catalogs = property(lambda self: self.real._catalogs)

    def settings(self, command, **params):
        return self.real.settings(command, **params)

    def theme_command(self, command, **params):
        return self.real.theme_command(command, **params)

    def catalog_command(self, kind, command, **params):
        done = self.real.catalog_command(kind, command, **params)
        if done.ok:
            for fn in list(self._subscribers):
                fn(self.CATALOG_TOPICS)
        return done

    def list_characters(self):
        return self.real.list_characters()

    def _journal(self):
        pass                               # a draft never writes a journal archive

    def save(self):
        pass

    def maybe_autosave(self):
        return False

    def close_question(self):
        return False

    def close(self, save=None):
        self.character = None

    def _refused_file(self, *a, **k):
        raise CommandError("a draft has no character files", "no_character")

    new = new_player = open = restore_backup = duplicate = rename = delete = export = import_file = _refused_file

    # ---------------------------------------------------------- the build
    def rebuild(self, tell=True):
        self.built = cr.build(self.draft, self, self.notes_title)
        self.character = self.built.character
        self.name = self.draft["name"]
        if tell:
            self._told()
        return self.built

    def _told(self):
        """A change that stays: undo can take it back; everybody reads the draft again."""
        if self.draft != self.kept:
            self.past.append(self.kept)
            self.future, self.kept = [], copy.deepcopy(self.draft)
        for fn in list(self._subscribers):
            fn(CHANGED_TOPICS)

    def change(self, **values):
        """Fields of the draft (name, rules, level, scores, training, money, notes, drives, quirks, food ...)."""
        rules = values.pop("rules", None)
        if rules is not None and rules != self.draft["rules"]:
            cr.set_rules(self.draft, rules)
        self.draft.update(values)
        return self.rebuild()

    def set_race(self, race_id="", own=""):
        self.draft["race"] = {"id": race_id, "own": own}
        return self.rebuild()

    def set_class(self, class_id="", own=None):
        self.draft["class"] = {"id": class_id, "own": dict(own or {})}
        return self.rebuild()

    def set_template(self, group, tid="", tier=""):
        """Package 87C: the family / the order; what was chosen for another one stays for the way back."""
        self.draft["templates"] = dict(self.draft["templates"], **{group: {"id": tid, "tier": tier}})
        return self.rebuild()

    def choose_template(self, tid, key, value="", label=""):
        """One free choice of a template: DispatchResult; a refused one is not kept."""
        old = self.draft["template_choices"]
        mine = dict(old.get(tid, {}), **{key: {"value": value, "label": label}})
        self.draft["template_choices"] = dict(old, **{tid: mine})
        self.rebuild(tell=False)
        bad = next(((reason, params) for command, reason, params in self.built.failed if command == "choose_template"), None)
        if bad is not None:
            self.draft["template_choices"] = old
        self.rebuild()
        return DispatchResult(bad is None, topics=CHANGED_TOPICS, reason=bad[0] if bad else "", params=dict(bad[1]) if bad else {})

    def remove(self, key):
        """A choice leaves the list: its training is free again."""
        cr.remove_step(self.draft, key)
        return self.rebuild()

    def result(self, key):
        return self.built.results.get(key)

    def steps(self, command=None, of=None):
        return [s for s in self.draft["steps"] if (command is None or s["cmd"] == command)
                and (of is None or s["of"] == of)]

    # ---------------------------------------------------------- a command of a reused part
    def dispatch(self, command, **params):
        gm = command == "gift"             # package 87B: the purchase inside is the choice, marked "gm"
        if gm:
            command, params = params["do"], dict(params.get("params") or {})
        elif command == gifts.GIVE_POINTS:
            gm = True
        elif command == "remove_gift":     # the prices after it follow: the draft is built again
            self.remove(params["key"])
            return DispatchResult(True, topics=CHANGED_TOPICS)
        of = params.pop("of", None)
        section = params.pop("section", None)
        try:
            with journal.stamped(""):
                if gm:
                    state, info = gifts.run(self.character, command, params)
                else:
                    done = character_dispatch(self.character, command, **params)
                    state, info = done.state, dict(done.info)
        except CommandError as e:
            return DispatchResult(False, reason=e.reason, params=dict(e.params), info={"text": str(e)})
        if state == self.character and not gm:
            return DispatchResult(True, topics=(), info=info)
        if of is None:
            # a gift of the training stays with another race or class: it hangs on none
            of = "" if gm else cr.owner_of(params)
        if section is None:
            take = command in THING_COMMANDS and (command == "add_own_item" or params.get("kind") in ITEM_KINDS)
            section = cr.THINGS if take or command in PLACING or command in ("set_food", "set_money") else ""
        stored = cr.to_refs(cr.pack_params(command, params), cr.made_by(self.built), command)
        before = list(self.draft["steps"])
        self._drop_replaced(command, stored)
        key = cr.add_step(self.draft, command, stored, of, section, gm)
        self.rebuild(tell=False)
        done = self.built.results[key]
        if not done.ok:                    # refused in the order of a build: not kept
            self.draft["steps"] = before
            self.rebuild(tell=False)
            return DispatchResult(False, reason=done.reason, params=done.params)
        self._told()
        return DispatchResult(True, topics=CHANGED_TOPICS, info=dict(done.info, step=key))

    def _drop_replaced(self, command, params):
        if command in PLACING:
            what = params.get("iid")
            self.draft["steps"] = [s for s in self.draft["steps"]
                                   if not (s["cmd"] in PLACING and s["params"].get("iid") == what)]
            return
        keys = REPLACES.get(command)
        if keys:
            self.draft["steps"] = [s for s in self.draft["steps"] if not (
                s["cmd"] == command and all(s["params"].get(k) == params.get(k) for k in keys))]

    def _record(self, before, command):
        pass                               # no combat log for a draft

    def can_undo(self):
        return bool(self.past)

    def can_redo(self):
        return bool(self.future)

    def undo(self, times=1):
        return self._go(self.past, self.future, times)

    def redo(self, times=1):
        return self._go(self.future, self.past, times)

    def _go(self, source, other, times=1):
        """The draft from before the last change (package 87B). It stays the same dict: the window holds it."""
        if not source:
            return DispatchResult(False, reason="nothing_to_undo")
        for _i in range(min(times, len(source))):          # package 92: a held key, built once
            other.append(self.kept)
            self.kept = source.pop()
        self.draft.clear()
        self.draft.update(copy.deepcopy(self.kept))
        self.going_back = True             # the fields themselves take their old values
        try:
            self.rebuild()
        finally:
            self.going_back = False
        return DispatchResult(True, topics=CHANGED_TOPICS)

    def run_quick(self, button):
        return DispatchResult(False, reason="no_character")


def numbers(session):
    """The numbers of the line under every step: {hp, bp, balance, ac, melee, ranged, fort, ref, will, spirit, mana,
    training, money}."""
    res, sheet, defense = session.view("resources"), session.view("sheet"), session.view("defense")
    out = {k: res[k]["max"] for k in ("hp", "bp", "balance", "spirit", "mana")}
    # package 90: the balance maximum counts the BP of now; a draft has none yet, the finished hero has them all
    out["balance"] += max(0, res["bp"]["max"] - res["bp"]["current"])
    out["ac"] = defense["modes"]["front"]
    out["melee"], out["ranged"] = sheet["attack_melee"]["total"], sheet["attack_ranged"]["total"]
    out.update({k: sheet["stats"][k].total for k in ("fort", "ref", "will")})
    ch = session.character
    out["training"], out["money"] = ch.training, ch.coins
    return out
