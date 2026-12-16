# Quickstart

## Install

```bash
git clone https://github.com/tipiorgup/Pigeon_project && cd Pigeon_project
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## Point at the data

```bash
export PIGEON_DATA="/path/to/datasets"   # PowerShell: $env:PIGEON_DATA="C:\path\to\datasets"
```

Any unzip layout works: sample folders are found automatically. The dataset itself is not in the repo.

## Run

```bash
python src/run_afm.py --check                 # verify every field's data is found
python src/run_afm.py --fields brass --fast   # quick run
python src/run_afm.py --out afm_out_pipeline  # all fields → REPORT.md + figures
```

Exit code **0** means all fields ran, **1** means a field failed (see `<out>/<field>/error.log`), **2** means the data was not found.

**EDS notebooks (brass):** run in order from `EDS/`: `01 → 02 → 03 → 03B → 04 → 05`.

**Join AFM and EDS** (after 03B, before 04):

```bash
python src/export_afm_to_eds.py \
  --afm-field afm_out_pipeline/brass \
  --eds-03b  <eds_root>/results/Brass_registration_03B/multimodal_features_03B.npz \
  --team-dir <eds_root>/results/Brass_team_inputs
```

## Test

```bash
pytest -q            # unit tests, no data needed
pytest -q -m data    # every field on the real data
```
