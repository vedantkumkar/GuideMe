"""Load reviewed skill data from the application's pinned bundle catalog."""

import json
import re
from dataclasses import dataclass
from enum import Enum
from hashlib import sha256
from pathlib import Path
from typing import NoReturn

from guideme.contracts import VerifiedSkillRequest


class Predicate(Enum):
    # The controlled reducer fixture uses these three synthetic predicates.
    AT_START = "at_start"
    AT_INTERMEDIATE = "at_intermediate"
    AT_FINISH = "at_finish"
    EXPLORER_THIS_PC = "explorer_this_pc"
    EXPLORER_LOCAL_DOCUMENTS = "explorer_local_documents"
    SETTINGS_HOME = "settings_home"
    SETTINGS_SYSTEM = "settings_system"
    SETTINGS_ACCESSIBILITY = "settings_accessibility"
    SETTINGS_TEXT_SIZE = "settings_text_size"


class SkillTarget(Enum):
    FIRST_CONTROL = "first_control"
    SECOND_CONTROL = "second_control"
    LOCAL_DOCUMENTS = "local_documents"
    ACCESSIBILITY = "accessibility"
    TEXT_SIZE = "text_size"


class SkillAction(Enum):
    ACTIVATE = "activate"


@dataclass(frozen=True, slots=True)
class SkillEnvironment:
    platform: str
    build: int
    locale: str


@dataclass(frozen=True, slots=True)
class SkillStep:
    step_id: str
    before: Predicate
    after: Predicate
    action: SkillAction
    target: SkillTarget
    instruction_key: str
    next_step: str | None


_NATIVE_EDGES = frozenset({
    (Predicate.EXPLORER_THIS_PC, SkillTarget.LOCAL_DOCUMENTS, Predicate.EXPLORER_LOCAL_DOCUMENTS),
    (Predicate.SETTINGS_HOME, SkillTarget.ACCESSIBILITY, Predicate.SETTINGS_ACCESSIBILITY),
    (Predicate.SETTINGS_SYSTEM, SkillTarget.ACCESSIBILITY, Predicate.SETTINGS_ACCESSIBILITY),
    (Predicate.SETTINGS_ACCESSIBILITY, SkillTarget.TEXT_SIZE, Predicate.SETTINGS_TEXT_SIZE),
})
_FIXTURE_PREDICATES = frozenset({Predicate.AT_START, Predicate.AT_INTERMEDIATE, Predicate.AT_FINISH})


def is_fixture_step(step: SkillStep) -> bool:
    return (step.before in _FIXTURE_PREDICATES and step.after in _FIXTURE_PREDICATES
            and step.target in (SkillTarget.FIRST_CONTROL, SkillTarget.SECOND_CONTROL))


def is_native_step(step: SkillStep) -> bool:
    return step.action is SkillAction.ACTIVATE and (step.before, step.target, step.after) in _NATIVE_EDGES


@dataclass(frozen=True, slots=True)
class SkillDefinition:
    skill_id: str
    version: str
    environment: SkillEnvironment
    intent_id: str
    # Order follows the reviewed success edges, starting at entry_step.
    steps: tuple[SkillStep, ...]
    terminal_predicate: Predicate


class SkillLoadError(Enum):
    UNREVIEWED = "unreviewed"
    CATALOG_CONFLICT = "catalog_conflict"
    UNAVAILABLE = "unavailable"
    INTEGRITY = "integrity"
    MALFORMED = "malformed"
    UNSUPPORTED_VERSION = "unsupported_version"
    INCOMPATIBLE = "incompatible"
    INVALID_GRAPH = "invalid_graph"


class RejectedSkill(ValueError):
    def __init__(self, reason: SkillLoadError) -> None:
        self.reason = reason
        super().__init__(reason.value)


@dataclass(frozen=True, slots=True)
class _BundleEntry:
    request: VerifiedSkillRequest
    filename: str
    digest: str


_BUNDLE_DIR = Path(__file__).with_name("bundled_skills")
# Register a resource and its reviewed SHA-256 in source when publishing a lesson.
_CATALOG: tuple[_BundleEntry, ...] = ()
_VERSION = "1.0"
_MAX_BYTES = 16_384
_MAX_STEPS = 32
_IDENTIFIER = re.compile(r"[a-z][a-z0-9_]{0,63}")
_LOCALE = re.compile(r"[a-z]{2,3}-[A-Z]{2}")


def is_catalog_lesson(request: VerifiedSkillRequest) -> bool:
    """Recognize an exact reviewed identity for a local learning summary."""
    return request.skill_version == _VERSION and sum(
        entry.request == request for entry in _CATALOG
    ) == 1


