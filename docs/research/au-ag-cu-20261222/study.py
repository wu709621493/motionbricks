"""Project AU–AG–CU, H9–H12. Python 3.9+, standard library. Sources in ../au-ag-cu-20261222.md."""
from math import ceil, isclose
from statistics import mean


def payments(limit, change_cost):
    # Each coin weighs one unit. The seller settles excess by a separate channel.
    def loss(price, value):
        count = ceil(price / value)
        return count + change_cost * (count * value - price)

    return {v: mean(loss(p, v) for p in range(1, limit + 1))
            for v in (1, 2, 5, 10, 20, 50, 100)}


def main():
    for limit in (20, 100):
        for cost in (0, 0.25, 1, 4):
            scores = payments(limit, cost)
            best = [v for v in scores if isclose(scores[v], min(scores.values()))]
            print("H9", limit, cost, best, scores)
    assert payments(100, 0)[100] == 1
    assert payments(100, 1)[10] == 10
    assert payments(20, 1)[1] == 10.5

    # Link & El-Sayed, Figure 1b and accompanying text. Both axes in nm.
    peaks = [(9, 517), (15, 520), (22, 521), (48, 533), (99, 575)]
    shifts = [b[1] - a[1] for a, b in zip(peaks, peaks[1:])]
    assert sum(shifts) == 58 and shifts == [3, 1, 12, 42]
    print("H10 adjacent peak shifts, nm", shifts)

    # Dated milestones only. No inference about the first discovery.
    recipe, earliest, latest, sample, spectroscopy = 1678, 1685, 1690, 1856, 2000
    assert recipe < earliest <= latest < sample < spectroscopy
    print("H11 goblet to sample, years", sample - latest, sample - earliest)
    print("H11 recipe to spectroscopy publication, years", spectroscopy - recipe)

    # USGS 2025 estimates. USD/kg, resistivity in 1e-8 ohm m at 20 C.
    prices = {"Au": 3300 / 0.0311034768, "Ag": 38 / 0.0311034768,
              "Cu": 4.80 / 0.45359237}
    rho = {"Au": 2.44, "Ag": 1.59, "Cu": 1.70}
    assert sorted(prices, key=prices.get) == ["Cu", "Ag", "Au"]
    assert sorted(rho, key=rho.get) == ["Ag", "Cu", "Au"]
    for metal, price in prices.items():
        resistance = rho[metal] * 1e-8 * 100 / 1e-6
        print("H12", metal, round(price, 2), "USD/kg", round(resistance, 3),
              "ohm", round(100 * resistance, 2), "W at 10 A")
    assert isclose(rho["Cu"] / rho["Ag"], 1.06918, rel_tol=1e-5)


if __name__ == "__main__":
    main()
