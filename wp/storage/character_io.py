"""Save / load a Character as JSON (D11). Only base values exist in the model, so
only base values are written (D6). No migrations, ever (D1): an unknown format
version is a clear error; nothing here is for files of older versions (owner, package 76).

File layout: {"format": "wipefinder.character", "version": 1, "character": {...}}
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

from wp.model.training_taken import TrainingTaken
from wp.storage import file_replace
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
from wp.model.class_types import (ClassActive, ClassInfo, ClassNumber, Metamagic, QualificationAbility, SpellDamage,
                                  SpellStatus)
from wp.model.experience import LevelRecord, XpEntry
from wp.model.source_row import SourceRow
from wp.model.notebook import Court, Drive, Lens, Quest, Quirk, Story
from wp.model.rule_set import Mechanics
from wp.model.summon_types import Creature, CreatureAttack, CreatureLine, CreatureSkill
from wp.model.template import Template
from wp.model.character import (Ability, AttackRecord, Character, Feat, Item, Language, LogEntry, Maneuver,
                                ResourcePool, RulesSettings, Seed, Spell, SpellUpgrade, Usage, WeaponEntry)
from wp.model.maneuver_records import GroupStance

FORMAT = "wipefinder.character"
VERSION = 1
TMP_SUFFIX = ".tmp"
BAK_SUFFIX = ".bak"

_TYPES = {cls.__name__: cls for cls in (
    Pool, Effect, OneShot, Status, Injury, PainEntry, PainProfile, Charge, Skill,
    NegativeTraits, Pick, Weapon, Ability, AttackRecord, Character, Feat, Item, Language, LogEntry, Maneuver,
    ResourcePool, PoolAction, PoolGrant, NaturalAttack, OwnCounter, RulesSettings, Seed, Spell, SpellUpgrade, Usage, WeaponEntry,
    GroupStance,
    Court, Drive, Lens, Quest, Quirk, Story, Template, ClassInfo, QualificationAbility, SpellDamage, XpEntry, LevelRecord, SourceRow,
    SpellStatus,
    Trigger, TriggerNote, TrainingTaken, Reroll, ClassNumber, ClassActive, Metamagic, Mechanics,
    Creature, CreatureAttack, CreatureLine, CreatureSkill)}


class StorageError(Exception):
    """A character file could not be read or written."""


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


def _decode(v):
    if isinstance(v, list):
        return tuple(_decode(x) for x in v)
    if isinstance(v, dict):
        if "_dict" in v:
            return {_decode(k): _decode(x) for k, x in v["_dict"]}
        name = v.get("_t")
        if name not in _TYPES:
            raise StorageError("unknown record type in file: %r" % (name,))
        cls = _TYPES[name]
        fields = {f.name for f in dataclasses.fields(cls)}
        # unknown fields are dropped on load (no migrations; CLAUDE.md, package 16 A8)
        return cls(**{k: _decode(x) for k, x in v.items() if k != "_t" and k in fields})
    return v


def dumps(ch):
    """The file text; NaN / inf are never written (review 5 F13: allow_nan=False -> StorageError)."""
    try:
        return json.dumps({"format": FORMAT, "version": VERSION, "character": _encode(ch)},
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
    if data.get("version") != VERSION:
        raise StorageError("unsupported character file version %r; this app reads version %d "
                           "(old files are not converted)" % (data.get("version"), VERSION))
    try:
        ch = _decode(data.get("character"))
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


def _readable(path):
    try:
        load(path)
        return True
    except StorageError:
        return False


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
        if os.path.exists(path) and _readable(path):
            shutil.copy2(path, path + BAK_SUFFIX)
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
    except OSError as e:
        raise StorageError("cannot read %s: %s" % (path, e))
    try:
        return loads(text)
    except StorageError as e:
        hint = " (a backup exists: %s)" % (path + BAK_SUFFIX) if os.path.exists(path + BAK_SUFFIX) else ""
        raise StorageError("%s: %s%s" % (os.path.basename(path), e, hint))


def load_with_backup(path):
    """Load the file, or the last good copy if the file is broken. Returns (character, source)."""
    try:
        return load(path), "file"
    except StorageError:
        bak = path + BAK_SUFFIX
        if not os.path.exists(bak):
            raise
        return load(bak), "backup"