def load_skill(request: VerifiedSkillRequest, environment: SkillEnvironment) -> SkillDefinition:
    """Resolve an exact reviewed ID/version and check the supplied environment."""
    if (
        type(request) is not VerifiedSkillRequest
        or not _is_identifier(request.skill_id)
        or type(request.skill_version) is not str
    ):
        raise RejectedSkill(SkillLoadError.UNREVIEWED)
    if request.skill_version != _VERSION:
        raise RejectedSkill(SkillLoadError.UNSUPPORTED_VERSION)
    matches = [entry for entry in _CATALOG if entry.request == request]
    if not matches:
        raise RejectedSkill(SkillLoadError.UNREVIEWED)
    if len(matches) != 1:
        raise RejectedSkill(SkillLoadError.CATALOG_CONFLICT)
    entry = matches[0]
    try:
        with (_BUNDLE_DIR / entry.filename).open("rb") as resource:
            data = resource.read(_MAX_BYTES + 1)
    except OSError:
        raise RejectedSkill(SkillLoadError.UNAVAILABLE) from None
    if len(data) > _MAX_BYTES or sha256(data).hexdigest() != entry.digest:
        raise RejectedSkill(SkillLoadError.INTEGRITY)

    definition = _parse_skill(data, request)
    if not _valid_environment(environment) or definition.environment != environment:
        raise RejectedSkill(SkillLoadError.INCOMPATIBLE)
    return definition


def _is_identifier(value: object) -> bool:
    return type(value) is str and _IDENTIFIER.fullmatch(value) is not None


def _invalid() -> NoReturn:
    raise RejectedSkill(SkillLoadError.MALFORMED)


def _unique_fields(pairs: list[tuple[str, object]]) -> dict[str, object]:
    fields = {}
    for key, value in pairs:
        if key in fields:
            _invalid()
        fields[key] = value
    return fields


def _object(value: object, keys: str) -> dict:
    if type(value) is not dict or value.keys() != set(keys.split()):
        _invalid()
    return value


def _identifier(value: object) -> str:
    if not _is_identifier(value):
        _invalid()
    return value


def _valid_environment(environment: SkillEnvironment) -> bool:
    return (
        type(environment) is SkillEnvironment
        and type(environment.platform) is str
        and environment.platform == "windows"
        and type(environment.build) is int
        and 1 <= environment.build <= 999_999
        and type(environment.locale) is str
        and _LOCALE.fullmatch(environment.locale) is not None
    )


def _parse_skill(data: bytes, request: VerifiedSkillRequest) -> SkillDefinition:
    try:
        raw = json.loads(data.decode("utf-8"), object_pairs_hook=_unique_fields)
    except (ValueError, RecursionError):
        raise RejectedSkill(SkillLoadError.MALFORMED) from None

    fields = _object(raw, "schema_version skill_id version environment intent_id safety "
                         "entry_step terminal_predicate steps")
    if fields["schema_version"] != _VERSION or fields["version"] != request.skill_version:
        raise RejectedSkill(SkillLoadError.UNSUPPORTED_VERSION)
    if _identifier(fields["skill_id"]) != request.skill_id or fields["safety"] != "read_only":
        _invalid()
    environment = SkillEnvironment(**_object(fields["environment"], "platform build locale"))
    if not _valid_environment(environment):
        _invalid()

    raw_steps = fields["steps"]
    if type(raw_steps) is not list or not 1 <= len(raw_steps) <= _MAX_STEPS:
        _invalid()
    try:
        steps = [_parse_step(step) for step in raw_steps]
        terminal = Predicate(fields["terminal_predicate"])
    except ValueError:
        raise RejectedSkill(SkillLoadError.MALFORMED) from None
    ordered = _order_graph(steps, _identifier(fields["entry_step"]), terminal)
    return SkillDefinition(request.skill_id, request.skill_version, environment,
                           _identifier(fields["intent_id"]), ordered, terminal)


def _parse_step(raw: object) -> SkillStep:
    step = _object(raw, "id before after action target instruction_key next_step")
    parsed = SkillStep(
        _identifier(step["id"]), Predicate(step["before"]), Predicate(step["after"]),
        SkillAction(step["action"]), SkillTarget(step["target"]),
        _identifier(step["instruction_key"]),
        None if step["next_step"] is None else _identifier(step["next_step"]),
    )
    if not (is_fixture_step(parsed) or is_native_step(parsed)):
        _invalid()
    return parsed


def _order_graph(steps: list[SkillStep], entry: str, terminal: Predicate) -> tuple[SkillStep, ...]:
    remaining = {step.step_id: step for step in steps}
    if len(remaining) != len(steps):
        raise RejectedSkill(SkillLoadError.INVALID_GRAPH)
    ordered = []
    current: str | None = entry
    while current is not None:
        step = remaining.pop(current, None)
        if (
            step is None or step.before is step.after or step.before is terminal
            or (ordered and ordered[-1].after is not step.before)
        ):
            raise RejectedSkill(SkillLoadError.INVALID_GRAPH)
        ordered.append(step)
        current = step.next_step
    if remaining or ordered[-1].after is not terminal:
        raise RejectedSkill(SkillLoadError.INVALID_GRAPH)
    return tuple(ordered)
