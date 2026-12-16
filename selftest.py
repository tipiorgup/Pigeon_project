"""Self test on toy data. Checks the plumbing, not the physics.

Run:  python selftest.py

What it shows
  1. candidates that differ at one site are ranked against a noisy, shifted "measurement"
  2. T is calibrated on many synthetic cases where the truth is known
  3. a held out case gets probabilities, with a bootstrap spread
  4. look alike groups (OH and NH2) should share probability, not fake certainty
"""

import numpy as np
from scipy.ndimage import shift as nd_shift

from afm_pipeline import Candidate, score_stack, posterior, calibrate_T, bootstrap_posterior
from afm_pipeline.simulate import simulate_toy

RNG = np.random.default_rng(7)


def benzene_with_groups(site0_group):
    """Benzene ring, fixed CH3 at site 3, variable group at site 0, H elsewhere."""
    syms, pos = [], []
    for i in range(6):
        a = np.deg2rad(60 * i)
        syms.append("C")
        pos.append([1.4 * np.cos(a), 1.4 * np.sin(a), 0.0])
    groups = {
        "H":   [("H", 2.5, 0.0)],
        "OH":  [("O", 2.8, 0.3), ("H", 3.5, 0.8)],
        "NH2": [("N", 2.8, 0.3), ("H", 3.4, 0.9)],
        "CH3": [("C", 2.9, 0.6), ("H", 3.5, 1.4)],
    }
    chosen = {0: site0_group, 3: "CH3"}
    for i in range(6):
        a = np.deg2rad(60 * i)
        g = chosen.get(i, "H")
        for s, r, z in groups[g]:
            syms.append(s)
            pos.append([r * np.cos(a), r * np.sin(a), z])
    return Candidate(f"site0_{site0_group}", syms, np.array(pos))


NOISE = 3.0  # below about 2 the toy cases have no errors, so T cannot be calibrated


def make_measurement(stack, noise=None, max_shift=3):
    noise = NOISE if noise is None else noise
    dy, dx = RNG.integers(-max_shift, max_shift + 1, size=2)
    shifted = nd_shift(stack, (0, dy, dx), order=1, mode="nearest")
    return shifted + RNG.normal(0, noise * stack.std(), stack.shape).astype(np.float32)


def main():
    global NOISE
    import sys
    if len(sys.argv) > 1:
        NOISE = float(sys.argv[1])
    names = ["H", "OH", "NH2", "CH3"]
    cands = [benzene_with_groups(n) for n in names]
    sims = [simulate_toy(c)[0] for c in cands]

    def scores_for(meas):
        return np.array([score_stack(s, meas) for s in sims])

    cases = []
    for _ in range(40):
        t = int(RNG.integers(len(names)))
        cases.append((scores_for(make_measurement(sims[t])), t))
    acc = np.mean([int(np.argmin(s)) == t for s, t in cases])
    grid = np.logspace(-5, 0, 51)
    T, table = calibrate_T(cases, grid)
    print(f"noise level {NOISE}")
    print(f"top 1 accuracy on 40 synthetic cases: {acc:.2f}")
    print(f"calibrated T: {T:.5f}")
    if T <= grid[0] * 1.01 or T >= grid[-1] * 0.99:
        print("WARNING: T sits at the edge of the search grid, calibration is not trustworthy.")
        print("         The synthetic cases are too easy (no errors) or too hard (no signal).")

    truth = 2  # NH2
    meas = make_measurement(sims[truth])
    s = scores_for(meas)
    p = posterior(s, T)
    mean_p, std_p, first = bootstrap_posterior(scores_for, meas, n=30, T=T, rng=1)
    print()
    print(f"held out case, true site 0 group = {names[truth]}")
    print(f"{'group':6s} {'score':>8s} {'prob':>7s} {'boot mean':>10s} {'boot sd':>8s} {'ranked 1st':>11s}")
    for i, n in enumerate(names):
        print(f"{n:6s} {s[i]:8.4f} {p[i]:7.3f} {mean_p[i]:10.3f} {std_p[i]:8.3f} {first[i]:11.2f}")


if __name__ == "__main__":
    main()
