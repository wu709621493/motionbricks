import hashlib
import unittest
import lace_zh, lace_fr, lace_ru
from lace_core import decode, encode, get_profile
from lace_phonetic import bpmf, ko, BOPOMOFO, TONES, JAMO, SHARED_DIRECT, compose_syllable, decompose_syllable
import unicodedata

PROFILES = (lace_zh.PROFILE, lace_fr.PROFILE, lace_ru.PROFILE, bpmf.PROFILE, ko.PROFILE)
FINGERPRINTS = {
    'bpmf': '734d8e5ad8ee5d3492cfbe483f57d19fdc0c120df562bd30465379bb1d9e5c52',
    'ko': '3355a7b748868cf2b9faada7b93f1813d79565d0dafa0ffb91c947e11deb009d',
    'zh': 'bf9d4f96035d369cb9e12b4d1d08d4067e3630bac4a961783b2e38e1cb7b2130',
    'fr': 'c1d3007d339ae5d426183cbcc7c05b7e54bbb9b6a6b005c4ec5d6cbed6177e9d',
    'ru': 'c40f208068a9ef4a6a8aa1e3991465a57eca3bb450c1bd0a409bf82d79460800',
}


class LaceTests(unittest.TestCase):
    def test_frozen_tables(self):
        for p in PROFILES:
            with self.subTest(p=p.language):
                self.assertEqual(hashlib.sha256((p.direct+p.extended).encode()).hexdigest(), FINGERPRINTS[p.language])
                self.assertEqual(len(p.direct), 128)

    def test_local_priority(self):
        for p, text in zip(PROFILES, ('中國人', 'français, ÉTÉ, cœur', 'Русский язык, ёж', 'ㄋㄧˇ ㄏㄠˇ', '이 가는 한지')):
            with self.subTest(p=p.language):
                self.assertEqual(len(p.encode(text, framed=False)), len(text))

    def test_shared_phonetic_codes(self):
        self.assertEqual(len(SHARED_DIRECT), 113)
        self.assertEqual(len(BOPOMOFO), 37)
        self.assertEqual(len(TONES), 4)
        self.assertEqual(len(JAMO), 67)
        self.assertEqual(bpmf.PROFILE.direct[:113], SHARED_DIRECT)
        self.assertEqual(ko.PROFILE.direct[:113], SHARED_DIRECT)
        self.assertEqual(bpmf.encode(SHARED_DIRECT, framed=False), bytes(range(113)))
        self.assertEqual(ko.encode(SHARED_DIRECT, framed=False), bytes(range(113)))
        text = 'ㄋㄧˇ ㄏㄠˇ 한 한 ㄱ ㆠ 你好'
        for p in (bpmf.PROFILE, ko.PROFILE):
            self.assertEqual(p.decode(p.encode(text)), text)

    def test_hangul_all_syllables(self):
        for cp in range(0xac00, 0xd7a4):
            s = chr(cp)
            j = decompose_syllable(s)
            self.assertEqual(j, unicodedata.normalize('NFD', s))
            self.assertEqual(compose_syllable(j), s)
            self.assertLessEqual(len(ko.encode(s, framed=False)), 2)
            self.assertEqual(ko.decode(ko.encode(j)), j)
            self.assertNotEqual(ko.encode(s), ko.encode(j))
        for s in ('', 'ㄱ', '한글', 'ㄋ'):
            with self.assertRaises(ValueError):
                decompose_syllable(s)
        for s in ('', 'ㄱㅏ', 'ᅡᄀ', '가ᄀ'):
            with self.assertRaises(ValueError):
                compose_syllable(s)

    def test_mixed_and_exact_normalization(self):
        text = '中文/简体/繁體 Français e\u0301 ≠ é Русский\nالعربية ไทย 日本語 한글 🧬 𠮷\x00\r\n'
        for p in PROFILES:
            with self.subTest(p=p.language):
                self.assertEqual(decode(p.encode(text)), text)
                self.assertEqual(p.decode(p.encode(text, framed=False), framed=False), text)
                self.assertEqual(encode(text,p.language), p.encode(text))
                self.assertEqual(decode(p.encode('')), '')

    def test_all_unicode_scalars(self):
        text = ''.join(chr(i) for i in range(0x110000) if not 0xD800 <= i <= 0xDFFF)
        for p in PROFILES:
            with self.subTest(p=p.language):
                self.assertEqual(p.decode(p.encode(text)), text)

    def test_wrong_profile_and_header(self):
        for p in PROFILES:
            for q in PROFILES:
                if p != q:
                    with self.assertRaises(UnicodeDecodeError):
                        p.decode(q.encode('x'))
        for b in [b'', b'LACE', b'LACE\x02\x01', b'LACE\x01\x99', b'bad!\x01\x01']:
            with self.assertRaises(UnicodeDecodeError):
                decode(b)
        with self.assertRaises(ValueError):
            get_profile('en')

    def test_invalid_payload(self):
        for p in PROFILES:
            cases = [b'\x80', b'\xc0', b'\xc0\x00\x01', b'\xc0\x11\x00\x00', b'\xc0\x00\xd8\x00', b'\xff', b'\xc0'+ord(p.direct[0]).to_bytes(3,'big')]
            if len(p.extended) < 16384:
                cases.append(b'\xbf\xff')
            for b in cases:
                with self.subTest(p=p.language, b=b):
                    with self.assertRaises(UnicodeDecodeError):
                        p.decode(b, framed=False)
            with self.assertRaises(UnicodeEncodeError):
                p.encode('\ud800')


if __name__ == '__main__':
    unittest.main()
