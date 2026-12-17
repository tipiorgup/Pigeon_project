<!-- Pigeon submission guide, 2026-12-17 -->
# Team Pigeon · Find It, Measure It

**Where should a microscopist measure next?** This Quantum Design FusionScope prototype uses SEM and backscatter surveys to propose regions of interest (ROIs). It saves the selection before revealing available EDS chemistry and AFM height evidence. A human decides whether to remeasure, check alignment or stop. No stage commands are issued.

**[Reproduce the workflow and interpret the outputs](docs/PIGEON_QUICKSTART.md)** · **[Evidence and limits](docs/PIGEON_EVIDENCE.md)**

## Try it without microscope data

From the repository root, use Python 3.12 and a dedicated environment. On macOS or Linux run the following commands.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python examples/synthetic_demo.py
python -m pytest -q -m "not data"
```

The example creates artificial arrays in memory. Look for an ROI where the EDS criterion is met but the joint replay is `UNTESTED`. Missing AFM coverage leaves the height question open. A different ROI shows how the relief decision changes between two height scenarios.

## What happened on brass?

For a request to find higher relative copper signal and notable relief, the planner proposed **three targets and two diagnostic regions**. All three targets met the EDS signal criterion. A chemistry-only strategy also reached three out of three. Two targets lacked adequate common AFM coverage. The third crossed the height screen only under a hypothetical alignment. **No target met the joint criterion under both placements.**

The measurements come from one previously inspected specimen. Registration and EDS stage units remain unverified. BSD contrast and coarse AFM height range cannot establish roughness. The experiment has yet to demonstrate savings in microscope time or dose.

## Where to start

| Question | Entry point |
| --- | --- |
| How are channels aligned and checked? | `src/run_afm.py` and `src/afmflow/` |
| How do I reproduce the brass integration? | `src/run_brass_preview.py` and the six main notebooks in `EDS/` |
| Which sites would the survey choose? | `src/run_request_planner.py` |
| Can I check EDS without AFM? | `src/report_eds_evidence.py` |
| How do I compare policies or replay decisions? | `src/run_measurement_benchmark.py`, `src/run_adaptive_replay.py` and `src/run_replay_viewer.py` |
| How are other materials handled? | `src/run_material_planner.py` uses field-specific channel rules |

The source package excludes experimental data and generated runs. Use authorized local copies. The linked quickstart describes the current offset safeguard and takes precedence over earlier preview instructions.

---

<img src="pigeon.png" width="220">

[![Documentation](https://readthedocs.org/projects/pigeon-correlative-microscopy/badge/?version=latest)](https://pigeon-correlative-microscopy.readthedocs.io/en/latest/)

## Pigeon — AI-guided correlative microscopy (FusionScope SEM · BSD · EDS · AFM)

Team Pigeon · Machine Learning for Microscopy Hackathon 3 · Challenge: **"Find It, Measure It"** (Quantum Design, FusionScope)

> **Goal:** use fast electron-microscopy signals (SE, BSD, EDS) to find relevant features, explain their contrast
> (composition vs. surface relief), and recommend where a detailed AFM or EDS measurement is most valuable —
> reporting the evidence and the uncertainty behind every recommendation. Data taken form [Hackathon 3 - Quantum Design Challenge](https://www.dropbox.com/scl/fo/6orwbrak4x9rzu7ra9oow/AO_6vu6x-vV7Pq35u73GOyw?rlkey=rp8pf744c1x9i0fmv44z8eymk&st=3j72kxb2&e=2&dl=0)

---

## 1. What we built

Two complementary pipelines, joined by a coordinate bridge:

```
              ┌────────────────────── AFM pipeline (src/afmflow) ──────────────────────┐
 SE / BSD ──► │ level AFM → noise → register to SEM grid → registration check →       │──► decision_table.csv
 AFM        ─►│ features → BSD-quadrant height model → decision (shape/composition/…) │    REPORT.md, figures
              └───────────────────────────────┬────────────────────────────────────────┘
                                              │ export_afm_to_eds.py  (AFM height → native EDS cells)
              ┌───────────────────────────────▼──── EDS pipeline (EDS/ notebooks) ─────┐
 EDS cube ──► │ 01 explore → 02 Kα maps + GMM phases → 03/03B registration →           │──► measurement plan
              │ 04 spatially validated ML → 05 intelligent measurement planning        │    (EDS-informed + survey)
              └────────────────────────────────────────────────────────────────────────┘
