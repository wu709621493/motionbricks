# SPDX-License-Identifier: Apache-2.0
"""Verify the pinned Dim Sum samples offline using only the standard library."""
import argparse
import csv
import hashlib
import json
import wave
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def rows(path, delimiter=","):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream, delimiter=delimiter))


def check(condition, reason):
    if not condition:
        raise SystemExit(reason)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pairs", action="store_true", help="Write only ID-matched records as JSONL")
    args = parser.parse_args()
    checked = set()
    for line in (ROOT / "SHA256SUMS").read_text(encoding="utf-8").splitlines():
        digest, name = line.split("  ", 1)
        path = (ROOT / name).resolve()
        check(path.is_relative_to(ROOT) and path.is_file(), f"Missing or unsafe file: {name}")
        check(path not in checked, f"Duplicate checksum: {name}")
        with path.open("rb") as stream:
            check(hashlib.file_digest(stream, "sha256").hexdigest() == digest, f"Changed: {name}")
        checked.add(path)

    manifest = ROOT / "sources.json"
    catalog = ROOT / "catalog.tsv"
    meta = json.loads(manifest.read_text(encoding="utf-8"))
    text_dir, speech = (ROOT / source["directory"] for source in meta["samples"])
    files = {p for d in (text_dir, speech) for p in d.rglob("*") if p.is_file()}
    check(checked == files | {manifest, catalog}, "Snapshot and checksum file lists differ")
    index = rows(catalog, "\t")
    check(len(index) == len({r["slug"] for r in index}) == meta["platform"]["catalog_entries"],
          "Missing or duplicate catalogue entries")
    for row in index:
        check(row["url"] == meta["platform"]["catalog"] + "/datasets/" + row["slug"],
              f"Wrong catalogue URL for {row['slug']}")

    words = rows(text_dir / "hkcancor" / "exapmle.csv")
    clips = rows(speech / "examples.csv")
    scenarios = {r["场景"] for r in rows(speech / "scenarioes.csv")}
    rates = Counter()
    duration = 0.0
    records = {int(r["序号"]): r for r in clips}
    check(len(records) == len(clips), "Duplicate transcript ID")
    check(all(r["场景"] in scenarios for r in clips), "Invalid scenario")
    audio = {int(p.stem): p for p in (speech / "audio").glob("*.wav")}
    unmatched = {
        "transcript_ids": sorted(records.keys() - audio.keys()),
        "audio_ids": sorted(audio.keys() - records.keys()),
    }
    check(unmatched == meta["samples"][1]["unmatched"], f"Unexpected unmatched IDs: {unmatched}")
    pairs = []
    for number, path in sorted(audio.items()):
        with wave.open(str(path), "rb") as wav:
            n = wav.getnframes()
            rate = wav.getframerate()
            check((wav.getnchannels(), wav.getsampwidth()) == (1, 2), f"Unexpected PCM: {path}")
            check(n > 0 and len(wav.readframes(n)) == 2 * n, f"Invalid waveform: {path}")
            rates[rate] += 1
            duration += n / rate
        if number in records:
            pairs.append(dict(records[number], wav=path.relative_to(ROOT).as_posix(), sample_rate=rate))
    if args.pairs:
        for pair in pairs:
            print(json.dumps(pair, ensure_ascii=False))
        return
    print(f"{len(checked)} SHA-256 OK | {len(index)} catalogue titles | {len(words)} tokens")
    print(f"{len(audio)} WAVs | {duration:.2f} s | Hz: {dict(rates)}")
    print(f"{len(pairs)} ID matches | unmatched: {unmatched}")
    print(f"CRS-Bench: {meta['benchmark']['status']}")


if __name__ == "__main__":
    main()
