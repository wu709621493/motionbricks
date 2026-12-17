# SPDX-License-Identifier: Apache-2.0
"""PT-PYI-YUE-001. Use reproduce.py to verify data and load the native extension."""
import ast
import csv
import io
import itertools
import json
import math
import re
import wave
from collections import Counter, defaultdict
from fractions import Fraction as F
from pathlib import Path

import numpy as np
import pyignite

HERE = Path(__file__).resolve().parent


def check(condition, message):
    if not condition:
        raise ValueError(message)


def table(records):
    buffer = io.StringIO()
    writer = csv.DictWriter(buffer, fieldnames=list(records[0]), delimiter="\t", lineterminator="\n")
    writer.writeheader()
    writer.writerows(records)
    return buffer.getvalue().encode("utf-8")


def read(path, sep=","):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f, delimiter=sep))


def compute(x, hidden, output, bias):
    """Nonnegative hidden counts, then a signed projection. No fitted weights."""
    layers = [(np.asarray(hidden, np.float32), np.zeros(len(hidden), np.float32)),
              (np.asarray(output, np.float32), np.asarray(bias, np.float32))]
    x = np.asarray(x, np.float32)
    native = pyignite.FCBlock(layers, backend="fused")(x)
    for other in ("scalar", "numpy"):
        np.testing.assert_array_equal(native, pyignite.FCBlock(layers, backend=other)(x))
    hidden64 = x.astype(np.float64) @ layers[0][0].astype(np.float64).T
    check(hidden64.min() >= 0, "Hidden counts must be nonnegative")
    np.testing.assert_array_equal(native, hidden64 @ layers[1][0].astype(np.float64).T + bias)
    return native.astype(int)


def letters(text):
    return "".join(ch for ch in text if ch.isalpha())


def similarities(left, right):
    """Project presence vectors into all intersections and unions in one FCBlock."""
    vocab = sorted(set().union(*left, *right)) or [None]
    x = np.array([[item in a for item in vocab] for a in left], dtype=int)
    m = np.array([[item in b for item in vocab] for b in right], dtype=int)
    n = len(right)
    # Hidden = all intersection sizes, then |query|. Union = |query| - intersection + |candidate|.
    hidden = np.vstack([m, np.ones(len(vocab))])
    output = np.block([[np.eye(n), np.zeros((n, 1))], [-np.eye(n), np.ones((n, 1))]])
    counts = compute(x, hidden, output, np.r_[np.zeros(n), m.sum(axis=1)])
    scores = []
    for i, a in enumerate(left):
        row = []
        for j, b in enumerate(right):
            inter, union = counts[i, [j, j + n]]
            check((inter, union) == (len(a & b), len(a | b)), "Set check failed")
            row.append(F(int(inter), int(union) or 1))
        scores.append(row)
    return scores


def retrieval(rows, out):
    ids = list(rows)
    yue, cmn = ([letters(r[col]) for r in rows.values()] for col in ("粤语文本", "普通话文本"))
    freq = Counter(ch for s in cmn for ch in set(s))
    traces, stats = [], []
    for threshold in (0, 2, 3, len(ids) + 1):
        keep = {ch for ch in "".join(yue + cmn) if freq[ch] >= threshold}
        a, b = ([set(s) & keep for s in strings] for strings in (yue, cmn))
        scores = similarities(a, b)
        reverse = similarities([set(s[::-1]) & keep for s in yue], b)
        check(scores == reverse, "Character sets changed on reversal")
        wins = 0
        credit = F(0)
        for i, row in enumerate(scores):
            top = [ids[j] for j, score in enumerate(row) if score == max(row)]
            wins += int(top == [ids[i]])
            credit += F(int(ids[i] in top), len(top))
            traces.append(dict(min_df=threshold, id=ids[i], source_chars="".join(sorted(a[i])),
                               original=row[i], highest=max(row), top_ids=",".join(map(str, top))))
        stats.append(dict(min_df=threshold, symbols=len(keep), unique_correct=wins,
                          n=len(ids), tie_credit=str(credit), tie_rate=round(float(credit / len(ids)), 6)))
    out["retrieval.tsv"] = table(traces)
    return stats


