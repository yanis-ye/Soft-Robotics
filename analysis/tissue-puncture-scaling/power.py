"""How often could the registered test say "support" if the law were exactly linear?

Assumptions: the true group mean is F = alpha * D at all seven registered
diameters, with alpha from a zero-intercept linear fit to the five in vivo
groups; each simulated group mean has a normal error with standard deviation
SD / sqrt(n), using the SD and n read from Obaid et al. Fig. 2 (data/README.md;
the 7.5 and 35 um rows borrow the ex vivo SD and n). Every simulated data set
goes through fit_means() and the registered support rule. The error scale is
also varied by 0.5x to 1.5x. Fixed seed, 20,000 data sets per row.

    python power.py
"""
import numpy as np

from fit import fit_means

DIAMETERS = np.array([7.5, 15, 25, 35, 50, 80, 100.0])
SD = np.array([35, 56, 105, 81, 149, 124, 166.0])
N = np.array([3, 4, 5, 4, 5, 4, 4.0])
IN_VIVO = {15: 158, 25: 305, 50: 467, 80: 850, 100: 1611}
REPEATS = 20000


def supports(result):
    q, alpha = result["q_ci95"], result["alpha_ci95"]
    return (q is not None and -0.20 < q[0] and q[1] < 0.20
            and 1.5 <= alpha[0] and alpha[1] <= 89)


def main():
    d = np.array(list(IN_VIVO), dtype=float)
    f = np.array(list(IN_VIVO.values()), dtype=float)
    alpha = float(d @ f / (d @ d))
    rng = np.random.default_rng(20261211)
    print(f"true law F = {alpha:.2f} D (uN, um); group-mean error SD/sqrt(n) times the scale")
    for scale in (0.5, 0.75, 1.0, 1.25, 1.5):
        error = scale * SD / np.sqrt(N)
        hits = sum(supports(fit_means(list(DIAMETERS), list(alpha * DIAMETERS
                                                            + rng.normal(0, error))))
                   for _ in range(REPEATS))
        print(f"  scale {scale:4.2f}: P(support) = {hits / REPEATS:.3f}")


if __name__ == "__main__":
    main()
