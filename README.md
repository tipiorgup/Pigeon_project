# Pigeon — AI-guided correlative microscopy (FusionScope SEM · BSD · EDS · AFM)

Team Pigeon · Machine Learning for Microscopy Hackathon 3 · Challenge: **"Find It, Measure It"** (Quantum Design, FusionScope)

> **Goal:** use fast electron-microscopy signals (SE, BSD, EDS) to find relevant features, explain their contrast
> (composition vs. surface relief), and recommend where a detailed AFM or EDS measurement is most valuable —
> reporting the evidence and the uncertainty behind every recommendation.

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

| Component | Path | Owner |
|---|---|---|
| AFM correlative pipeline (package) | `src/afmflow/` (`config`, `io`, `core`, `pipeline`, `report`) | tipiorgup |
| AFM command-line runner | `src/run_afm.py` | tipiorgup |
| EDS analysis & planning notebooks | `EDS/01 … 05` (+ `EDS/README.md`) | Harijyoti Mandal |
| AFM → EDS bridge | `src/afmflow/eds_bridge.py`, `src/export_afm_to_eds.py` | team |
| Tests | `tests/test_afmflow.py` | team |
| Prototype notebook (brass) | `AFM_test/afm_brass_v2.ipynb` | tipiorgup |
| Committed AFM results (all fields) | `AFM_test/afm_out_pipeline/` | tipiorgup |

---

## 2. How it maps to the challenge

| Challenge task | What we do | Where | Status |
|---|---|---|---|
| **1 · Explain the contrast** | Per candidate: AFM relief (σ above measured noise) vs. BSD composition z vs. EDS Zn-fraction z → *shape / composition / mixed / flat or hidden*; EDS background-subtracted Kα maps, Cu ratio, GMM phase segmentation, low-yield mask | `afmflow/core.py` (`DECISION`), `EDS/02` | ✅ brass · ⚠️ AFM & EDS labels not yet merged |
| **2 · Predict surface geometry from BSD** | 4-quadrant BSD → height model, spatially held-out validation against AFM | `afmflow/core.py` (`bsd_geometry`) | ✅ brass · ⚠️ polymer weak |
| **3 · Find features & recommend measurements** | Ranked candidates with `next_measurement`, confidence, supporting channels; EDS-informed and survey-only plans | `decision_table.csv`, `EDS/05` | ⚠️ two plans, merge pending |
| **4 · Transfer across samples** | Same AFM pipeline on brass, polymer (fine/broad), wire (AFM field + 700 µm survey) | `AFM_test/afm_out_pipeline/` | ⚠️ AFM all fields · EDS brass only |
| **Uncertainty & evidence** | Independent registration check (OFFSET / UNVERIFIED flags), stability over parameter runs, spatial CV, acceptance gates | `REPORT.md`, `EDS/03–05` | ✅ |

---

## 3. Results so far (AFM pipeline, `AFM_test/afm_out_pipeline/REPORT.md`)

| | brass | polymer_fine | polymer_broad | wire_afm | wire_700um_survey |
|---|---|---|---|---|---|
| AFM field / pixel | 24.0 µm / 48 nm | 22.0 µm / 44 nm | 22.0 µm / 44 nm | 19.7 µm / 39 nm | – (no AFM) |
| Noise (method) | 5.2 nm (trace-retrace) | 4.0 nm | 2.8 nm | 1.5 nm (repeat scan) | – |
| Registration | package transform | stage + check offset (applied) | stage | matched to EDS Nb/Cu | – |
| Registration check | **OFFSET** 1.6 µm (reported) | **OFFSET** 4.8 µm (applied) | **UNVERIFIED** | **OFFSET** 1.5 µm | – |
| AFM vs height reference r / RMSE | 0.50 / 42 nm | 0.51 / 11 nm | 0.63 / 116 nm | – | – |
| BSD-quadrant height, held-out r | **0.54 / 0.72** | 0.50 / 0.15 | −0.04 / −0.11 | – | – |
| Candidates (stable / uncertain) | 38 (18 / 12) | 76 (40 / 5) | 41 (24 / 5) | 51 (50 / 0) | 22 |
| Top feature | pit −486 nm, 2.8 µm (the inclusion) | bump 127 nm | bump 195 nm | pit −246 nm | – |

