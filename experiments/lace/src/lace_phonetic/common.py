"""Shared phonetic primitives and exact Hangul composition helpers.

These helpers are optional linguistic operations, never automatic normalization.
All v1 wire tables are frozen in tables.py.
"""

def span(lo: int, hi: int) -> str:
    return ''.join(map(chr, range(lo, hi+1)))

BOPOMOFO = span(0x3105, 0x3129)
TONES = '\u02ca\u02c7\u02cb\u02d9'  # 2nd, 3rd, 4th, light tone; first usually unmarked
L = span(0x1100, 0x1112)
V = span(0x1161, 0x1175)
T = span(0x11a8, 0x11c2)
JAMO = L + V + T
SHARED_DIRECT = '\x00\t\n\r ' + BOPOMOFO + TONES + JAMO


def decompose_syllable(s: str) -> str:
    """Return 2 or 3 modern conjoining Jamo for one precomposed Hangul syllable."""
    if len(s) != 1 or not 0xac00 <= ord(s) <= 0xd7a3:
        raise ValueError('expected one modern precomposed Hangul syllable')
    li, remainder = divmod(ord(s) - 0xac00, 21*28)
    vi, ti = divmod(remainder, 28)
    return L[li] + V[vi] + (T[ti-1] if ti else '')


def compose_syllable(jamo: str) -> str:
    """Compose exactly one modern L+V(+T) sequence; no compatibility folding."""
    if len(jamo) not in (2,3) or jamo[0] not in L or jamo[1] not in V or (len(jamo)==3 and jamo[2] not in T):
        raise ValueError('expected modern conjoining L+V or L+V+T')
    return chr(0xac00 + (L.index(jamo[0])*21 + V.index(jamo[1]))*28 + (T.index(jamo[2])+1 if len(jamo)==3 else 0))
