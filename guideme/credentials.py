"""GuideMe's single, current-user Windows Credential Manager entry."""

import ctypes
import sys
from ctypes import wintypes
from enum import Enum, auto


_GENERIC = 1
_LOCAL_MACHINE = 2  # Same user on this machine, across logon sessions.
_NOT_FOUND = 1168
_MAX_KEY_BYTES = 2560  # CRED_MAX_CREDENTIAL_BLOB_SIZE on supported Windows.


class SecretKey:
    """Opaque to display and serialization. Retrieve bytes only at the point of use."""

    __slots__ = ("__value",)

    def __init__(self, value: bytes) -> None:
        if (type(value) is not bytes or not 1 <= len(value) <= _MAX_KEY_BYTES
                or not all(33 <= char <= 126 for char in value)):
            raise ValueError("Expected a bounded, printable ASCII key.")
        self.__value = value

    def reveal(self) -> bytes:
        return self.__value

    def __getstate__(self):
        raise TypeError("Credential serialization is disabled.")


class VaultStatus(Enum):
    OK = auto()
    MISSING = auto()
    INVALID = auto()
    UNAVAILABLE = auto()

    @property
    def setup_available(self) -> bool:
        return self in (VaultStatus.OK, VaultStatus.MISSING)


class _Credential(ctypes.Structure):
    _fields_ = [
        ("Flags", wintypes.DWORD),
        ("Type", wintypes.DWORD),
        ("TargetName", wintypes.LPWSTR),
        ("Comment", wintypes.LPWSTR),
        ("LastWritten", wintypes.FILETIME),
        ("CredentialBlobSize", wintypes.DWORD),
        ("CredentialBlob", ctypes.POINTER(ctypes.c_ubyte)),
        ("Persist", wintypes.DWORD),
        ("AttributeCount", wintypes.DWORD),
        ("Attributes", ctypes.c_void_p),
        ("TargetAlias", wintypes.LPWSTR),
        ("UserName", wintypes.LPWSTR),
    ]


_CredentialPtr = ctypes.POINTER(_Credential)


def _load_api():
    if sys.platform != "win32":
        return None
    api = ctypes.WinDLL("Advapi32.dll", use_last_error=True, winmode=0x800)  # System32
    api.CredWriteW.argtypes = [_CredentialPtr, wintypes.DWORD]
    api.CredWriteW.restype = wintypes.BOOL
    api.CredReadW.argtypes = [
        wintypes.LPCWSTR, wintypes.DWORD, wintypes.DWORD, ctypes.POINTER(_CredentialPtr),
    ]
    api.CredReadW.restype = wintypes.BOOL
    api.CredDeleteW.argtypes = [wintypes.LPCWSTR, wintypes.DWORD, wintypes.DWORD]
    api.CredDeleteW.restype = wintypes.BOOL
    api.CredFree.argtypes = [ctypes.c_void_p]
    api.CredFree.restype = None
    return api


class GeminiVault:
    _target = "GuideMe/Gemini"

    def __init__(self) -> None:
        try:
            self._api = _load_api()
        except Exception:
            self._api = None

    def write(self, key: SecretKey) -> VaultStatus:
        if type(key) is not SecretKey:
            return VaultStatus.INVALID
        if self._api is None:
            return VaultStatus.UNAVAILABLE
        try:
            value = key.reveal()
            blob = (ctypes.c_ubyte * len(value)).from_buffer_copy(value)
            try:
                record = _Credential(Type=_GENERIC, TargetName=self._target, Persist=_LOCAL_MACHINE,
                                     CredentialBlob=blob, CredentialBlobSize=len(blob))
                if self._api.CredWriteW(ctypes.byref(record), 0):
                    return VaultStatus.OK
            finally:
                ctypes.memset(blob, 0, ctypes.sizeof(blob))
        except Exception:
            pass  # Native exceptions may contain private data.
        return VaultStatus.UNAVAILABLE

    def read(self) -> tuple[VaultStatus, SecretKey | None]:
        if self._api is None:
            return VaultStatus.UNAVAILABLE, None
        record = _CredentialPtr()
        try:
            if not self._api.CredReadW(self._target, _GENERIC, 0, ctypes.byref(record)):
                if ctypes.get_last_error() == _NOT_FOUND:
                    return VaultStatus.MISSING, None
                return VaultStatus.UNAVAILABLE, None
            if not record:
                return VaultStatus.INVALID, None
            try:
                item = record.contents
                size = item.CredentialBlobSize
                if (item.Type != _GENERIC or item.TargetName != self._target
                        or not 1 <= size <= _MAX_KEY_BYTES or not item.CredentialBlob):
                    return VaultStatus.INVALID, None
                try:
                    key = SecretKey(ctypes.string_at(item.CredentialBlob, size))
                except ValueError:
                    return VaultStatus.INVALID, None
                return VaultStatus.OK, key
            finally:
                self._api.CredFree(record)
        except Exception:
            return VaultStatus.UNAVAILABLE, None

    def status(self) -> VaultStatus:
        """Opening optional setup may check the slot without exposing its contents."""
        status, _ = self.read()
        return status

    def delete(self) -> VaultStatus:
        if self._api is not None:
            try:
                if (self._api.CredDeleteW(self._target, _GENERIC, 0)
                        or ctypes.get_last_error() == _NOT_FOUND):
                    return VaultStatus.OK
            except Exception:
                pass
        return VaultStatus.UNAVAILABLE