**Headline (brass):** the top-ranked candidate at (528.1, −259.7) µm is the known inclusion — AFM relief 395 nm
(75 σ), BSD composition z −48.7, EDS Zn-fraction z −1.8 → classified **mixed** (relief *and* composition);
recommended follow-up: *finer AFM + slower EDS*, confidence 1.0.

Honest caveats:
- `polymer_broad`: no SEM-side channel matches the AFM → any AFM-vs-SEM/EDS conclusion is untrusted there.
- `wire_700um_survey`: 100 % "not enough data" — detection thresholds still need tuning for this scale.
- Wire: the AFM file labelled 60 µm is actually a ~20 µm scan (placed by EDS matching, NCC ≈ 0.67); SE↔EDS alignment unverified.
- EDS maps are recorded signal, not calibrated concentrations; polymer FIRE maps are uncalibrated (dataset limits).

EDS notebooks (brass): Kα background-subtracted maps, GMM phase segmentation, landmark-based EDS↔SEM registration
(03B), spatially separated ML validation (04), EDS-informed and survey-only measurement plans (05).
*Executed outputs are not committed — run the notebooks to reproduce.*

---

## 4. Setup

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

## 5. Run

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

## 6. Deliverables

| # | Deliverable | Location | Status |
|---|---|---|---|
| D1 | Reusable AFM correlative pipeline (5 fields, CLI, report) | `src/afmflow/`, `src/run_afm.py` | ✅ |
| D2 | AFM results + run report for all fields | `AFM_test/afm_out_pipeline/` | ✅ |
| D3 | EDS analysis, phase segmentation, registration, ML, planning | `EDS/01–05` | ✅ brass (outputs not committed) |
| D4 | AFM → EDS coordinate bridge (notebook-04 contract) | `src/afmflow/eds_bridge.py`, `src/export_afm_to_eds.py` | ✅ code + tests · ⏳ real-data run |
| D5 | Portable setup: `PIGEON_DATA`/`--root`, preflight, exit codes, `requirements.txt`, `.gitignore` | repo root, `src/run_afm.py` | ✅ |
| D6 | Automated tests | `tests/test_afmflow.py` | ✅ unit · ⏳ data run |
| D7 | Combined final plan (AFM + EDS) + overlay figure | `final_plan_brass.csv` | ⏳ |
| D8 | Request-driven query ("Cu-rich + relief → roughness") | planning stage | ⏳ |
| D9 | Transfer: EDS on polymer, tuned wire-survey thresholds | `config.py`, EDS notebooks | ⏳ |
| D10 | Demo slides / screenshots | `docs/` | ⏳ |

## 7. Roadmap (next steps)

1. Run the bridge on real data; confirm the brass inclusion lands at the same SEM-µm position in AFM and EDS (units/orientation check); decide on the 1.6 µm brass offset.
2. Merge AFM decision table and EDS plan into one ranked table in SEM µm + one overlay figure (D7).
3. Add request presets for Task 3 (D8).
4. Extend EDS to polymer_fine; tune `wire_700um_survey` thresholds (D9).
5. Commit executed notebook outputs / curated figures for the demo; trim large committed arrays.

## 8. Repository layout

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

## 9. Data & limitations

Data: FusionScope hackathon packages (brass, PS/LDPE polymer, Nb₃Sn wire) — SE, BSD (incl. experimental quadrants),
EDS maps/spectral cubes, AFM topography, JSON sidecars. Challenge brief: `Challenge_Summary.md`.
Registration is provisional and not metrology-certified; EDS values are recorded signal, not concentrations;
BSD and FIRE channels are experimental/uncalibrated. Every result above carries its registration flag and evidence.

## Team

- **tipiorgup** — AFM pipeline (`afmflow`), registration checks, BSD geometry, integration
- **Harijyoti Mandal** — EDS analysis, correlative ML, intelligent measurement planning
