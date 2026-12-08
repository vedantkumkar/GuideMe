import json
from concurrent.futures import ThreadPoolExecutor
from copy import copy, deepcopy
from dataclasses import FrozenInstanceError, asdict
from unittest import TestCase
from uuid import uuid4

from guideme.privacy import Decision, Operation, check_policy
from guideme.provider_settings import ProviderSettings, SessionBudget, SessionLimits


class ProviderSettingsTests(TestCase):
    def test_explicit_model_and_bounded_nonsecret_export(self):
        settings = ProviderSettings("example-model.1", deadline_seconds=1, max_retries=1)
        self.assertEqual(json.loads(json.dumps(asdict(settings))), {
            "model_id": "example-model.1", "deadline_seconds": 1, "max_retries": 1,
        })
        self.assertEqual(ProviderSettings("fixture").deadline_seconds, 10)
        self.assertEqual(ProviderSettings("fixture").max_retries, 0)
        with self.assertRaises(FrozenInstanceError):
            settings.max_retries = 5
        with self.assertRaises(TypeError):
            ProviderSettings("fixture", api_key="synthetic")

    def test_reject_malformed_configuration(self):
        for model in (None, 1, "", "x" * 129, "x\n", "a/b", "https://fixture", "x?key=y"):
            with self.assertRaisesRegex(ValueError, "^Invalid model identifier.$"):
                ProviderSettings(model)
        for seconds in (-1, 0, 11, True, float("inf"), float("nan")):
            with self.assertRaises(ValueError):
                ProviderSettings("fixture", deadline_seconds=seconds)
        for retries in (-1, 2, False, 1.0):
            with self.assertRaises(ValueError):
                ProviderSettings("fixture", max_retries=retries)

    def test_reject_malformed_call_and_money_limits(self):
        for value in (None, True, "1", -1, 0.5, float("nan"), float("inf"), 2**63):
            with self.assertRaises(ValueError):
                SessionLimits(max_usd_micros=value)
            with self.assertRaises(ValueError):
                SessionLimits(max_calls=value)
        with self.assertRaises(ValueError):
            SessionLimits(max_calls=2**31)
        with self.assertRaises(ValueError):
            SessionBudget({"max_calls": 5})

    def test_zero_defaults_and_each_zero_ceiling_block(self):
        for budget in (SessionBudget(), SessionBudget(SessionLimits(0, 1)), SessionBudget(SessionLimits(1, 0))):
            self.assertIsNone(budget.reserve(permitted=True, worst_case_usd_micros=1))
            self.assertEqual(budget.reserved, (0, 0))

    def test_unknown_cost_and_disallowed_requests_consume_nothing(self):
        budget = SessionBudget(SessionLimits(1, 10))
        for amount in (None, -1, 0, 0.1, float("nan"), float("inf"), True, "1", 11):
            self.assertIsNone(budget.reserve(permitted=True, worst_case_usd_micros=amount))
        for permission in (False, None, 1, "yes"):
            self.assertIsNone(budget.reserve(permitted=permission, worst_case_usd_micros=1))
        self.assertEqual(budget.reserved, (0, 0))

    def test_single_slot_stale_completion_and_conservative_accounting(self):
        budget = SessionBudget(SessionLimits(3, 10))
        self.assertFalse(budget.finish(None))
        first = budget.reserve(permitted=True, worst_case_usd_micros=6)
        self.assertIsNotNone(first)
        self.assertEqual(budget.reserved, (1, 6))
        self.assertIsNone(budget.reserve(permitted=True, worst_case_usd_micros=1))
        self.assertTrue(budget.finish(first))
        self.assertIsNone(budget.reserve(permitted=True, worst_case_usd_micros=5))
        second = budget.reserve(permitted=True, worst_case_usd_micros=4)
        self.assertIsNotNone(second)
        self.assertFalse(budget.finish(first))
        self.assertTrue(budget.finish(second))
        self.assertEqual(budget.reserved, (2, 10))
        self.assertIsNone(budget.reserve(permitted=True, worst_case_usd_micros=1))

    def test_concurrent_reservations_and_call_ceiling(self):
        budget = SessionBudget(SessionLimits(1, 20))
        with ThreadPoolExecutor(max_workers=4) as pool:
            futures = [pool.submit(budget.reserve, permitted=True, worst_case_usd_micros=1) for _ in range(12)]
        reservations = [token for token in (future.result() for future in futures) if token is not None]
        self.assertEqual(len(reservations), 1)
        self.assertTrue(budget.finish(reservations[0]))
        self.assertIsNone(budget.reserve(permitted=True, worst_case_usd_micros=1))
        self.assertEqual(budget.reserved, (1, 1))

    def test_copy_cannot_duplicate_a_session_allowance(self):
        budget = SessionBudget(SessionLimits(1, 1))
        for duplicate in (copy, deepcopy):
            with self.assertRaises(TypeError):
                duplicate(budget)
        self.assertEqual(budget.reserved, (0, 0))

    def test_configured_budget_grants_no_platform_permissions(self):
        budget = SessionBudget(SessionLimits(1, 1))
        self.assertIsNotNone(budget.reserve(permitted=True, worst_case_usd_micros=1))
        for operation in Operation:
            decision, _ = check_policy(operation, None, None, uuid4(), None)
            self.assertIsNot(decision, Decision.ALLOW)
