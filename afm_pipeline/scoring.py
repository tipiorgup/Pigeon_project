"""Compare a simulated Df stack with a measured Df stack.

Design (see plan section 5b):
  1. blur every slice a little, so a sub pixel offset does not dominate
  2. normalise every slice (zero mean, unit spread), so absolute Hz and the
     colormap do not matter, only the pattern
  3. find the best integer shift between the two stacks (drift, centering)
  4. mean squared difference over all slices, optionally inside a mask

Lower score means a better match. Stacks have shape (nz, ny, nx).
"""

import numpy as np
from scipy.ndimage import gaussian_filter, shift as nd_shift


def _prep(stack, sigma):
    stack = np.asarray(stack, dtype=np.float32)
    out = np.empty_like(stack)
    for k in range(stack.shape[0]):
        sl = gaussian_filter(stack[k], sigma) if sigma > 0 else stack[k]
        sd = sl.std()
        out[k] = (sl - sl.mean()) / (sd if sd > 1e-12 else 1.0)
    return out


def estimate_shift(sim_n, meas_n, max_shift=6):
    """Integer (dy, dx) that moves sim_n onto meas_n, from FFT cross correlation.

    Inputs are prepared stacks. The shift is searched inside +-max_shift pixels.
    """
    a = sim_n.mean(axis=0)
    b = meas_n.mean(axis=0)
    fa = np.fft.rfft2(a)
    fb = np.fft.rfft2(b)
    cc = np.fft.irfft2(fb * np.conj(fa), s=a.shape)
    ny, nx = a.shape
    best, best_val = (0, 0), -np.inf
    for dy in range(-max_shift, max_shift + 1):
        for dx in range(-max_shift, max_shift + 1):
            v = cc[dy % ny, dx % nx]
            if v > best_val:
                best_val, best = v, (dy, dx)
    return best


def score_map(sim, meas, sigma=2.0, max_shift=6, align=True):
    """Squared difference map, shape (nz, ny, nx), after blur, normalise, align."""
    sim_n = _prep(sim, sigma)
    meas_n = _prep(meas, sigma)
    if align:
        dy, dx = estimate_shift(sim_n, meas_n, max_shift)
        if dy or dx:
            sim_n = nd_shift(sim_n, (0, dy, dx), order=1, mode="nearest")
    return (sim_n - meas_n) ** 2


def score_stack(sim, meas, sigma=2.0, max_shift=6, align=True, mask=None):
    """Single number, lower is better. mask is a (ny, nx) boolean array or None."""
    d = score_map(sim, meas, sigma, max_shift, align)
    if mask is not None:
        d = d[:, mask]
    return float(d.mean())
