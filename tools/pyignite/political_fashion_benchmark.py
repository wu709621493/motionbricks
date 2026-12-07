"""PT-PYI-PF-001: synthetic scoring-pipeline check, not participant data."""
import json
import numpy as np


def paired_delta(masked, framed, k=4):
    """Matched synthetic blocks; each count is correct answers out of k.

    Real study: different respondents within randomized blocks; never expose
    the same historical item twice before locking the primary response.
    """
    a, b = np.asarray(masked), np.asarray(framed)
    if (not isinstance(k, int) or k <= 0 or a.ndim != 1 or b.ndim != 1
            or a.shape != b.shape or a.size == 0):
        raise ValueError("invalid or incomplete matched blocks")
    if (a.dtype.kind not in "iu" or b.dtype.kind not in "iu"
            or np.any(a < 0) or np.any(b < 0) or np.any(a > k) or np.any(b > k)):
        raise ValueError("counts must be integers in [0,k]; no missing values")
    d = (b.astype(float) - a.astype(float)) / k
    return {"blocks": int(a.size), "masked_accuracy": float(a.mean() / k),
            "framed_accuracy": float(b.mean() / k),
            "framed_minus_masked": float(d.mean())}


def self_test():
    a = [2, 3, 1, 2, 4, 0, 3, 1]
    b = [3, 4, 2, 3, 4, 1, 3, 2]
    null = paired_delta(a, a)
    injected = paired_delta(a, b)
    checks = {
        "null": null["framed_minus_masked"] == 0,
        "injected_delta": injected["framed_minus_masked"] == 0.1875,
        "swap_sign": paired_delta(b, a)["framed_minus_masked"] == -0.1875,
        "block_order": paired_delta(a[::-1], b[::-1]) == injected,
        "all_correct": paired_delta([4], [4])["framed_accuracy"] == 1,
    }
    for name, x, y in [("reject_missing", [2, 3], [2]),
                       ("reject_invalid_count", [5], [2]),
                       ("reject_noninteger", [2.5], [2]),
                       ("reject_empty", [], []),
                       ("reject_nan", [float("nan")], [2])]:
        try:
            paired_delta(x, y)
        except ValueError:
            checks[name] = True
        else:
            checks[name] = False
    if not all(checks.values()):
        raise AssertionError(checks)
    return {"study_id": "PT-PYI-PF-001", "data_type": "synthetic_fixture_only",
            "questions_per_block": 4, "null": null, "injected": injected,
            "checks": checks, "passed": sum(checks.values()), "total": len(checks)}


if __name__ == "__main__":
    print(json.dumps(self_test(), sort_keys=True, indent=2, allow_nan=False))
