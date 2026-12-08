import ctypes
import json
import os
import pickle
from contextlib import contextmanager, redirect_stderr, redirect_stdout
from io import StringIO
from unittest import TestCase, skipUnless
from unittest.mock import Mock, patch
from uuid import uuid4

from guideme import credentials
from guideme.credentials import GeminiVault, SecretKey, VaultStatus


def fixture_key():
    return SecretKey(("synthetic-" + uuid4().hex).encode("ascii"))


class VaultTests(TestCase):
    def setUp(self):
        self.api = Mock(spec=["CredReadW", "CredWriteW", "CredDeleteW", "CredFree"])
        with patch.object(credentials, "_load_api", return_value=self.api):
            self.vault = GeminiVault()
        self.last_error = self.enterContext(patch.object(ctypes, "get_last_error", create=True))
        self.key = fixture_key()

    def return_record(self, item):
        pointer = ctypes.pointer(item)

        def read(target, kind, flags, output):
            self.assertEqual((target, kind, flags), ("GuideMe/Gemini", 1, 0))
            ctypes.cast(output, ctypes.POINTER(credentials._CredentialPtr))[0] = pointer
            return True

        self.api.CredReadW.side_effect = read

    def test_write_and_read_only_blob_in_fixed_user_local_slot(self):
        def write(pointer, flags):
            item = ctypes.cast(pointer, credentials._CredentialPtr).contents
            self.assertEqual((item.TargetName, item.Type, item.Persist, flags), ("GuideMe/Gemini", 1, 2, 0))
            self.assertFalse(any((item.UserName, item.Comment, item.Flags, item.AttributeCount,
                                  item.TargetAlias, item.Attributes)))
            value = ctypes.string_at(item.CredentialBlob, item.CredentialBlobSize)
            blob = (ctypes.c_ubyte * len(value)).from_buffer_copy(value)
            self.return_record(credentials._Credential(
                Type=1, TargetName=item.TargetName, CredentialBlob=blob, CredentialBlobSize=len(blob)))
            return True

        self.api.CredWriteW.side_effect = write
        self.assertIs(self.vault.write(self.key), VaultStatus.OK)
        status, retrieved = self.vault.read()
        self.assertIs(status, VaultStatus.OK)
        self.assertTrue(retrieved.reveal() == self.key.reveal())
        self.api.CredFree.assert_called_once()

    def test_missing_delete_and_backend_denials(self):
        self.api.CredReadW.return_value = self.api.CredDeleteW.return_value = False
        self.last_error.return_value = 1168
        self.assertEqual(self.vault.read(), (VaultStatus.MISSING, None))
        self.assertTrue(self.vault.status().setup_available)
        self.assertIs(self.vault.delete(), VaultStatus.OK)
        self.api.CredDeleteW.assert_called_once_with("GuideMe/Gemini", 1, 0)
        for code in (0, 5, 1312):
            self.last_error.return_value = code
            self.assertFalse(self.vault.status().setup_available)
            self.assertIs(self.vault.delete(), VaultStatus.UNAVAILABLE)
        self.api.CredWriteW.return_value = False
        self.assertIs(self.vault.write(self.key), VaultStatus.UNAVAILABLE)
        self.api.CredFree.assert_not_called()

    def test_unavailable_loader_disables_setup(self):
        for loader in (Mock(return_value=None), Mock(side_effect=OSError("private detail"))):
            with patch.object(credentials, "_load_api", loader):
                vault = GeminiVault()
            self.assertEqual(vault.read(), (VaultStatus.UNAVAILABLE, None))
            self.assertFalse(vault.status().setup_available)
            self.assertIs(vault.write(self.key), VaultStatus.UNAVAILABLE)
            self.assertIs(vault.delete(), VaultStatus.UNAVAILABLE)

    def test_inputs_are_typed_bounded_and_errors_do_not_echo(self):
        for value in (None, "private", bytearray(b"private"), b"", b"private\n", b"\xff", b"x" * 2561):
            with self.assertRaisesRegex(ValueError, "^Expected a bounded, printable ASCII key.$"):
                SecretKey(value)
        self.assertEqual(len(SecretKey(b"x" * 2560).reveal()), 2560)
        self.assertIs(self.vault.write(self.key.reveal()), VaultStatus.INVALID)
        self.api.CredWriteW.assert_not_called()

    def test_malformed_records_are_freed_and_bounded_before_copy(self):
        blob = (ctypes.c_ubyte * 1)(10)
        for kind, name, size, data in ((2, "GuideMe/Gemini", 1, blob), (1, "other", 1, blob),
                                       (1, "GuideMe/Gemini", 0, blob), (1, "GuideMe/Gemini", 2561, blob),
                                       (1, "GuideMe/Gemini", 1, None)):
            self.return_record(credentials._Credential(Type=kind, TargetName=name,
                                                       CredentialBlobSize=size, CredentialBlob=data))
            with patch.object(ctypes, "string_at") as copy:
                self.assertEqual(self.vault.read(), (VaultStatus.INVALID, None))
                copy.assert_not_called()
        self.return_record(credentials._Credential(Type=1, TargetName="GuideMe/Gemini",
                                                   CredentialBlobSize=1, CredentialBlob=blob))
        self.assertFalse(self.vault.status().setup_available)
        self.assertEqual(self.api.CredFree.call_count, 6)
        self.api.CredReadW.side_effect = None
        self.api.CredReadW.return_value = True  # Success with a null out pointer.
        self.assertEqual(self.vault.read(), (VaultStatus.INVALID, None))
        self.assertEqual(self.api.CredFree.call_count, 6)

    def test_sensitive_backend_failures_and_serialization(self):
        marker = self.key.reveal().decode("ascii")
        for op in (self.api.CredReadW, self.api.CredWriteW, self.api.CredDeleteW):
            op.side_effect = OSError(marker)
        capture = StringIO()
        with self.assertNoLogs(level="DEBUG"), redirect_stderr(capture), redirect_stdout(capture):
            self.assertEqual(self.vault.read(), (VaultStatus.UNAVAILABLE, None))
            self.assertIs(self.vault.write(self.key), VaultStatus.UNAVAILABLE)
            self.assertIs(self.vault.delete(), VaultStatus.UNAVAILABLE)
        self.assertFalse(capture.getvalue())
        self.assertFalse(marker in repr((VaultStatus.OK, self.key)) or marker in str(self.key))
        for serialize in (json.dumps, pickle.dumps, vars):
            with self.assertRaises(TypeError) as raised:
                serialize(self.key)
            self.assertFalse(marker in str(raised.exception))