```

| Component | Path |
|---|---|
| AFM correlative pipeline (package) | `src/afmflow/` (`config`, `io`, `core`, `pipeline`, `report`) | 
| AFM command-line runner | `src/run_afm.py` |
| EDS analysis & planning notebooks | `EDS/01 … 05` (+ `EDS/README.md`) | 
| AFM → EDS bridge | `src/afmflow/eds_bridge.py`, `src/export_afm_to_eds.py` | 
| Tests | `tests/test_afmflow.py` | 
| Prototype notebook (brass) | `AFM_test/afm_brass_v2.ipynb` | 
| Committed AFM results (all fields) | `AFM_test/afm_out_pipeline/` | 

---

## 2. How it maps to the challenge

| Challenge task | What we do | Where | Status |
|---|---|---|---|
| **1 · Explain the contrast** | Per candidate: AFM relief (σ above measured noise) vs. BSD composition z vs. EDS Zn-fraction z → *shape / composition / mixed / flat or hidden*; EDS background-subtracted Kα maps, Cu ratio, GMM phase segmentation, low-yield mask | `afmflow/core.py` (`DECISION`), `EDS/02` | Done |
| **2 · Predict surface geometry from BSD** | 4-quadrant BSD → height model, spatially held-out validation against AFM | `afmflow/core.py` (`bsd_geometry`) | Done |
| **3 · Find features & recommend measurements** | Ranked candidates with `next_measurement`, confidence, supporting channels; EDS-informed and survey-only plans | `decision_table.csv`, `EDS/05` | Done |
| **4 · Transfer across samples** | Same AFM pipeline on brass, polymer (fine/broad), wire (AFM field + 700 µm survey) | `AFM_test/afm_out_pipeline/` | Done |
| **Uncertainty & evidence** | Independent registration check (OFFSET / UNVERIFIED flags), stability over parameter runs, spatial CV, acceptance gates | `REPORT.md`, `EDS/03–05` | Done |

---


## 3. Setup

```bash
git clone https://github.com/tipiorgup/Pigeon_project && cd Pigeon_project
python -m venv .venv && source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

Point the code at the dataset (folder containing the unzipped FusionScope packages; any nesting works —
sample folders such as `.../data/Brass` are located automatically):

```bash
export PIGEON_DATA="/path/to/datasets"                   # PowerShell: $env:PIGEON_DATA="C:\path\to\datasets"
```

The dataset itself is **not** in the repo (internal review package).

## 4. Run

**AFM pipeline**
```bash
python src/run_afm.py --check                            # verify every field's data is found
python src/run_afm.py --fields brass --fast              # quick run
python src/run_afm.py --out afm_out_pipeline             # all fields → REPORT.md, summary_all_fields.csv
```
Exit code 0 = all fields ran, 1 = a field failed (see `<out>/<field>/error.log`), 2 = data not found.

**EDS notebooks (brass)** — run in order from `EDS/`: `01 → 02 → 03 → 03B → 04 → 05` (see `EDS/README.md`).

**Join AFM and EDS** — after 03B, before 04:
```bash
python src/export_afm_to_eds.py \
  --afm-field afm_out_pipeline/brass \
  --eds-03b  <eds_root>/results/Brass_registration_03B/multimodal_features_03B.npz \
  --team-dir <eds_root>/results/Brass_team_inputs        # optional: --apply-check-offset
```
Notebook 04 should then report `AFM evidence: … covered cells: N` (N > 0), and notebook 05 adds measured AFM height to every recommendation.

**Tests**
```bash
pytest -q                 # unit tests, no data needed
pytest -q -m data         # every field on the real data (needs PIGEON_DATA)
```

---

## 5. Deliverables

| # | Deliverable | Location | Status |
|---|---|---|---|
| D1 | Reusable AFM correlative pipeline (5 fields, CLI, report) | `src/afmflow/`, `src/run_afm.py` | Done |
| D2 | AFM results + run report for all fields | `AFM_test/afm_out_pipeline/` | Done |
| D3 | EDS analysis, phase segmentation, registration, ML, planning | `EDS/01–05` | Done |
| D4 | AFM → EDS coordinate bridge (notebook-04 contract) | `src/afmflow/eds_bridge.py`, `src/export_afm_to_eds.py` | Done |
| D5 | Portable setup: `PIGEON_DATA`/`--root`, preflight, exit codes, `requirements.txt`, `.gitignore` | repo root, `src/run_afm.py` | Done |
| D6 | Automated tests | `tests/test_afmflow.py` | Done |

## 6. Repository layout

```
.gitignore  requirements.txt  pytest.ini  README.md  Challenge_Summary.md
src/
  run_afm.py              AFM pipeline CLI
  export_afm_to_eds.py    AFM → EDS bridge CLI
  afmflow/                config · io · core · pipeline · report · eds_bridge
EDS/                      01–05 notebooks, README, requirements
AFM_test/
  afm_brass_v2.ipynb      original brass prototype
  afm_out_pipeline/       committed AFM results (all fields)
tests/test_afmflow.py
```

## 7. Data & limitations

Data: FusionScope hackathon packages (brass, PS/LDPE polymer, Nb₃Sn wire) — SE, BSD (incl. experimental quadrants),
EDS maps/spectral cubes, AFM topography, JSON sidecars. Challenge brief: `Challenge_Summary.md`.
Registration is provisional and not metrology-certified; EDS values are recorded signal, not concentrations;
BSD and FIRE channels are experimental/uncalibrated. Every result above carries its registration flag and evidence.



