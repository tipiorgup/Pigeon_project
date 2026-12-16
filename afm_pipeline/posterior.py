"""Turn candidate scores into probabilities and check how honest they are.

    p_i is proportional to exp(-(s_i - s_min) / T) * prior_i

T is the one free parameter. It is chosen on synthetic cases where the true
candidate is known: pick the T that gives the true candidate the highest
average log probability (maximum likelihood). A T that is too small gives
overconfident answers, a T that is too large gives a flat answer.
"""

import numpy as np


def posterior(scores, T, log_prior=None):
    s = np.asarray(scores, dtype=float)
    z = -(s - s.min()) / T
    if log_prior is not None:
        z = z + np.asarray(log_prior, dtype=float)
    z -= z.max()
    w = np.exp(z)
    return w / w.sum()


def calibrate_T(cases, grid=None):
    """cases: list of (scores array, index of true candidate). Returns best T and the table."""
    if grid is None:
        grid = np.logspace(-3, 1, 41)
    table = []
    for T in grid:
        ll = 0.0
        for scores, true_idx in cases:
            p = posterior(scores, T)
            ll += np.log(max(p[true_idx], 1e-12))
        table.append((float(T), ll / len(cases)))
    best = max(table, key=lambda t: t[1])
    return best[0], table


def bootstrap_posterior(score_fn, measured, n=30, noise_frac=0.15, T=0.1, rng=None):
    """Repeat the ranking with extra noise on the measured stack.

    score_fn(measured_stack) must return an array with one score per candidate.
    Returns mean probability, spread, and how often each candidate ranked first.
    """
    rng = np.random.default_rng(rng)
    measured = np.asarray(measured, dtype=np.float32)
    spread = measured.std()
    ps, firsts = [], None
    for _ in range(n):
        noisy = measured + rng.normal(0.0, noise_frac * spread, measured.shape).astype(np.float32)
        s = np.asarray(score_fn(noisy), dtype=float)
        ps.append(posterior(s, T))
        if firsts is None:
            firsts = np.zeros(len(s))
        firsts[int(np.argmin(s))] += 1
    ps = np.array(ps)
    return ps.mean(axis=0), ps.std(axis=0), firsts / n