def contrasts(rows, out):
    edits = read(HERE / "contrasts.tsv", "\t")
    check([int(e["id"]) for e in edits] == list(rows), "Contrast IDs differ")
    yue, original, edited = [], [], []
    for e in edits:
        r = rows[int(e["id"])]
        s = r["普通话文本"]
        check(s.count(e["before"]) == 1 and e["before"] != e["after"], "Ambiguous edit")
        yue.append(set(letters(r["粤语文本"])))
        original.append(set(letters(s)))
        edited.append(set(letters(s.replace(e["before"], e["after"]))))
    scores = similarities(yue, original + edited)
    comparisons = []
    pool_hits = 0
    for i, (rid, row) in enumerate(zip(rows, scores, strict=True)):
        a, b = row[i], row[i + len(rows)]
        strongest = max(row[:i] + row[i+1:len(rows)])
        pool = row[len(rows):]
        winners = [k for k, v in zip(rows, pool) if v == max(pool)]
        pool_hits += int(winners == [rid])
        result = "original" if a > b else "edit" if b > a else "tie"
        comparisons.append(dict(id=rid, original=a, best_unrelated=strongest, edit=b, higher=result,
                                edited_pool_top_ids=",".join(map(str, winners))))
    out["comparisons.tsv"] = table(comparisons)
    stats = {
        group: dict(Counter(c["higher"] for c in comparisons if c["id"] != skip))
        for group, skip in (("all", None), ("excluding_3459", 3459))
    }
    stats["row_hits_when_all_candidates_edited"] = pool_hits
    return stats


def time_pair(rows):
    """Constructed 2x2 test. Times are supplied by the dictionary, never inferred."""
    r = rows[3459]
    y = letters(r["粤语文本"])
    m = letters(r["普通话文本"])
    check("半个字" in y and "七分半钟" in m, "Check time case")
    variants = [y, y.replace("半个字", "个半字")]
    targets = [m.replace("七分半钟", "两分半钟"), m]
    scores = similarities(list(map(set, variants)), list(map(set, targets)))
    check(len(set(sum(scores, []))) == 1, "Unexpected discriminability")
    phrases = ["半个字", "个半字"]
    positions = [set(enumerate(s)) for s in phrases]
    order_score = similarities(positions, positions)[0][1]
    check(order_score < 1, "Position code collapsed")
    return dict(yue_order=phrases, cmn_order=["两分半钟", "七分半钟"],
                sentence_scores=[[str(s) for s in row] for row in scores],
                phrase_position_jaccard=str(order_score), supplied_seconds=[150, 450],
                gap_seconds=450-150, equal_prior_H_seconds_given_unordered_phrase_bits=1)


def tokens(rows):
    aligned = []
    for rid, r in rows.items():
        roman = re.findall(r"[a-z]+[1-6]?", r["拼音"])
        for ch, syll in zip(letters(r["粤语文本"]), roman, strict=True):
            aligned.append((rid, ch, syll))
    return aligned


