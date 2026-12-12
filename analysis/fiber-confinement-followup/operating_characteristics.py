"""Pass probabilities of criteria M and G under simple scenarios (PREREGISTRATION.md).

Each cycle is drawn independently from a normal distribution, 20 cycles a run,
20,000 repetitions per scenario, fixed seed. Standard library only.

    python -B operating_characteristics.py
"""
import random
import sys
from pathlib import Path
from statistics import fmean, stdev

sys.path.insert(0, str(Path(__file__).resolve().parent))
import analyze_followup as fu  # noqa: E402

base = fu.base
REPEATS = 20000
CYCLES = 20


def interval(values):
    stats = base.window(values)
    return stats["low_um"], stats["high_um"]


def friction_table(m_ref, spreads, means):
    strong, half = -fu.STRONG_SHARE * m_ref, -fu.HALF_SHARE * m_ref
    rng = random.Random(20261211)
    rows = []
    for spread in spreads:
        for mean in means:
            counts = {"friction-required": 0, "friction-halves": 0, "friction-independent": 0}
            for _ in range(REPEATS):
                low, high = interval([rng.gauss(mean, spread) for _ in range(CYCLES)])
                if low > strong:
                    counts["friction-required"] += 1
                elif low > half:
                    counts["friction-halves"] += 1
                elif high < half:
                    counts["friction-independent"] += 1
            rows.append((spread, mean, {k: v / REPEATS for k, v in counts.items()}))
    return rows


def gap_table(r6, spread, scenarios):
    rng = random.Random(20261212)
    r6_mean = fmean(r6)
    rows = []
    for r9_mean, r10_mean in scenarios:
        passes = 0
        for _ in range(REPEATS):
            r9 = [rng.gauss(r9_mean, spread) for _ in range(CYCLES)]
            r10 = [rng.gauss(r10_mean, spread) for _ in range(CYCLES)]
            means = [r6_mean, fmean(r9), fmean(r10)]
            g1 = all(interval(v)[0] > 0 for v in (r6, r9, r10))
            g2 = min(means) > 0 and max(means) <= fu.RATIO_LIMIT * min(means)
            passes += g1 and g2
        rows.append((r9_mean, r10_mean, passes / REPEATS))
    return rows


def main():
    first = fu.load_first()
    m_ref, _ = fu.reference_magnitude(first)
    r4 = first["R4"]["values"]
    r6 = first["R6"]["values"]
    print(f"reference magnitude {m_ref:.1f} um/cycle; R4 first {len(r4)} cycles: "
          f"mean {fmean(r4):.1f}, sd {stdev(r4):.1f}; R6 sd {stdev(r6):.1f}")
    print("\nM: spread, true mean -> P(required), P(halves), P(independent)")
    for spread, mean, p in friction_table(m_ref, (65.0, 90.0), (20.0, 0.0, -31.0, -62.0, -124.0)):
        print(f"  sd {spread:4.0f}  mean {mean:7.1f}  ->  {p['friction-required']:.2f}  "
              f"{p['friction-halves']:.2f}  {p['friction-independent']:.2f}")
    print("\nG: true means of R9, R10 -> P(G1 and G2), R6 fixed at its data")
    for spread in (20.0, 40.0):
        for r9, r10, p in gap_table(r6, spread, ((174, 174), (120, 174), (87, 174), (60, 174),
                                                  (174, 87), (-50, 174))):
            print(f"  sd {spread:4.0f}  R9 {r9:5.0f}  R10 {r10:5.0f}  ->  {p:.2f}")


if __name__ == "__main__":
    main()
