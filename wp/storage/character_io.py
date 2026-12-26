"""Save / load a Character as JSON (D11). Only base values exist in the model, so
only base values are written (D6). Every file made by a released version opens in every later one (D1, package 80,
ARCH/compat.md): fields are only added, an older format goes through wp/storage/upgrades.py, and a file of a NEWER
version is never written over (NewerFile). Files made before the release are not looked after.

File layout: {"format": "wipefinder.character", "version": 1, "app": "2026.12.23", "character": {...}}
Dataclasses are written as {"_t": "ClassName", field: value...}; dicts as
{"_dict": [[key, value], ...]} (keeps int keys); tuples as lists.

Atomic write: text is built first, written to <path>.tmp, flushed and fsynced,
the previous file (only if it still reads correctly) is copied to <path>.bak,
then <path>.tmp replaces <path>. A failed write leaves the old file untouched.
"""
import dataclasses
import json
import os
import shutil

from wp import version as app_version
from wp.model.hand_sets import HandSet
from wp.model.training_taken import TrainingTaken
from wp.catalog import maker_words
from wp.storage import entry_fill, file_replace, upgrades
from wp.core.triggers import Trigger, TriggerNote
from wp.core.damage import Pool
from wp.core.effects import Effect, OneShot, Status
from wp.core.injuries import Injury
from wp.core.pain import PainEntry, PainProfile
from wp.core.rest import Charge
from wp.core.rerolls import Reroll
from wp.core.natural import NaturalAttack
from wp.core.resource_types import OwnCounter, PoolAction, PoolGrant
from wp.core.skills import Skill
from wp.core.statuses import NegativeTraits
from wp.core.weapons import Pick, Weapon
from wp.model.class_types import (AbilityMagic, ClassActive, ClassInfo, ClassNumber, Metamagic, QualificationAbility, SpellDamage,
                                  SpellStatus)
from wp.model.experience import LevelRecord, XpEntry
from wp.model.source_row import SourceRow
from wp.model.notebook import Court, Drive, Lens, Quest, Quirk, Story
from wp.model.rule_set import Mechanics
from wp.model.summon_types import Creature, CreatureAttack, CreatureLine, CreatureSkill
from wp.model.template import Template, TemplateAsk
from wp.model.asleep import Asleep
from wp.model.org_types import Organisation, OrgLine
from wp.model.character import (Ability, AttackRecord, Character, Feat, Item, Language, LogEntry, Maneuver,
                                ResourcePool, RulesSettings, Seed, Spell, SpellUpgrade, Special, StyleLine, Usage, WeaponEntry)
from wp.model.maneuver_records import After, GroupStance, LineSwitch

FORMAT = "wipefinder.character"
VERSION = 1
TMP_SUFFIX = ".tmp"
BAK_SUFFIX = ".bak"

_TYPES = {cls.__name__: cls for cls in (
    Pool, Effect, OneShot, Status, Injury, PainEntry, PainProfile, Charge, Skill,
    NegativeTraits, Pick, Weapon, Ability, AttackRecord, Character, Feat, Item, Language, LogEntry, Maneuver,
    ResourcePool, PoolAction, PoolGrant, NaturalAttack, OwnCounter, RulesSettings, Seed, Spell, SpellUpgrade, Usage, WeaponEntry,
    After, LineSwitch, GroupStance, Special, StyleLine, HandSet,
    Court, Drive, Lens, Quest, Quirk, Story, Template, ClassInfo, QualificationAbility, SpellDamage, XpEntry, LevelRecord, SourceRow,
    SpellStatus, Organisation, OrgLine,
    Trigger, TriggerNote, TrainingTaken, Reroll, ClassNumber, ClassActive, Metamagic, AbilityMagic, Mechanics,
    Creature, CreatureAttack, CreatureLine, CreatureSkill, Asleep, TemplateAsk)}


class StorageError(Exception):
    """A character file could not be read or written."""


class NewerFile(StorageError):
    """A character file of a newer version (package 80): it is never written over. `character` = what this version can
    read of it (None = nothing, only the message)."""

    def __init__(self, text, character=None):
        super().__init__(text)
        self.character = character


_GONE = object()                       # what this version cannot read of a newer file


# ------------------------------------------------------------------ encode

def _encode(v):
    if dataclasses.is_dataclass(v) and not isinstance(v, type):
        name = type(v).__name__
        if name not in _TYPES:
            raise StorageError("cannot save type %s" % name)
        out = {"_t": name}
        for f in dataclasses.fields(v):
            out[f.name] = _encode(getattr(v, f.name))
        return out
    if isinstance(v, dict):
        return {"_dict": [[_encode(k), _encode(x)] for k, x in v.items()]}
    if isinstance(v, (tuple, list)):
        return [_encode(x) for x in v]
    if v is None or isinstance(v, (bool, int, float, str)):
        return v
    raise StorageError("cannot save value of type %s" % type(v).__name__)


