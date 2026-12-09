"""Fit the registered force model to one source's in-vivo group means."""

import argparse
import csv
import json
from pathlib import Path

import numpy as np
from scipy.stats import t


TARGET = (7.5, 15, 25, 35, 50, 80, 100)
CONDITION = "in vivo; flat-polished tip"
DATA = Path(__file__).parent / "data" / "obaid2026_penetration_force.csv"


def fit_means(diameters, forces):
    d = np.array(diameters, dtype=float)
    y = np.array(forces, dtype=float)
    design = np.column_stack((d, d**2))
    coeff = np.linalg.lstsq(design, y, rcond=None)[0]
    residuals = y - design @ coeff
    df = len(d) - 2
    cov = np.linalg.inv(design.T @ design) * (residuals @ residuals / df)
    tc = t.ppf(0.975, df)
    intervals = np.column_stack((coeff - tc * np.sqrt(cov.diagonal()),
                                 coeff + tc * np.sqrt(cov.diagonal())))

    # Divide both components of the force at D=100 by 100 before taking the ratio.
    numerator = np.array([0., 100.])
    denominator = np.array([1., 100.])
    den = denominator @ coeff
    den_error = tc * np.sqrt(denominator @ cov @ denominator)
    den_ci = np.array([den - den_error, den + den_error])
    q = (numerator @ coeff) / den if den != 0 else None
    q_ci = None
    if q is not None and (den_ci[0] > 0 or den_ci[1] < 0):
        # Invert the t test at q+z. Centering at q avoids subtracting nearly
        # equal squares when the force series is almost exactly linear.
        contrast = numerator - q * denominator
        lead = den_ci[0] * den_ci[1]
        center = -tc**2 * (contrast @ cov @ denominator) / lead
        width = np.sqrt(center**2 + tc**2 * (contrast @ cov @ contrast) / lead)
        q_ci = [q + center - width, q + center + width]

    return {
        "diameters_um": diameters, "residual_df": df,
        "alpha": coeff[0], "alpha_ci95": intervals[0].tolist(),
        "beta": coeff[1], "beta_ci95": intervals[1].tolist(),
        "force_at_100_uN": 100 * den, "force_at_100_ci95": (100 * den_ci).tolist(),
        "q": q, "q_ci95": q_ci,
    }


def analyze(rows, source=None):
    """Only pool rows with the same source identifier and a unique finite group mean."""
    by_source = {}
    for row in rows:
        if row["condition"].strip() != CONDITION or not row["source"].strip():
            continue
        if not str(row["force_uN"]).strip():
            continue
        diameter = float(row["diameter_um"])
        force = float(row["force_uN"])
        if diameter in TARGET and np.isfinite(force):
            groups = by_source.setdefault(row["source"].strip(), {})
            groups.setdefault(diameter, []).append(force)

    result = {"decision": "无法判断", "reason": "", "source": source, "fit": None}
    if source is None:
        if len(by_source) != 1:
            result["reason"] = "缺少可核实的同条件均值或存在多个来源，须按来源分别分析。"
            result["eligible_sources"] = sorted(by_source)
            return result
        source = next(iter(by_source))
        result["source"] = source
    groups = by_source.get(source, {})
    diameters = [d for d in TARGET if len(groups.get(d, [])) == 1]
    result["missing_or_ambiguous_um"] = [d for d in TARGET if d not in diameters]
    if len(diameters) < 4 or 100 not in diameters:
        result["reason"] = "可识别组不足四组或缺少 100 μm 组，未达描述性拟合门槛。"
        return result

    fit = fit_means(diameters, [groups[d][0] for d in diameters])
    result["fit"] = fit
    if len(diameters) < len(TARGET):
        result["reason"] = "未核实全部七组均值，拟合仅作子集描述。"
        return result
    if fit["force_at_100_ci95"][0] <= 0 or fit["q_ci95"] is None:
        result["reason"] = "100 μm 预测均值的区间未完全位于零以上，或 q 区间无界。"
        return result

    q_lo, q_hi = fit["q_ci95"]
    a_lo, a_hi = fit["alpha_ci95"]
    if -0.20 < q_lo and q_hi < 0.20 and 1.5 <= a_lo and a_hi <= 89:
        result.update(decision="支持", reason="q 与 α 的整个区间均落在预注册支持范围内。")
    elif q_lo >= 0.50 or q_hi <= -0.50 or a_hi < 1.5 or a_lo > 89:
        result.update(decision="否定", reason="q 或 α 的整个区间达到预注册否定条件。")
    else:
        result["reason"] = "区间未达到支持或否定的判据。"
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv_path", type=Path, nargs="?", default=DATA)
    parser.add_argument("--source", help="Exact source identifier in the CSV")
    args = parser.parse_args()
    with args.csv_path.open(encoding="utf-8-sig", newline="") as stream:
        result = analyze(csv.DictReader(stream), args.source)
    print(json.dumps(result, ensure_ascii=False, indent=2, allow_nan=False))
