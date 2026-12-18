"""Check published tables by default. Run with --write to regenerate."""

import argparse, csv, io, itertools, sys
from pathlib import Path
import numpy as np

base = Path(__file__).resolve().parent
sys.path.insert(0, str(base.parents[3] / "tools" / "pyignite"))
import pyignite


def write(name, header, rows):
    f = io.StringIO()
    w = csv.writer(f, lineterminator="\n")
    w.writerow(header.split())
    w.writerows(rows)
    path = base / name
    data = f.getvalue().encode()
    if args.write:
        path.write_bytes(data)
    elif path.read_bytes() != data:
        raise ValueError(f"Result differs: {name}")


def tropic():
    # BoG Annual Statistical Bulletin 2024 Table 24. Cocoa beans only.
    q = np.array(
        [
            653846,
            621500,
            699864,
            648227.79,
            613183.89,
            585679.10,
            704177.53,
            537849.16,
            538906.34,
            258472.83,
        ]
    )
    p = np.array(
        [
            3014.37,
            3094.61,
            2719.80,
            2169.70,
            2366.94,
            2527.33,
            2528.39,
            2471.21,
            2465.43,
            2901.87,
        ]
    )
    v = np.array(
        [
            1970.93,
            1923.30,
            1903.49,
            1406.46,
            1451.37,
            1480.20,
            1780.43,
            1329.14,
            1328.64,
            750.05,
        ]
    )
    np.testing.assert_allclose(p * q / 1e6, v, atol=0.01)
    write(
        "ghana.csv",
        "year tonnes USD_per_t million_USD",
        zip(range(2015, 2025), q, p, v),
    )
    print("divergent years", 2016 + np.where(np.diff(p) * np.diff(v) < 0)[0])
    print("2024 break-even unit value", v[-2] * 1e6 / q[-1])
    # Percent-point indices, all combinations equally represented.
    grid = np.array(
        list(
            itertools.product(
                [0, 10, 20, 30, 40],
                [-10, 0, 10],
                [-10, 0, 10, 20],
                [0, 10, 20],
                [-10, 0, 10],
                [-5, 0, 5],
            )
        )
    )
    h, d, g, f, s, u = grid.T

    def margin(loss):
        return (100 - loss) * (100 + g) / 100 - 100 - f

    actual = margin(h + d + s + u)
    X = np.stack(
        [
            margin(h),
            margin(h + 10),
            margin(h + d),
            margin(h + d + s),
            margin(h + d + 2 * s),
        ],
        1,
    )
    names = ["historic", "fixed_plus10", "updated", "soil", "soil_overweight"]
    # PyIgnite maps loss scenarios to gross income less food basket, in index points.
    loss = np.stack([h, h + 10, h + d, h + d + s, h + d + 2 * s], 1)
    inputs = np.column_stack(
        [100 + g, loss * (100 + g[:, None]) / 100, 100 + f]
    ).astype("f")
    W = np.column_stack([np.ones(5), -np.eye(5), -np.ones(5)]).astype("f")
    for backend in ["numpy", "scalar", "fused"]:
        model = pyignite.FCBlock(
            [(np.eye(7, dtype="f"), np.full(7, 50, "f")), (W, np.full(5, 50, "f"))],
            backend=backend,
        )
        y = model(inputs)
        np.testing.assert_allclose(y, X, rtol=0, atol=1e-5)
    out = []
    for group, keep in [
        ("all", h >= 0),
        ("adverse", d == 10),
        ("stable", d == 0),
        ("better", d == -10),
        ("no_soil_effect", s == 0),
    ]:
        for t in [-20, -10, 0]:
            risk = actual[keep] < t
            for name, z in zip(names, y[keep].T):
                flag = z < t
                out.append(
                    [
                        group,
                        t,
                        name,
                        len(z),
                        sum(risk),
                        sum(risk & ~flag),
                        sum(~risk & flag),
                    ]
                )
    write("results.csv", "group threshold model n risk missed false_alert", out)
    print("passed", 3 * y.size)


def flavour():
    # All combinations of available, authorised evidence. Stage gates are independent.
    fields = "lot cultivar environment harvest process transit recipe chemistry panel context permission".split()
    x = np.array(list(itertools.product([0, 1], repeat=len(fields))), dtype="f")
    gates = {
        "trace": [0, 1, 2, 3, 4, 5, 6, 10],
        "chemical_test": [0, 7, 10],
        "sensory_test": [0, 8, 10],
        "experience_test": [0, 8, 9, 10],
        "full_review": list(range(11)),
    }
    w = np.zeros((len(gates), len(fields)), "f")
    for row, idx in zip(w, gates.values()):
        row[idx] = 1
    # With binary evidence, positive margin means every required field is present.
    expected = np.stack([x[:, i].all(axis=1) for i in gates.values()], axis=1)
    for backend in ["numpy", "scalar", "fused"]:
        block = pyignite.FCBlock(
            [
                (np.eye(len(fields), dtype="f"), np.zeros(len(fields), "f")),
                (w, 0.5 - w.sum(1)),
            ],
            backend=backend,
        )
        flags = block(x) > 0
        np.testing.assert_array_equal(flags, expected)
    rows = []
    for label, missing in [
        ("complete", []),
        ("farmer", [1, 2, 3]),
        ("trader", [5]),
        ("brand", [6]),
        ("lab", [7]),
        ("panel", [8]),
        ("community_context", [9]),
        ("consent", [10]),
        ("batch_link", [0]),
    ]:
        state = np.ones(len(fields))
        state[missing] = 0
        i = np.flatnonzero((x == state).all(1)).item()
        rows.append([label, *flags[i].astype(int)])
    write("flavour.csv", "missing " + " ".join(gates), rows)
    print("flavour gate checks", 3 * flags.size)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    tropic()
    flavour()
