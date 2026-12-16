"""Bridge: export afmflow AFM results onto the native EDS grid used by the EDS notebooks.

Produces exactly what EDS/04_Correlative_ML_and_Team_Integration.ipynb accepts as "team input":
    <eds_root>/results/<Sample>_team_inputs/afm_on_eds_grid.npz
        height [ny,nx] float  mean levelled AFM height per EDS cell (um), NaN where not valid
        valid  [ny,nx] bool   cell has >= min_coverage AFM coverage
        coverage [ny,nx]      fraction of the cell footprint covered by valid AFM pixels (extra, informative)
        x_pixel, y_pixel, x_stage_sem_frame, y_stage_sem_frame   copied verbatim from the 03B export
    <eds_root>/results/<Sample>_team_inputs/afm_on_eds_grid.json
        height_unit, alignment_evidence (+ provenance)

Conventions (from afmflow.io.Grid): pixel i of the reference (SEM) grid sits at x0 + i*dx (pixel centre), um.
The EDS cell centres are the 03B arrays x_stage_sem_frame / y_stage_sem_frame (1-D, per column / per row).
"""
import json
from pathlib import Path

import numpy as np

from .io import Grid

TEAM_KEYS = ("x_pixel", "y_pixel", "x_stage_sem_frame", "y_stage_sem_frame")


def load_afm_field(field_dir):
    """Read one afmflow field output folder (<out>/<field>/exports)."""
    ex = Path(field_dir) / "exports"
    reg = json.loads((ex / "registration.json").read_text(encoding="utf-8"))
    g = Grid(**{k: reg["ref_grid"][k] for k in ("x0", "y0", "dx", "dy", "nx", "ny")})
    h = np.load(ex / "afm_on_ref_grid_um.npy").astype(float)
    m = np.load(ex / "afm_valid_mask_on_ref.npy").astype(bool) & np.isfinite(h)
    if h.shape != (g.ny, g.nx):
        raise ValueError(f"AFM export shape {h.shape} != ref grid {(g.ny, g.nx)}")
    return h, m, g, reg


def load_eds_grid(npz_03b):
    """Read the native EDS grid definition from the 03B (or 03) export."""
    with np.load(npz_03b, allow_pickle=False) as z:
        missing = [k for k in TEAM_KEYS if k not in z.files]
        if missing:
            raise KeyError(f"{npz_03b} lacks {missing}; run 03B through its export cell")
        e = {k: np.asarray(z[k]) for k in TEAM_KEYS}
    ny, nx = len(e["y_pixel"]), len(e["x_pixel"])
    if e["x_stage_sem_frame"].shape != (nx,) or e["y_stage_sem_frame"].shape != (ny,):
        raise ValueError("expected 1-D per-axis stage arrays; got "
                         f"{e['x_stage_sem_frame'].shape}, {e['y_stage_sem_frame'].shape}")
    return e, (ny, nx)


def _edges(c):
    """Cell edges from (monotonic) cell centres; works for ascending or descending axes."""
    c = np.asarray(c, float)
    if len(c) < 2:
        raise ValueError("need >= 2 EDS cells per axis")
    mid = (c[1:] + c[:-1]) / 2
    return np.concatenate([[c[0] - (mid[0] - c[0])], mid, [c[-1] + (c[-1] - mid[-1])]])


def _index_ranges(edges_um, start, step, n):
    """For each cell [edge_i, edge_i+1) return [lo, hi) index range on a ref axis (pixel centres start + i*step)."""
    lo_um, hi_um = np.minimum(edges_um[:-1], edges_um[1:]), np.maximum(edges_um[:-1], edges_um[1:])
    if step > 0:
        lo = np.ceil((lo_um - start) / step); hi = np.ceil((hi_um - start) / step)
    else:  # descending ref axis: index grows as coordinate falls
        lo = np.ceil((hi_um - start) / step); hi = np.ceil((lo_um - start) / step)
    expected = (hi_um - lo_um) / abs(step)          # pixels the full cell would contain
    return np.clip(lo, 0, n).astype(int), np.clip(hi, 0, n).astype(int), expected


