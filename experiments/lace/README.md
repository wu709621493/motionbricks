# LACE v0.2.0 — Language-Adaptive Character Environment

## Research question

Can a reversible, language-specific internal character encoding reduce the storage and computational costs of text without changing Unicode scalar identity? This study concerns representation rather than replacing Unicode, changing locale, or claiming that all non-English text is inherently slower. UTF-8 retains one-byte ASCII; many other scalars require two to four bytes. Bytes per scalar are not equivalent to decoding latency, user-perceived characters, or semantic efficiency.

The experimental environment has a shared Python codec and four language packages: Chinese (zh), French (fr), Russian (ru), and a shared phonetic package with Bopomofo (bpmf) and Korean (ko) modes. This is a candidate extension of Recursive Linguistic Bias research, not a new standard or a demonstrated fairness improvement.

## Format and packages

| Package | Profile ID | Direct entries | Extended entries |
|---|---:|---:|---:|
| lace_zh | 1 | 128 | 16384 |
| lace_fr | 2 | 128 | 2922 |
| lace_ru | 3 | 128 | 2922 |
| lace_phonetic.bpmf | 4 | 128 | 16384 |
| lace_phonetic.ko | 5 | 128 | 16384 |

Wire version 1: six-byte header ASCII LACE + 01 + profile ID. Bytes 00–7F index the direct table; 80–BF followed by one byte index the extended table; C0 followed by three big-endian bytes encodes a scalar absent from both tables. C1–FF are reserved. Strict decoding rejects malformed/truncated data, unknown profiles/versions, invalid scalars, unassigned short codes and noncanonical escapes. The format has no checksum or authentication. Surrogates are excluded; unassigned scalar values and noncharacters are preserved. No automatic normalization or transliteration.

Chinese tables use illustrative character seeds plus GB2312 and Big5 repertoires; French and Russian prioritize local letters, digits, accents and punctuation. The shared phonetic package reflects a structural analogy, not equivalence of the languages. Bopomofo and Hangul both use phonetic components, but Bopomofo is a notation with tone marks and Hangul is a writing system whose modern syllables combine leading, medial and optional trailing Jamo.

Both phonetic profiles share the first 113 direct slots: five controls/space, 37 Mandarin Bopomofo symbols, four tone marks and 67 modern conjoining Jamo (19 leading, 21 medial, 27 trailing). The other 15 slots are profile-specific. All 11,172 modern precomposed Hangul syllables have a one- or two-byte representation in ko. Optional Hangul composition helpers are separate from the codec: precomposed and decomposed sequences round-trip exactly.

## Reproduction

Python 3.10+; no third-party runtime dependencies. This public source layout stores design-time generators rather than committing the large literal lookup files. Generate and verify the tables before use; the SHA-256 of each concatenated direct/extended UTF-8 table is pinned in tests. Do not silently change the version-1 mapping. The generators in the local original archive were rerun under Python 3.13.5, reproduced all four generated files byte-for-byte, and the original eight tests passed. The public transcription has not yet been independently executed in CI.

```sh
cd experiments/lace
python examples/generate_tables.py
PYTHONPATH=src python examples/generate_phonetic_tables.py
PYTHONPATH=src python -m unittest discover -s tests -v
PYTHONPATH=src python examples/benchmark.py
```

```python
from lace_core import encode, decode
from lace_phonetic import bpmf, ko
assert decode(encode('科學研究，中文與简体中文', 'zh')) == '科學研究，中文與简体中文'
assert bpmf.decode(bpmf.encode('ㄋㄧˇ ㄏㄠˇ')) == 'ㄋㄧˇ ㄏㄠˇ'
assert ko.decode(ko.encode('한글과 한글')) == '한글과 한글'
```

## Local prototype observations

Six self-written illustrative text seeds (five local languages and one mixed-language sample), each repeated 300 times. Five timed calls after warmup; median throughput in millions of code points per second. UTF-16/32 little-endian without BOM. LACE includes one six-byte header. The verified historical headline data is in examples/benchmark_summary.csv; rerunning the script generates the 48-row benchmark_results.csv. No disk I/O, table memory, indexing, general compression or rendering included.

| Sample | UTF-8 bytes | LACE bytes | Saving | UTF-8 decode Mcp/s | LACE decode Mcp/s |
|---|---:|---:|---:|---:|---:|
| zh | 152700 | 76206 | 50.09% | 502.867 | 4.885 |
| fr | 121200 | 113406 | 6.43% | 1540.363 | 8.880 |
| ru | 188400 | 102606 | 45.54% | 351.843 | 6.844 |
| bpmf | 113700 | 47706 | 58.04% | 530.230 | 7.284 |
| ko | 130200 | 81006 | 37.78% | 633.933 | 4.941 |

The original Python 3.13.5 prototype passed all eight test methods twice in the present publication turn (including regeneration): five profiles each round-tripped all 1,112,064 Unicode scalars, all 11,172 modern Hangul syllables were verified, and invalid payloads, exact normalization and shared slots were tested. These are local observations, not GitHub CI results. The original source ZIP SHA-256 is c2984e5879c3bb28ac0f6f3bfc5c91aa1e7371346b575555196ecca2ea676133. The ZIP and wheel themselves are not committed here.

The pure Python implementation is substantially slower than native CPython UTF-8. The mixed sample expands by 1.17–23.27% depending on profile. Small documents may lose savings to framing. Seeds are illustrative and tables are hand-ordered; results are not representative language estimates. Smaller storage is not proof of faster processing or fairness.

## Next research steps

Compare held-out representative corpora, mixed-language blocks, SCSU, BOCU-1, GB18030, UTF encodings and ordinary compression. Implement native Rust/C codecs with comparable safety checks. Measure random access, search, throughput, memory, energy, interoperability and matched semantic tasks. Preserve canonical Unicode interchange, exact scalar sequences, and versioned mappings. No production readiness, independent security audit or multi-platform validation is claimed. PyIgnite here refers to the research/verification workflow, not an independently executed external service.

## References

- Unicode: https://www.unicode.org/versions/Unicode17.0.0/core-spec/chapter-18/
- Unicode Korean FAQ: https://www.unicode.org/faq/korean.html
- SCSU: https://www.unicode.org/reports/tr6/
- BOCU-1: https://www.unicode.org/notes/tn6/
- Python flexible string representation: https://peps.python.org/pep-0393/
