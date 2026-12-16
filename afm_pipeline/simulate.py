"""Simulators that return a Df stack of shape (nz, ny, nx), lowest tip height first.

simulate_ppafm : the real one. Needs ppafm with the OpenCL extra and a working
                 OpenCL driver. Written from the ppafm 0.4.1 source (AFMulator
                 constructor, eval, plot_images, ml Generator placement rule).
                 Not run on a GPU yet. First job for the person who owns it:
                 simulate benzene, look at the slices, check atoms and bonds.

simulate_toy   : a crude CPU stand in made of Gaussians. It is NOT physics.
                 It only exists so the scoring, ranking and calibration code
                 can be tested before ppafm works.
"""

import numpy as np

ATOMIC_NUMBER = {"H": 1, "C": 6, "N": 7, "O": 8, "F": 9, "S": 16, "Cl": 17, "Br": 35}

DEFAULT_PARAMS = dict(
    fov=(12.0, 12.0),          # scan window size in Angstrom (x, y)
    nxy=(120, 120),            # pixels (x, y), so 0.1 Angstrom per pixel
    z_start=None,              # lowest tip height window start. None = rule from the ppafm generator
    z_span=3.0,                # scan range in z, Angstrom
    nz_total=30,               # z steps before the oscillation average
    df_steps=10,               # steps averaged = oscillation amplitude / dz
    dist_above=5.3,            # ppafm generator default distance above the top atom
    tip_Z=8,                   # 8 = oxygen, a CO tip
    tip_stiffness=(0.25, 0.25, 0.0, 30.0),  # N/m, lateral stiffness is the tip bending knob
    f0=30300.0,
    k=1800.0,
)


def _merged(params):
    p = dict(DEFAULT_PARAMS)
    if params:
        p.update(params)
    return p


def simulate_ppafm(cand, params=None, afmulator=None):
    """Return (stack, tip_heights). stack has shape (nz, ny, nx).

    Pass the same afmulator object back in for many candidates, building it is slow.
    Electrostatics are off (qs=None) in this first version.
    """
    from ppafm.ocl.AFMulator import AFMulator  # imported late so the toy path works without ppafm

    p = _merged(params)
    nx, ny = p["nxy"]
    n_out = p["nz_total"] - p["df_steps"] + 1

    if afmulator is None:
        afmulator = AFMulator(
            scan_dim=(nx, ny, p["nz_total"]),
            scan_window=((0.0, 0.0, 0.0), (p["fov"][0], p["fov"][1], p["z_span"])),
            iZPP=p["tip_Z"],
            df_steps=p["df_steps"],
            tipStiffness=list(p["tip_stiffness"]),
            f0Cantilever=p["f0"],
            kCantilever=p["k"],
        )

    Zs = np.array([ATOMIC_NUMBER[s] for s in cand.symbols], dtype=int)
    xyz = cand.xyz.copy()

    # same placement rule as ppafm.ml.Generator: centre the molecule laterally,
    # put the top atom a fixed distance under the top of the scan window
    xyz[:, :2] += np.array(p["fov"]) / 2 - xyz[:, :2].mean(axis=0)
    top = int(np.argmax(xyz[:, 2]))
    r_atom = afmulator.typeParams[Zs[top] - 1][0]
    r_pp = afmulator.typeParams[afmulator.iZPP - 1][0]
    total_distance = p["dist_above"] + r_atom + r_pp
    z_max_window = afmulator.scan_window[1][2]
    xyz[:, 2] += (z_max_window - total_distance) - xyz[:, 2].max()

    raw = afmulator.eval(xyz, Zs, None)           # shape (nx, ny, n_out), z index runs downward
    stack = np.ascontiguousarray(raw[:, :, ::-1].T).astype(np.float32)   # (n_out, ny, nx), lowest first
    z0 = afmulator.scan_window[0][2]
    z1 = afmulator.scan_window[1][2] - afmulator.df_steps * afmulator.dz
    heights = np.linspace(z0, z1, n_out) + afmulator.amplitude / 2
    return stack, heights


def simulate_toy(cand, params=None):
    """Gaussian blobs that widen and fade with height. Test only, not physics."""
    p = _merged(params)
    nx, ny = p["nxy"]
    n_out = p["nz_total"] - p["df_steps"] + 1
    n_out = min(n_out, 10)
    px = p["fov"][0] / nx
    xs = (np.arange(nx) + 0.5) * px
    ys = (np.arange(ny) + 0.5) * (p["fov"][1] / ny)
    X, Y = np.meshgrid(xs, ys)
    amp = {"H": 0.4, "C": 1.0, "N": 0.9, "O": 0.8, "F": 0.7, "S": 1.3, "Cl": 1.2, "Br": 1.4}
    xyz = cand.xyz.copy()
    xyz[:, :2] += np.array(p["fov"]) / 2 - xyz[:, :2].mean(axis=0)
    ztop = xyz[:, 2].max()
    stack = np.zeros((n_out, ny, nx), dtype=np.float32)
    heights = 3.0 + 0.1 * np.arange(n_out)
    for k, h in enumerate(heights):
        for s, (x, y, z) in zip(cand.symbols, xyz):
            d = h + (ztop - z)
            sig = 0.45 + 0.08 * d
            stack[k] += amp[s] * np.exp(-0.5 * ((X - x) ** 2 + (Y - y) ** 2) / sig ** 2) * np.exp(-0.15 * (d - 3.0))
    return stack, heights
