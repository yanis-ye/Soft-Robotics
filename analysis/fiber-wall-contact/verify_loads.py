"""Cross-check every accepted step against the separately serialized rod coordinates."""
import argparse
import json
from pathlib import Path

import numpy as np

from summarize import read_diag


def loads_from_nodes(xyz, inner, outer, radius, band, stiffness, length):
    # Straight concentric channel along x, uniform undeformed element lengths.
    rho = np.hypot(xyz[:, :, 1], xyz[:, :, 2])
    weights = np.full(rho.shape[1], length/(rho.shape[1]-1))
    weights[[0, -1]] *= 0.5
    outer_compression = np.maximum(0, band - (outer - radius - rho))
    inner_compression = np.maximum(0, band - (rho - inner - radius))
    return stiffness*(outer_compression @ weights), stiffness*(inner_compression @ weights)


def verify(case):
    run = case/"run"
    manifest = json.loads((run/"run_manifest.json").read_text(encoding="utf-8"))
    if manifest["status"] != "complete":
        raise ValueError("Expected completed, validated P0 simulation")
    cfg = json.loads((case/"case.json").read_text(encoding="utf-8"))["shared"]
    channel, contact = cfg["channel"], cfg["contact"]
    if (channel["axis"] != [1, 0, 0] or channel["center_m"] != [0, 0, 0]
            or channel["eccentricity_m"] != [0, 0, 0] or channel["curvature_m_inv"] != 0
            or contact["normal_damping_n_s_m2"] != 0):
        raise ValueError("This check assumes a straight, concentric x-channel and zero normal damping")
    band = contact["activation_distance_m"]
    geom = cfg["geometry"]
    data = run/"datafiles"
    diag = read_diag(data/"diag.txt", band)
    shape_file, = data.glob("simDER_rodLength_*.txt")
    shape = np.loadtxt(shape_file, ndmin=2).reshape(-1, cfg["mesh"]["num_vertices"], 4)
    # These experiments save every accepted step. Coordinates are printed with
    # ten significant digits, so independent normals can differ at round-off.
    np.testing.assert_allclose(shape[:, :, 0], np.broadcast_to(diag["t"][1:, None], shape.shape[:2]),
                               atol=2e-9, rtol=0)
    ri = channel["inner_radius_m"]
    ro = ri + manifest["selected_condition"]["gap_m"]
    outer, inner = loads_from_nodes(shape[:, :, 1:], ri, ro, geom["rod_radius_m"], band,
                                    contact["normal_stiffness_n_m2"], geom["rod_length_m"])
    print(f"{case.name}: {len(shape)} accepted steps")
    for computed, side in ((outer, "outer"), (inner, "inner")):
        stored = diag[side+"NormalN"][1:]
        np.testing.assert_allclose(computed, stored, rtol=1e-6, atol=5e-8)
        print(f"  {side}: peak {computed.max():.9g} N, max abs difference "
              f"{np.abs(computed-stored).max():.3g} N")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cases", nargs="+", type=Path, help="Case directories created by run_case.py")
    for directory in parser.parse_args().cases:
        verify(directory)