def _decode(v, lost=None):
    """lost None: an unknown record type is an error, unknown fields are dropped (package 16 A8). A list (a file that
    says its version): what this version does not know is left out and noted there."""
    if isinstance(v, list):
        return tuple(x for x in (_decode(y, lost) for y in v) if x is not _GONE)
    if isinstance(v, dict):
        if "_dict" in v:
            pairs = ((_decode(k, lost), _decode(x, lost)) for k, x in v["_dict"])
            return {k: x for k, x in pairs if k is not _GONE and x is not _GONE}
        name = v.get("_t")
        if name not in _TYPES:
            if lost is None:
                raise StorageError("unknown record type in file: %r" % (name,))
            lost.append(str(name))
            return _GONE
        cls = _TYPES[name]
        fields = {f.name for f in dataclasses.fields(cls)}
        kept = {}
        for k, x in v.items():
            if k == "_t":
                continue
            if k not in fields:
                if lost is not None:
                    lost.append("%s.%s" % (name, k))
                continue
            got = _decode(x, lost)
            if got is not _GONE:
                kept[k] = got
        return cls(**kept)
    return v


def dumps(ch):
    """The file text; NaN / inf are never written (review 5 F13: allow_nan=False -> StorageError)."""
    try:
        return json.dumps({"format": FORMAT, "version": VERSION, "app": app_version.VERSION, "character": _encode(ch)},
                          ensure_ascii=True, indent=1, sort_keys=False, allow_nan=False)
    except ValueError as e:
        raise StorageError("cannot save a value that is not a finite number: %s" % e)


def loads(text):
    try:
        data = json.loads(text)
    except (ValueError, RecursionError) as e:
        raise StorageError("file is not valid JSON: %s" % e)
    if not isinstance(data, dict) or data.get("format") != FORMAT:
        raise StorageError("not a WipeFinder character file")
    data = upgrades.run("character", data)
    app, got = data.get("app"), data.get("version")
    later = isinstance(got, int) and got > VERSION
    if not later and got != VERSION:
        raise StorageError("unsupported character file version %r; this app reads version %d" % (got, VERSION))
    newer = later or app_version.newer(app)
    if app_version.key(app) < app_version.key(maker_words.SINCE):
        data = maker_words.clean_tree(data)        # package 91: copies of the entries lose the words of their makers
    lost = [] if app or later else None            # a file made before the release loses silently what was dropped
    try:
        ch = _checked(data, lost)
    except StorageError as e:
        if newer or lost:
            raise NewerFile("made by a newer version and not readable: %s" % e)
        raise
    if newer or lost:
        raise NewerFile("made by a newer version (%s)" % ("format %d" % got if later else app), ch)
    return entry_fill.fill(ch, app)            # package 87A2 A3: what the taken abilities learned since


def _checked(data, lost):
    """The character of the data of a file, every value checked."""
    try:
        ch = _decode(data.get("character"), lost)
    except (TypeError, ValueError, KeyError, AttributeError, RecursionError) as e:
        raise StorageError("broken character data: %s" % e)
    if not isinstance(ch, Character):
        raise StorageError("file does not contain a character")
    from wp.storage import typecheck
    bad = typecheck.character_problem(ch)
    if bad:                            # review 5 F9: every value fits its field type, ids are unique
        raise StorageError("broken character data: %s" % bad)
    from wp.settings import schema as sch
    for key, value in ch.rules_settings.constants.items():
        wrong = sch.check_key(key, value) if key in sch.KEYS else None
        if wrong:                      # review 5 F6: a rule constant in the file keeps its limits
            raise StorageError("broken rule constant %s: %s" % (key, wrong[0]))
    return ch


# -------------------------------------------------------------- disk I/O

def _write_text(f, text):
    """Single place that writes the bytes (tests replace it to simulate a crash)."""
    f.write(text)


def _keep_good(path):
    """The file on the disk goes to <path>.bak when it reads correctly; a file of a newer version is not written over."""
    try:
        load(path)
    except NewerFile:
        raise StorageError("the file on the disk is of a newer version: it is not written over")
    except StorageError:
        return
    shutil.copy2(path, path + BAK_SUFFIX)


def save(ch, path):
    """Atomic save. The previous good file is kept as <path>.bak."""
    text = dumps(ch)                       # fail before touching the disk
    tmp = path + TMP_SUFFIX
    folder = os.path.dirname(os.path.abspath(path))
    os.makedirs(folder, exist_ok=True)
    try:
        with open(tmp, "w", encoding="utf-8", newline="\n") as f:
            _write_text(f, text)
            f.flush()
            os.fsync(f.fileno())
        if os.path.exists(path):
            _keep_good(path)
        file_replace.replace(tmp, path)
    except BaseException:
        if os.path.exists(tmp):
            os.remove(tmp)
        raise
    return path


def load(path):
    """Load a character; never changes any file. StorageError on any problem."""
    try:
        with open(path, "r", encoding="utf-8") as f:
            text = f.read()
    except (OSError, UnicodeDecodeError) as e:
        raise StorageError("cannot read %s: %s" % (path, e))
    try:
        return loads(text)
    except NewerFile:
        raise
    except StorageError as e:
        hint = " (a backup exists: %s)" % (path + BAK_SUFFIX) if os.path.exists(path + BAK_SUFFIX) else ""
        raise StorageError("%s: %s%s" % (os.path.basename(path), e, hint))


def load_with_backup(path):
    """Load the file, or the last good copy if the file is broken. Returns (character, source)."""
    try:
        return load(path), "file"
    except NewerFile:
        raise
    except StorageError:
        bak = path + BAK_SUFFIX
        if not os.path.exists(bak):
            raise
        return load(bak), "backup"
