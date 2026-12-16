# Pipeline

Two complementary pipelines, joined by a coordinate bridge in a common SEM-µm frame.

```
              ┌────────────────────── AFM pipeline (src/afmflow) ──────────────────────┐
 SE / BSD ──► │ level AFM → noise → register to SEM grid → registration check →       │──► decision_table.csv
 AFM        ─►│ features → BSD-quadrant height model → decision (shape/composition/…) │    REPORT.md, figures
              └───────────────────────────────┬────────────────────────────────────────┘
                                              │ export_afm_to_eds.py  (AFM height → native EDS cells)
              ┌───────────────────────────────▼──── EDS pipeline (EDS/ notebooks) ─────┐
 EDS cube ──► │ 01 explore → 02 Kα maps + GMM phases → 03/03B registration →           │──► measurement plan
              │ 04 spatially validated ML → 05 intelligent measurement planning        │
              └────────────────────────────────────────────────────────────────────────┘
```

## Challenge tasks

::::{tab-set}

:::{tab-item} 1 · Explain the contrast
Each candidate is scored on **AFM relief** (in units of measured noise σ), **BSD composition z** and **EDS Zn-fraction z**,
and labelled *shape*, *composition*, *mixed* or *flat/hidden*. EDS adds background-subtracted Kα maps, Cu ratio,
GMM phase segmentation and a low-yield mask.

Code: `afmflow/core.py` (`DECISION`), `EDS/02`
:::

:::{tab-item} 2 · Surface from BSD
Four-quadrant BSD differences → slopes → Frankot–Chellappa integration → height, validated against AFM on
**spatially held-out folds** (brass r = 0.54 / 0.72).

Code: `afmflow/core.py` (`bsd_geometry`)
:::

:::{tab-item} 3 · Recommend measurements
Ranked candidates with `next_measurement`, confidence and supporting channels, plus EDS-informed and
survey-only measurement plans.

Output: `decision_table.csv`, `EDS/05`
:::

:::{tab-item} 4 · Transfer
The same AFM pipeline runs unchanged on brass, polymer (fine & broad), the Nb₃Sn wire AFM field and a 700 µm survey.

Output: `AFM_test/afm_out_pipeline/`
:::

:::{tab-item} Uncertainty
Independent registration check (**verified / OFFSET / UNVERIFIED** flags), stability across parameter and registration
variants, spatial cross-validation and acceptance gates.
:::
::::

## Components

| Component | Path |
|---|---|
| AFM correlative pipeline (package) | `src/afmflow/` |
| AFM command-line runner | `src/run_afm.py` |
| EDS analysis & planning notebooks | `EDS/01 … 05` |
| AFM → EDS bridge | `src/afmflow/eds_bridge.py`, `src/export_afm_to_eds.py` |
| Automated tests | `tests/test_afmflow.py` |
| Committed results (all fields) | `AFM_test/afm_out_pipeline/` |

## Deliverables

| Deliverable | Location |
|---|---|
| ✅ Reusable AFM correlative pipeline (5 fields, CLI, report) | `src/afmflow/`, `src/run_afm.py` |
| ✅ AFM results and run report for all fields | `AFM_test/afm_out_pipeline/` |
| ✅ EDS analysis, phase segmentation, registration, ML, planning (brass) | `EDS/01–05` |
| ✅ AFM → EDS coordinate bridge, with tests | `src/afmflow/eds_bridge.py` |
| ✅ Portable setup: `PIGEON_DATA`, preflight check, exit codes | `src/run_afm.py` |
| ✅ Automated unit tests | `tests/test_afmflow.py` |