def pronunciation(aligned, out):
    """Build key -> symbol contingency with token-index hidden units. Hold out entire rows."""
    ids, chars, spellings = zip(*aligned)
    alphabet = sorted(set(chars))
    by_char = np.array([[a == b for a in chars] for b in alphabet], dtype=int)
    conditions = {"as_written": spellings,
                  "strip_tone": [s.rstrip("123456") for s in spellings],
                  "tone_or_missing": [s[-1] if s[-1].isdigit() else "?" for s in spellings],
                  "none": ["*"] * len(chars)}
    stats, folds, ambiguities = [], [], []
    decisions = {}
    entropies = []
    for mode, keys in conditions.items():
        decisions[mode] = {}
        vocab = sorted(set(keys))
        # KxN incidence. Each symbol projection sums the matching token indicators.
        indicators = np.array([[a == b for a in vocab] for b in keys], dtype=int)
        counts = compute(np.eye(len(vocab)), indicators, by_char, np.zeros(len(alphabet)))
        independent = Counter(zip(keys, chars))
        np.testing.assert_array_equal(counts, [[independent[k, c] for c in alphabet] for k in vocab])
        conditional = 0.0
        for k, row in zip(vocab, counts, strict=True):
            n = int(row.sum())
            conditional += math.fsum(v * math.log2(n / v) for v in row if v)
            if np.count_nonzero(row) > 1 and mode in ("as_written", "strip_tone"):
                values = " ".join(f"{a}={v}" for a, v in zip(alphabet, row) if v)
                ambiguities.append(dict(condition=mode, spelling=k, count=n, characters=values))
        sole = supported = 0
        credit = F(0)
        for held in sorted(set(ids)):
            train = np.array([i != held for i in ids])
            references = defaultdict(Counter)
            for i, k, c in zip(ids, keys, chars, strict=True):
                if i != held:
                    references[k][c] += 1
            # Full indices only provide column labels. Remove held counts before scoring.
            held_indicators = indicators[~train]
            fold_counts = counts - held_indicators.T @ by_char[:, ~train].T
            scores = held_indicators @ fold_counts
            fold_credit, fold_support, fold_sole = F(0), 0, 0
            for pred, j in zip(scores, np.flatnonzero(~train), strict=True):
                ref = references[keys[j]]
                check(ref == Counter({a: int(v) for a, v in zip(alphabet, pred) if v}), "Fold leaked")
                if not ref:
                    continue
                fold_support += 1
                top = [a for a, v in zip(alphabet, pred) if v == pred.max()]
                decisions[mode][j] = int(top == [chars[j]])
                fold_sole += int(top == [chars[j]])
                fold_credit += F(int(chars[j] in top), len(top))
            supported += fold_support
            sole += fold_sole
            credit += fold_credit
            folds.append(dict(condition=mode, held_id=held, n=int((~train).sum()), covered=fold_support,
                              unique_correct=fold_sole, tie_credit=str(fold_credit)))
        entropies.append(conditional / len(chars))
        stats.append(dict(condition=mode, n=len(chars), keys=len(vocab),
                          H_char_given_key_bits=round(conditional / len(chars), 6),
                          covered=supported, unique_correct=sole, tie_credit=str(credit),
                          tie_rate_all=round(float(credit / len(chars)), 6)))
    out["pronunciation.tsv"] = table(stats)
    out["held_out.tsv"] = table(folds)
    out["ambiguous.tsv"] = table(ambiguities)
    full, plain = decisions["as_written"], decisions["strip_tone"]
    check(full.keys() <= plain.keys(), "Removing tones lost coverage")
    extra = plain.keys() - full.keys()
    return dict(characters=len(set(chars)), tokens=len(chars),
                common_coverage=len(full), plain_unique_on_common=sum(plain[j] for j in full),
                additional_coverage=len(extra), plain_unique_on_extra=sum(plain[j] for j in extra),
                missing_tone=[dict(id=i, char=c, spelling=s) for i, c, s in aligned if not s[-1].isdigit()],
                delta_H_bits=round(entropies[1] - entropies[0], 6),
                label_shuffle=tone_shuffle(aligned, entropies[1]-entropies[0], out))