def afm_to_eds_grid(h, m, g, eds, shape, unit_scale=1.0, afm_offset_um=(0.0, 0.0), min_coverage=0.8):
    """Block-average AFM height (ref grid) into each native EDS cell.

    unit_scale     multiply EDS stage coordinates by this to get um (1.0 if 03B stage units are um)
    afm_offset_um  shift added to AFM positions, e.g. the registration-check consensus offset if you decide to apply it
    """
    ny, nx = shape
    ox, oy = afm_offset_um
    xe = _edges(eds["x_stage_sem_frame"] * unit_scale) - ox   # move EDS cells into the un-shifted AFM frame
    ye = _edges(eds["y_stage_sem_frame"] * unit_scale) - oy
    xlo, xhi, xexp = _index_ranges(xe, g.x0, g.dx, g.nx)
    ylo, yhi, yexp = _index_ranges(ye, g.y0, g.dy, g.ny)

    hz = np.where(m, h, 0.0)
    # summed-area tables -> O(1) sum per cell
    S = np.pad(hz.cumsum(0).cumsum(1), ((1, 0), (1, 0)))
    C = np.pad(m.astype(float).cumsum(0).cumsum(1), ((1, 0), (1, 0)))
    Y0, X0 = np.meshgrid(ylo, xlo, indexing="ij"); Y1, X1 = np.meshgrid(yhi, xhi, indexing="ij")
    box = lambda T: T[Y1, X1] - T[Y0, X1] - T[Y1, X0] + T[Y0, X0]
    s, n = box(S), box(C)
    coverage = n / np.maximum(np.outer(yexp, xexp), 1e-12)
    with np.errstate(invalid="ignore", divide="ignore"):
        height = np.where(n > 0, s / n, np.nan)
    valid = (coverage >= min_coverage) & np.isfinite(height)
    height = np.where(valid, height, np.nan)
    assert height.shape == valid.shape == (ny, nx)
    return height, valid, np.clip(coverage, 0, 1)


def locate(eds, x_um, y_um, unit_scale=1.0):
    """Nearest EDS cell (x_pixel, y_pixel) to a SEM-frame point, and its distance (um) - for sanity checks."""
    xs, ys = eds["x_stage_sem_frame"] * unit_scale, eds["y_stage_sem_frame"] * unit_scale
    i, j = int(np.argmin(abs(xs - x_um))), int(np.argmin(abs(ys - y_um)))
    return i, j, float(np.hypot(xs[i] - x_um, ys[j] - y_um))


def export_for_eds(field_dir, npz_03b, team_dir, unit_scale=1.0, afm_offset_um=(0.0, 0.0),
                   min_coverage=0.8, summary_row=None, check_point_um=None):
    """Write afm_on_eds_grid.npz/.json for EDS notebook 04. Returns a small report dict."""
    h, m, g, reg = load_afm_field(field_dir)
    eds, shape = load_eds_grid(npz_03b)
    height, valid, cov = afm_to_eds_grid(h, m, g, eds, shape, unit_scale, afm_offset_um, min_coverage)

    n_valid = int(valid.sum())
    if n_valid == 0:
        raise RuntimeError("No EDS cell received AFM coverage: check unit_scale (um vs nm/mm), "
                           "y orientation and that both exports are for the same sample/field.")

    team_dir = Path(team_dir); team_dir.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(team_dir / "afm_on_eds_grid.npz", height=height, valid=valid, coverage=cov,
                        **{k: eds[k] for k in TEAM_KEYS})   # verbatim copies: notebook 04 uses np.array_equal

    flag = (summary_row or {}).get("registration_flag", "n/a")
    detail = (summary_row or {}).get("registration_detail", "")
    evidence = (f"afmflow {reg.get('method')} ({reg.get('final')}); registration check: {flag} {detail}; "
                f"AFM offset applied before export: {list(afm_offset_um)} um; "
                f"EDS unit_scale {unit_scale}; min coverage {min_coverage}; {n_valid} valid EDS cells")
    report = dict(height_unit="um", alignment_evidence=evidence, field=reg.get("field"),
                  source=str(Path(field_dir).resolve()), eds_grid_source=str(Path(npz_03b).resolve()),
                  eds_shape=list(shape), n_valid_cells=n_valid, afm_offset_um=list(afm_offset_um),
                  unit_scale=unit_scale, min_coverage=min_coverage,
                  registration_status="provisional; not metrology-certified")
    if check_point_um is not None:                       # e.g. the top decision-table feature
        i, j, d = locate(eds, *check_point_um, unit_scale=unit_scale)
        report["check_point"] = dict(sem_um=list(check_point_um), nearest_eds_xy=[i, j], distance_um=d,
                                     afm_height_there_um=None if not valid[j, i] else float(height[j, i]))
    (team_dir / "afm_on_eds_grid.json").write_text(json.dumps(report, indent=2, allow_nan=False), encoding="utf-8")
    return report