@contextmanager
def owned_vault():
    class IsolatedVault(GeminiVault):
        _target = "GuideMe.Tests/S013/" + uuid4().hex

    vault = IsolatedVault()
    if vault.status() is not VaultStatus.MISSING:
        raise AssertionError("Isolated slot must be absent and readable before the trial.")
    try:
        yield vault
    finally:
        deleted = vault.delete()
        remaining = vault.status()
        if deleted is not VaultStatus.OK or remaining is not VaultStatus.MISSING:
            raise AssertionError("Isolated slot cleanup could not be verified.")


@skipUnless(os.name == "nt" and os.environ.get("GUIDEME_VAULT_FIXTURE") == "1",
            "Requires opt-in to the isolated Windows vault trial")
class NativeVaultTests(TestCase):
    def test_owned_round_trip_replace_delete(self):
        with owned_vault() as vault:
            for _ in range(2):
                key = fixture_key()
                self.assertIs(vault.write(key), VaultStatus.OK)
                status, result = vault.read()
                self.assertIs(status, VaultStatus.OK)
                self.assertTrue(result.reveal() == key.reveal())
            self.assertIs(vault.delete(), VaultStatus.OK)
            self.assertIs(vault.status(), VaultStatus.MISSING)
            self.assertIs(vault.delete(), VaultStatus.OK)

    def test_owned_cleanup_after_failure(self):
        with self.assertRaisesRegex(RuntimeError, "^synthetic interruption$"):
            with owned_vault() as vault:
                self.assertIs(vault.write(fixture_key()), VaultStatus.OK)
                raise RuntimeError("synthetic interruption")
        self.assertIs(vault.status(), VaultStatus.MISSING)