def tone_shuffle(aligned, observed, out):
    """Exact conditional null, holding the tone histogram per base fixed.
    I(C;T|B) = H(T|B) - H(T|C,B). Here the observed latter term is zero.
    """
    def entropy_mass(seq):
        return math.fsum(n * math.log2(len(seq)/n) for n in Counter(seq).values())

    groups = defaultdict(list)
    for _, ch, key in aligned:
        base = key.rstrip("123456")
        groups[base].append((ch, key[len(base):] or "?"))
    total = at_max = 1
    limit = expected = 0.0
    audit = []
    for base, records in sorted(groups.items()):
        chars, tones = zip(*records)
        if len(set(tones)) == 1:
            continue
        check(len(records) <= 6, "Exact permutation sized for the locked corpus")

        def residual(labels):
            by_ch = defaultdict(list)
            for ch, tone in zip(chars, labels, strict=True):
                by_ch[ch].append(tone)
            return math.fsum(entropy_mass(group) for group in by_ch.values())

        check(residual(tones) == 0, "Observed split no longer achieves entropy bound")
        losses = [residual(t) for t in sorted(set(itertools.permutations(tones)))]
        bound = entropy_mass(tones)
        mean = bound - math.fsum(losses) / len(losses)
        limit += bound
        expected += mean
        total *= len(losses)
        at_max *= losses.count(0)
        audit.append(dict(base=base, n=len(tones), assignments=len(losses), maxima=losses.count(0),
                          observed_bits_per_corpus_token=round(bound/len(aligned), 8),
                          mean_null_bits_per_corpus_token=round(mean/len(aligned), 8)))
    check(abs(limit/len(aligned) - observed) < 1e-12, "Entropy identity failed")
    out["tone_shuffle.tsv"] = table(audit)
    return dict(assignments=total, at_max=at_max, upper_tail=round(at_max/total, 8),
                mean_null_delta_bits=round(expected/len(aligned), 6),
                excess_over_null_bits=round(observed - expected/len(aligned), 6))


def crosswalk(data, aligned, out):
    # Literal and four explicitly scoped orthographic correspondences, never applied in primary scoring.
    examples = read(data / "dim-sum-cantonese-corpus/hkcancor/exapmle.csv")
    mapping = {"係": "系", "帶": "带", "幾": "几", "個": "个"}
    result = []
    for token in examples:
        ch = token["corpus"]
        form = mapping.get(ch, ch)
        label = ast.literal_eval(token["note"])["pronunciation"]
        hits = [(i, s) for i, c, s in aligned if c == form]
        result.append(dict(HKCanCor=ch, literal=sum(c == ch for i, c, s in aligned),
                           compared_as=form, count=len(hits), HKCanCor_reading=label,
                           sample=" ".join(f"{i}:{s}" for i, s in hits), matching=sum(s == label for i, s in hits)))
    out["crosswalk.tsv"] = table(result)


def ranks(values):
    """Twice the midrank, centered, avoiding fractional ties."""
    return [sum((x > v) - (x < v) for v in values) for x in values]


def dot(x, y):
    return sum(a * b for a, b in zip(x, y, strict=True))


def rho(x, y):
    rx, ry = ranks(x), ranks(y)
    return round(dot(rx, ry) / math.sqrt(dot(rx, rx) * dot(ry, ry)), 6)


def permutations(x, y):
    # State = (used column subset, partial dot product). Keep tied records distinct.
    layer = {0: Counter({0: 1})}
    for a in x:
        nxt = defaultdict(Counter)
        for mask, hist in layer.items():
            for j, b in enumerate(y):
                if mask & (1 << j):
                    continue
                extend = nxt[mask | (1 << j)]
                for score, count in hist.items():
                    extend[score + a * b] += count
        layer = nxt
    return layer[(1 << len(x)) - 1]


def exact_test(seconds, lengths, rates):
    x, y = ranks(seconds), ranks(lengths)
    observed = dot(x, y)
    dist = Counter({0: 1})
    for rate in sorted(set(rates)):
        group = [i for i, r in enumerate(rates) if r == rate]
        sub = permutations([x[i] for i in group], [y[i] for i in group])
        joint = Counter()
        for a, n in dist.items():
            for b, m in sub.items():
                joint[a+b] += n*m
        dist = joint
    total = sum(dist.values())
    check(total == math.prod(math.factorial(n) for n in Counter(rates).values()), "Permutation count")
    tail = sum(n for value, n in dist.items() if value >= observed)
    return dict(at_least_observed=tail, total=total, upper_tail=round(tail / total, 8))


