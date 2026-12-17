# Team Pigeon — reproducible brass integration preview

```{note}
Historical patch notes. For the current workflow, follow {doc}`PIGEON_QUICKSTART`.
```

This additive patch targets the repository snapshot `315f3f3985b20724e64eb4391c2d89a59bd46b24`. It does not replace existing notebooks, source files, outputs or configuration. It includes no experimental data. It is an exploratory demonstration, not a validated registration or instrument-control tool.

## Install into the existing repository

From the repository root, unzip the patch without overwriting existing files:

```bash
unzip -n "$HOME/Downloads/Team_Pigeon_Brass_Reproducibility_Patch.zip" -d .
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m pytest -q -m "not data"
```

The runner uses the repository's existing dependencies and Jupyter/nbconvert installation. If your installation lacks nbconvert, use `python -m pip install nbconvert ipykernel`.

## Reproduce the completed brass demonstration (recommended)

Set paths to the locally extracted data, not to the Git repo.

```bash
export PIGEON_DATA="$(cd '../Hackathon 3 - Quantum Design Challenge' && pwd)"
export EDS_ROOT="$PIGEON_DATA/FusionScope_Hackathon_Brass_Dataset_20261202"

python src/run_brass_preview.py \
  --root "$PIGEON_DATA" \
  --eds-root "$EDS_ROOT" \
  --afm-field afm_out_pipeline/brass \
  --out results/brass_preview_01
```

Here, `--afm-field` reuses the already generated AFM results and their parent summary. Omit it to reconstruct AFM directly from the raw datasets. A missing EDS checkpoint causes a clear error; the required checkpoint is the 02, 03 and 03B NPZ/JSON result pairs (not notebook outputs embedded in IPYNB files).

The output directory must be new; choose a different name for every repetition. No baseline EDS result directory or original notebook is overwritten. The pipeline builds the AFM-on-EDS exports for both registration variants, generates and executes isolated 04 and 05 notebook copies, verifies their AFM preview status, matches the two candidate sets, renders a combined map, compares pre-existing recommendation positions if available, and writes a run manifest.

## Fresh data mode (optional)

On macOS/Linux, use the same command with `--prepare-eds` and omit `--afm-field` to run all stages from raw data:

```bash
python src/run_brass_preview.py \
  --root "$PIGEON_DATA" \
  --eds-root "$EDS_ROOT" \
  --prepare-eds \
  --out results/brass_preview_fresh_01
```

This stages a **new** EDS checkpoint inside the new run using a directory symlink to the original data. It runs notebooks 01, 02, 03, 03B in sequence using their existing provisional/default assumptions; there are no independently validated landmarks or approval overrides. It never writes to the original EDS results directory. This optional mode was source-contract checked, not executed on raw data in the patch authoring environment. Windows directory symlinks may require developer mode or local permissions. Checkpoint reuse requires no symlink.

## Expected outputs

- `afm_on_eds_saved/` and `afm_on_eds_offset/`: both registration variants, heights in µm and explicit valid-cell masks.
- `notebooks/`: executed isolated notebooks; the originals are unchanged.
- `ml04/`: existing survey model and exploratory AFM evidence; AFM is not a training predictor.
- `plan05/`: EDS-informed and survey-only plans; all AFM measures remain recommendations until validated.
- `unified_candidates_preview.csv`: one record per existing pipeline candidate, plus unmatched EDS recommendations; scores remain separate.
- `candidate_match_sensitivity.csv`: matching radius, distances and associations under both variants.
- `baseline_comparison.csv`: ROI positions compared with pre-existing notebook 05 CSVs if present.
- `unified_decision_map_preview.png`: SEM, EDS and AFM panels, with a legend outside the microscopy images and blank AFM coverage marked grey.
- `run_manifest.json`: settings, counts, versions and SHA-256 fingerprints of checkpoint inputs / code / generated run files. It is written only on successful completion. It is not a complete fingerprint of all original experimental acquisition files or a guarantee of byte-identical results across hardware.

## Prior successful local checkpoint

The initial manual run reported these numbers; expect them only when reusing the same inputs/settings:

| Metric | Value |
|---|---:|
| Original AFM pipeline candidates | 38 |
| AFM cells on EDS grid, saved registration | 2,208 |
| AFM cells on EDS grid, proposed AFM offset | 2,115 |
| Common cells | 1,974 |
| Median absolute height difference, common coverage | 3.984 nm |
| EDS-informed recommendations | 5 |
| Survey recommendations | 5 |
| Unified candidate records | 42 |
| Unique match under both alignment variants | 1 |
| Possible registration-dependent overlap | 1 |

The model is deliberately unchanged by AFM preview evidence, so the existing and preview ROI positions should match when the same checkpoints and model environment are used.

## Scientific safeguards

- The EDS stage scale of 1.0 is an assumption (µm); coordinate frame, orientation and independent registration remain unverified.
- OFFSET is applied only to the AFM-on-EDS preview and AFM-origin candidate position sensitivity. BSD-origin positions and original AFM decision classifications remain at the saved registration; they are not recalculated.
- The AFM/EDS bridge does not add chemical spatial resolution.
- GMM signal groups are not calibrated concentrations or verified chemical phases.
- The EDS score is not a calibrated probability or comparable with the AFM pipeline confidence. No unified numerical confidence is invented.
- Candidate associations are merged only when a unique one-to-one radius match holds for both alignment variants. Possible overlaps are retained as separate records, not asserted to be distinct features.
- The survey-only replay remains retrospective, same specimen, not proof of improved acquisition efficiency.

The package contains no raw acquisition files, and no experimental data should be pushed publicly without authorization. The run output directory resides under the existing ignored `results/` convention. Share this patch or commit only the reviewed new source files, tests and documentation; keep generated notebooks and experimental outputs private unless authorized.

## Validation

Five new no-data tests passed on the authoring machine, including the notebook source contracts, one-to-one matching, offset-only ambiguity, and synthetic PNG rendering. The earlier 26 existing tests passed on Harijyoti's Mac before this patch. The full packaged experimental run still needs local verification; authoring environment did not contain the raw dataset or Jupyter runtime.

## Local verification — 16 December 2026

- Python 3.12.16 on macOS ARM64.
- 31 automated unit tests passed.
- Checkpoint execution completed in 10.68 seconds.
- Fresh raw-data execution completed in 38.89 seconds.
- Both runs reproduced 42 unified candidate records.
- All four candidate and recommendation tables matched
  within numerical tolerances.
- Scientific registration remains provisional.
