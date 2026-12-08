"""Opt-in learning data with one Windows writer per local profile."""

import json
import os
from dataclasses import asdict, dataclass, replace
from datetime import date
from enum import StrEnum
from pathlib import Path

from guideme.contracts import VerifiedSkillRequest
from guideme.skill_state import SkillPhase, SkillRun
from guideme.skills import is_catalog_lesson


LANGUAGE_CODES = ("en", "hi", "mr")
HISTORY_LIMIT = 30
_VERSION = 1
_MAX_BYTES = 8192


class Assistance(StrEnum):
    FULL = "full"
    HINTS = "hints"
    INDEPENDENT = "independent"


@dataclass(frozen=True, slots=True)
class Preferences:
    language: str = "en"
    text_scale: int = 1
    high_contrast: bool = False


@dataclass(frozen=True, slots=True)
class LessonSummary:
    skill_id: str
    skill_version: str
    outcome: str
    assistance: Assistance
    day: str


@dataclass(frozen=True, slots=True)
class LearningData:
    enabled: bool = False
    preferences: Preferences = Preferences()
    history: tuple[LessonSummary, ...] = ()


def _fields(value: object, names: str) -> dict:
    if type(value) is not dict or value.keys() != set(names.split()):
        raise ValueError
    return value


def _unique_object(pairs: list[tuple[str, object]]) -> dict:
    value = dict(pairs)
    if len(value) != len(pairs):
        raise ValueError
    return value


def _valid_preferences(prefs: Preferences) -> bool:
    return (
        type(prefs) is Preferences
        and type(prefs.language) is str and prefs.language in LANGUAGE_CODES
        and type(prefs.text_scale) is int and prefs.text_scale in (1, 2)
        and type(prefs.high_contrast) is bool
    )


def _decode(raw: bytes) -> LearningData:
    if len(raw) > _MAX_BYTES:
        raise ValueError
    data = _fields(json.loads(raw, object_pairs_hook=_unique_object), "version enabled preferences history")
    if type(data["version"]) is not int or data["version"] != _VERSION:
        raise ValueError
    if type(data["enabled"]) is not bool:
        raise ValueError
    prefs = Preferences(**_fields(data["preferences"], "language text_scale high_contrast"))
    records = data["history"]
    if not _valid_preferences(prefs) or type(records) is not list or len(records) > HISTORY_LIMIT:
        raise ValueError
    history = []
    for record in records:
        fields = _fields(record, "skill_id skill_version outcome assistance day")
        if any(type(value) is not str for value in fields.values()):
            raise ValueError
        request = VerifiedSkillRequest(fields["skill_id"], fields["skill_version"])
        if (not is_catalog_lesson(request) or fields["outcome"] != "completed"
                or date.fromisoformat(fields["day"]).isoformat() != fields["day"]):
            raise ValueError
        fields["assistance"] = Assistance(fields["assistance"])
        history.append(LessonSummary(**fields))
    result = LearningData(data["enabled"], prefs, tuple(history))
    if not result.enabled and result != LearningData():
        raise ValueError
    return result


class LearningStore:
    """Hold a nonblocking OS file lock for the lifetime of the app.

    A competing launch uses temporary defaults. Only the lock owner reads,
    removes staging files, or writes the authoritative snapshot.
    """

    def __init__(self, directory: Path | None) -> None:
        self._lock = None
        self._data = LearningData()
        self._invalid = False
        if os.name != "nt" or directory is None or not directory.is_absolute():
            return
        import msvcrt

        self._path = directory / "learning.json"
        self._pending = directory / "learning.pending"
        try:
            directory.mkdir(parents=True, exist_ok=True)
            lock = (directory / "learning.lock").open("a+b")
            try:
                lock.seek(0)
                msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
            except OSError:
                lock.close()
                return
            self._lock = lock
            self._pending.unlink(missing_ok=True)
            try:
                with self._path.open("rb") as source:
                    self._data = _decode(source.read(_MAX_BYTES + 1))
            except FileNotFoundError:
                pass
            except (ValueError, RecursionError):
                self._invalid = True
        except OSError:
            self.close()

    @property
    def data(self) -> LearningData:
        return self._data

    @property
    def writable(self) -> bool:
        return self._lock is not None

    @property
    def invalid(self) -> bool:
        return self._invalid

    def close(self) -> None:
        if self._lock is not None:
            self._lock.close()
            self._lock = None

    def enable(self, preferences: Preferences) -> bool:
        return (not self.data.enabled and _valid_preferences(preferences)
                and self._save(LearningData(True, preferences)))

    def disable(self) -> bool:
        # Replace the previous snapshot with a disabled, empty one in one step.
        return self._save(LearningData())

    def set_preferences(self, preferences: Preferences) -> bool:
        return (self.data.enabled and _valid_preferences(preferences)
                and self._save(replace(self.data, preferences=preferences)))

    def delete_history(self) -> bool:
        return self.data.enabled and self._save(replace(self.data, history=()))

    def reset(self) -> bool:
        return self.data.enabled and self._save(LearningData(True))

    def record_verified_lesson(self, run: SkillRun, assistance: Assistance) -> bool:
        """Accept only a completed run from the trusted verified lesson controller."""
        if (not self.writable or not self.data.enabled or type(run) is not SkillRun
                or run.phase is not SkillPhase.COMPLETE or type(assistance) is not Assistance):
            return False
        request = VerifiedSkillRequest(run.definition.skill_id, run.definition.version)
        if not is_catalog_lesson(request):
            return False
        summary = LessonSummary(
            request.skill_id, request.skill_version, "completed", assistance, date.today().isoformat(),
        )
        history = (*self.data.history, summary)[-HISTORY_LIMIT:]
        return self._save(replace(self.data, history=history))

    def _save(self, data: LearningData) -> bool:
        if not self.writable:
            return False
        raw = json.dumps({"version": _VERSION, **asdict(data)}, separators=(",", ":")).encode("ascii")
        if len(raw) > _MAX_BYTES:
            return False
        try:
            self._pending.unlink(missing_ok=True)
            with self._pending.open("xb") as target:
                target.write(raw)
                target.flush()
                os.fsync(target.fileno())
            os.replace(self._pending, self._path)
        except OSError:
            try:
                self._pending.unlink(missing_ok=True)
            except OSError:
                pass
            return False
        self._data = data
        self._invalid = False
        return True