def wave_metrics(path, rate):
    with wave.open(str(path), "rb") as wav:
        n = wav.getnframes()
        samples = np.frombuffer(wav.readframes(n), "<i2").astype(np.int64)
    width = rate // 50
    check(width * 50 == rate and len(samples) == n, "Unexpected audio format")
    windows = np.pad(samples, (0, -n % width)).reshape(-1, width)
    energy = (windows ** 2).sum(axis=1)
    check(energy.max() > 0, "Empty audio")
    spans = {}
    for db in (25, 35, 45):
        active = np.flatnonzero(energy >= float(energy.max()) * 10 ** (-db / 10))
        span = min(n, (int(active[-1]) + 1)*width) - int(active[0])*width
        spans[f"span_m{db}_frames"] = span
    return dict(frames=n, seconds=round(n / rate, 6), **spans)


def audio(data, rows, out):
    metrics = [dict(id=i, hz=r["sample_rate"], chars=len(letters(r["粤语文本"])),
                    **wave_metrics(data / r["wav"], r["sample_rate"])) for i, r in rows.items()]
    out["audio.tsv"] = table(metrics)
    lengths, rates, frames = ([m[k] for m in metrics] for k in ("chars", "hz", "frames"))
    times = [F(n, r) for n, r in zip(frames, rates, strict=True)]
    by_rate = {}
    for rate in sorted(set(rates)):
        group = [i for i, r in enumerate(rates) if r == rate]
        by_rate[rate] = dict(n=len(group), rho=rho([times[i] for i in group], [lengths[i] for i in group]))
    spans = {db: rho([F(m[f"span_m{db}_frames"], m["hz"]) for m in metrics], lengths)
             for db in (25, 35, 45)}
    leave = [rho(times[:i]+times[i+1:], lengths[:i]+lengths[i+1:]) for i in range(len(rows))]
    return dict(total_seconds=round(float(sum(times)), 6), raw_frames_rho=rho(frames, lengths),
                seconds_rho=rho(times, lengths), by_rate=by_rate, trim_rho_by_dB_below_peak=spans,
                drop_one_range=[min(leave), max(leave)], stratified_permutation=exact_test(times, lengths, rates))


def sensitivity(data, rows, out):
    """Post-hoc sensitivity to four provisional AI flags. No substitution of transcripts."""
    review = read(HERE / "listening.tsv", "\t")
    check([int(r["id"]) for r in review] == list(rows), "Listening notes differ")
    check(all(e["flag"] in ("review", "unflagged") for e in review), "Unknown flag")
    keep = {int(e["id"]) for e in review if e["flag"] == "unflagged"}
    subset = {i: r for i, r in rows.items() if i in keep}
    retained = tokens(subset)
    all_toned = [t for t in tokens(rows) if t[2][-1].isdigit()]
    cases = []
    for tag, t in [("exclude_flagged", retained), ("numbered_only", all_toned)]:
        scratch = {}
        info = pronunciation(t, scratch)
        stats = list(csv.DictReader(io.StringIO(scratch["pronunciation.tsv"].decode()), delimiter="\t"))
        for rec in stats[:2]:
            cases.append(dict(subset=tag, delta_H_bits=info["delta_H_bits"], **rec))
    out["sensitivity.tsv"] = table(cases)
    return dict(excluded_ids=sorted(set(rows)-keep), retained_ids=len(keep),
                seconds_rho=audio(data, subset, {})["seconds_rho"],
                row_hits=retrieval(subset, {})[0]["unique_correct"])


def analyse(data, rows):
    out = {}
    aligned = tokens(rows)
    result = dict(retrieval=retrieval(rows, out), comparisons=contrasts(rows, out),
                  case_3459=time_pair(rows), romanization=pronunciation(aligned, out),
                  audio=audio(data, rows, out), sensitivity=sensitivity(data, rows, out))
    crosswalk(data, aligned, out)
    out["summary.json"] = (json.dumps(result, indent=2, ensure_ascii=False) + "\n").encode()
    return out
