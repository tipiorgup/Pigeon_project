"""Run the AFM correlative pipeline on one or more fields.

Examples (from the folder that contains run_afm.py):
    python run_afm.py                                  # all fields
    python run_afm.py --fields brass polymer_fine      # some fields
    python run_afm.py --fast                           # skip BSD geometry and landmarks
"""
import argparse
import sys
import traceback
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))   # find the afmflow package next to this script

from afmflow.config import FIELDS
from afmflow.pipeline import run_field

DEFAULT_ROOT = r"C:\Users\gomezf\Downloads\Hackathon 3 - Quantum Design Challenge"

if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", default=DEFAULT_ROOT, help="dataset root folder")
    ap.add_argument("--fields", nargs="*", default=list(FIELDS), choices=list(FIELDS))
    ap.add_argument("--out", default="afm_out_pipeline")
    ap.add_argument("--fast", action="store_true", help="skip the slow BSD-geometry and landmark steps")
    args = ap.parse_args()
    out = Path(args.out); out.mkdir(exist_ok=True)
    rows = []
    for name in args.fields:
        print(f"== {name}", flush=True)
        try:
            rows.append(run_field(name, FIELDS[name], args.root, out, fast=args.fast))
        except Exception as e:
            traceback.print_exc(); rows.append(dict(field=name, error=f"{type(e).__name__}: {e}"))
    summary = pd.DataFrame(rows)
    summary.to_csv(out / "summary_all_fields.csv", index=False)
    print("\n" + summary.T.to_string(header=False))
    print(f"\nsaved: {out.resolve()}")
