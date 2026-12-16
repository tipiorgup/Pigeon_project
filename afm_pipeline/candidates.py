"""Candidate molecule container and plain xyz file reading and writing."""

from dataclasses import dataclass
import numpy as np


@dataclass
class Candidate:
    name: str
    symbols: list
    xyz: np.ndarray  # shape (N, 3), Angstrom

    def __post_init__(self):
        self.xyz = np.asarray(self.xyz, dtype=float).reshape(-1, 3)
        if len(self.symbols) != len(self.xyz):
            raise ValueError("symbols and xyz must have the same length")

    def formula(self):
        counts = {}
        for s in self.symbols:
            counts[s] = counts.get(s, 0) + 1
        order = sorted(counts, key=lambda s: (s != "C", s != "H", s))
        return "".join(f"{s}{counts[s] if counts[s] > 1 else ''}" for s in order)


def save_xyz(cand, path):
    with open(path, "w") as f:
        f.write(f"{len(cand.symbols)}\n{cand.name}\n")
        for s, (x, y, z) in zip(cand.symbols, cand.xyz):
            f.write(f"{s} {x:.5f} {y:.5f} {z:.5f}\n")


def load_xyz(path):
    with open(path) as f:
        lines = f.read().splitlines()
    n = int(lines[0])
    name = lines[1].strip() or path
    symbols, coords = [], []
    for line in lines[2:2 + n]:
        parts = line.split()
        symbols.append(parts[0])
        coords.append([float(v) for v in parts[1:4]])
    return Candidate(name, symbols, np.array(coords))
