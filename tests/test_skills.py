import json
from dataclasses import replace
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from guideme import skills
from guideme.contracts import VerifiedSkillRequest
from guideme.skills import RejectedSkill, SkillEnvironment, SkillLoadError, load_skill


FIXTURE = Path(__file__).with_name("fixtures") / "skill-1.0.json"
REQUEST = VerifiedSkillRequest("controlled_fixture", "1.0")
ENVIRONMENT = SkillEnvironment("windows", 26200, "en-US")
REVIEWED_ENTRY = skills._BundleEntry(
    REQUEST, FIXTURE.name, "63f2beecbd60f0b1c66a092daa92de537bdfa41f7d56f49352a71113a7d276d8"
)


def load_fixture():
    with patch.object(skills, "_BUNDLE_DIR", FIXTURE.parent), patch.object(skills, "_CATALOG", (REVIEWED_ENTRY,)):
        return load_skill(REQUEST, ENVIRONMENT)


class SkillLoaderTests(TestCase):
    def assert_rejected(self, reason, request=REQUEST, environment=ENVIRONMENT):
        with self.assertRaises(RejectedSkill) as rejection:
            load_skill(request, environment)
        self.assertIs(rejection.exception.reason, reason)
        self.assertEqual(str(rejection.exception), reason.value)

    def assert_rejected_bytes(self, data, reason=SkillLoadError.MALFORMED, *, reviewed=True):
        with TemporaryDirectory() as directory:
            bundle = Path(directory)
            (bundle / FIXTURE.name).write_bytes(data)
            # Pin malformed fixtures so the structural path is exercised after integrity passes.
            entry = replace(REVIEWED_ENTRY, digest=sha256(data).hexdigest()) if reviewed else REVIEWED_ENTRY
            with patch.object(skills, "_BUNDLE_DIR", bundle), patch.object(skills, "_CATALOG", (entry,)):
                self.assert_rejected(reason)

    def test_reviewed_version_loads_in_graph_order(self):
        skill = load_fixture()
        self.assertEqual(skill.skill_id, REQUEST.skill_id)
        self.assertEqual(skill.version, REQUEST.skill_version)
        self.assertEqual(skill.environment, ENVIRONMENT)
        self.assertEqual([step.step_id for step in skill.steps], ["first", "second"])
        self.assertIs(skill.steps[-1].after, skill.terminal_predicate)

    def test_unknown_ambiguous_and_path_shaped_requests_abstain(self):
        self.assert_rejected(SkillLoadError.UNREVIEWED)
        with patch.object(skills, "_CATALOG", (REVIEWED_ENTRY, REVIEWED_ENTRY)):
            self.assert_rejected(SkillLoadError.CATALOG_CONFLICT)
            self.assert_rejected(SkillLoadError.UNREVIEWED, VerifiedSkillRequest("../skill", "1.0"))
            self.assert_rejected(SkillLoadError.UNREVIEWED, VerifiedSkillRequest("unreviewed", "1.0"))
            self.assert_rejected(SkillLoadError.UNSUPPORTED_VERSION, replace(REQUEST, skill_version="2.0"))

    def test_bundle_bytes_must_be_available_bounded_and_unchanged(self):
        self.assert_rejected_bytes(FIXTURE.read_bytes() + b"\n", SkillLoadError.INTEGRITY, reviewed=False)
        self.assert_rejected_bytes(b" " * 16_385, SkillLoadError.INTEGRITY)
        with TemporaryDirectory() as directory, patch.object(skills, "_BUNDLE_DIR", Path(directory)):
            with patch.object(skills, "_CATALOG", (REVIEWED_ENTRY,)):
                self.assert_rejected(SkillLoadError.UNAVAILABLE)

    def test_environment_must_match_exactly(self):
        with patch.object(skills, "_BUNDLE_DIR", FIXTURE.parent), patch.object(skills, "_CATALOG", (REVIEWED_ENTRY,)):
            for environment in (
                replace(ENVIRONMENT, platform="android"), replace(ENVIRONMENT, build=26100),
                replace(ENVIRONMENT, build=26200.0), replace(ENVIRONMENT, locale="en-GB"),
            ):
                with self.subTest(environment=environment):
                    self.assert_rejected(SkillLoadError.INCOMPATIBLE, environment=environment)

    def test_malformed_json_and_duplicate_fields_fail_closed(self):
        fixture = FIXTURE.read_bytes()
        for index, data in enumerate((
            b"\xff", b'{"bad":', b"[" * 5000 + b"]" * 5000, b"null",
            fixture.replace(b'"id": "first"', b'"id": "mismatch", "id": "first"'),
            fixture.replace(b"26200", b"NaN"),
        )):
            with self.subTest(case=index):
                self.assert_rejected_bytes(data)

    def test_closed_schema_and_known_semantics(self):
        for field, value in (
            ("schema_version", "1.1"), ("version", "2.0"),
            ("skill_id", "wrong_identity"), ("script", "untrusted_payload"),
            ("safety", "automation"), ("intent_id", "a" * 65),
            ("environment", {"platform": "windows", "build": True, "locale": "en-US"}),
            ("terminal_predicate", "python_eval"), ("steps", []), ("steps", [None] * 33),
        ):
            with self.subTest(field=field, value=value):
                data = json.loads(FIXTURE.read_bytes())
                data[field] = value
                reason = SkillLoadError.UNSUPPORTED_VERSION if field.endswith("version") else SkillLoadError.MALFORMED
                self.assert_rejected_bytes(json.dumps(data).encode(), reason)
        for field, value in (
            ("before", {"op": "eval"}), ("after", "unknown"), ("action", "execute"),
            ("before", "settings_home"), ("target", "screen_coordinates"), ("target", "accessibility"),
            ("instruction_key", "https://example.invalid"),
            ("extra", True),
        ):
            with self.subTest(step_field=field):
                data = json.loads(FIXTURE.read_bytes())
                data["steps"][0][field] = value
                self.assert_rejected_bytes(json.dumps(data).encode())

    def test_invalid_graphs_fail_closed(self):
        for index, field, value in (
            (None, "entry_step", "missing"), (None, "terminal_predicate", "at_start"),
            (0, "id", "first"), (0, "next_step", "first"), (1, "next_step", "first"),
            (1, "next_step", "missing"), (1, "next_step", None), (1, "after", "at_start"),
            (0, "before", "at_start"), (0, "after", "at_start"),
        ):
            with self.subTest(index=index, field=field, value=value):
                data = json.loads(FIXTURE.read_bytes())
                node = data if index is None else data["steps"][index]
                node[field] = value
                self.assert_rejected_bytes(json.dumps(data).encode(), SkillLoadError.INVALID_GRAPH)
