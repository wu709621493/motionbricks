"""LACE v1: experimental, reversible, language-specific Unicode scalar encoding."""
from dataclasses import dataclass, field
from importlib import import_module
from types import MappingProxyType
from typing import Mapping

MAGIC = b'LACE'
VERSION = 1
HEADER_SIZE = 6
LANGUAGES = MappingProxyType({1: 'zh', 2: 'fr', 3: 'ru', 4: 'bpmf', 5: 'ko'})


@dataclass(frozen=True)
class Profile:
    """Immutable v1 profile: one-byte table and two-byte table."""
    language: str
    identifier: int
    direct: str
    extended: str
    _codes: Mapping[str, bytes] = field(init=False, repr=False, compare=False)

    def __post_init__(self):
        if LANGUAGES.get(self.identifier) != self.language:
            raise ValueError('unknown profile identity')
        chars = self.direct + self.extended
        if len(self.direct) != 128 or len(self.extended) > 16384:
            raise ValueError('invalid table dimensions')
        if len(set(chars)) != len(chars) or any(0xD800 <= ord(c) <= 0xDFFF for c in chars):
            raise ValueError('duplicate or non-scalar table character')
        codes = {c: bytes([i]) for i, c in enumerate(self.direct)}
        codes.update({c: bytes([0x80 + (i >> 8), i & 255]) for i, c in enumerate(self.extended)})
        object.__setattr__(self, '_codes', MappingProxyType(codes))

    @property
    def header(self) -> bytes:
        return MAGIC + bytes([VERSION, self.identifier])

    def encode(self, text: str, *, framed: bool = True) -> bytes:
        """Encode Unicode scalars, optionally without the version/profile header."""
        if not isinstance(text, str):
            raise TypeError('text must be str')
        out = bytearray(self.header if framed else b'')
        codes = self._codes
        for i, char in enumerate(text):
            code = codes.get(char)
            if code is not None:
                out.extend(code)
            else:
                cp = ord(char)
                if 0xD800 <= cp <= 0xDFFF:
                    raise UnicodeEncodeError('lace', text, i, i + 1, 'surrogate is not a Unicode scalar')
                out.append(0xC0)
                out.extend(cp.to_bytes(3, 'big'))
        return bytes(out)

    def decode(self, data: bytes, *, framed: bool = True) -> str:
        """Decode strictly; reject wrong profile, malformed and noncanonical input."""
        if not isinstance(data, (bytes, bytearray, memoryview)):
            raise TypeError('data must be bytes-like')
        data = bytes(data)
        if framed and data[:HEADER_SIZE] != self.header:
            raise UnicodeDecodeError('lace', data, 0, min(len(data), HEADER_SIZE), 'invalid header or wrong profile/version')
        i = HEADER_SIZE if framed else 0
        out = []
        direct, extended, codes = self.direct, self.extended, self._codes
        n = len(data)
        while i < n:
            lead = data[i]
            if lead < 0x80:
                out.append(direct[lead]); i += 1
            elif lead < 0xC0:
                if i + 2 > n:
                    raise UnicodeDecodeError('lace', data, i, n, 'truncated two-byte code')
                idx = ((lead - 0x80) << 8) | data[i + 1]
                if idx >= len(extended):
                    raise UnicodeDecodeError('lace', data, i, i + 2, 'unassigned two-byte code')
                out.append(extended[idx]); i += 2
            elif lead == 0xC0:
                if i + 4 > n:
                    raise UnicodeDecodeError('lace', data, i, n, 'truncated scalar escape')
                cp = int.from_bytes(data[i + 1:i + 4], 'big')
                if cp > 0x10FFFF or 0xD800 <= cp <= 0xDFFF:
                    raise UnicodeDecodeError('lace', data, i, i + 4, 'invalid Unicode scalar')
                char = chr(cp)
                if char in codes:
                    raise UnicodeDecodeError('lace', data, i, i + 4, 'noncanonical scalar escape')
                out.append(char); i += 4
            else:
                raise UnicodeDecodeError('lace', data, i, i + 1, 'reserved lead byte')
        return ''.join(out)


def get_profile(language: str) -> Profile:
    """Get the named, fixed v1 language profile."""
    if language not in LANGUAGES.values():
        raise ValueError(f'unsupported language: {language!r}')
    if language in ('bpmf', 'ko'):
        return import_module('lace_phonetic.' + language).PROFILE
    return import_module('lace_' + language).PROFILE


def decode(data: bytes) -> str:
    """Automatically select a profile from the framed data header."""
    if not isinstance(data, (bytes, bytearray, memoryview)):
        raise TypeError('data must be bytes-like')
    data = bytes(data)
    if len(data) < HEADER_SIZE or data[:4] != MAGIC or data[4] != VERSION or data[5] not in LANGUAGES:
        raise UnicodeDecodeError('lace', data, 0, min(len(data), HEADER_SIZE), 'invalid LACE header')
    return get_profile(LANGUAGES[data[5]]).decode(data)


def encode(text: str, language: str) -> bytes:
    return get_profile(language).encode(text)
