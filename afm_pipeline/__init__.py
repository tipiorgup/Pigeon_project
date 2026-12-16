"""Proof of concept pipeline: candidates -> simulate -> score -> probabilities.

Interfaces (shared by all three people)

    Candidate        : name, symbols (list of str), xyz (N x 3 array, Angstrom)
    simulate(...)    : candidate -> Df stack, shape (nz, ny, nx), float32
    score_stack(...) : (simulated stack, measured stack) -> float, lower is better
    posterior(...)   : array of scores -> array of probabilities summing to 1

Both stacks must share the same shape, the same pixel size and the same
height order (lowest tip height first). Resampling the measured data to the
simulated grid is the job of the data loader, not of the scorer.
"""

from .candidates import Candidate, save_xyz, load_xyz
from .scoring import score_stack, score_map, estimate_shift
from .posterior import posterior, calibrate_T, bootstrap_posterior
