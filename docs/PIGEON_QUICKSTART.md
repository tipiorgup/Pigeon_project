# Reproduce the measurement preview

Run from the repository root. Start with the [synthetic example](quickstart.md#try-it-without-data) to check the planner without datasets. Use an activated environment with the root requirements. Python 3.12 is the reference interpreter. Dependencies have lower bounds, so record the actual versions for a comparison.

## 1. Locate your authorized data

```bash
export PIGEON_DATA="/absolute/path/to/unpacked-packages"
export EDS_ROOT="$PIGEON_DATA/FusionScope_Hackathon_Brass_Dataset_20261202"
python src/run_afm.py --check --fields brass
python -m jupyter kernelspec list
```

The parent directory contains the unpacked sample packages. Adjust EDS_ROOT until it directly contains `data/Brass`. Use a Python notebook kernel with the same dependencies as the active interpreter. The full five-field tests also require both polymer fields and the wire package.

## 2. Run brass

Choose one route and a fresh output folder. The following raw-data route runs 01 through 03B in an isolated checkpoint, then prepares the AFM field, exports two height grids and executes copies of notebooks 04 and 05. It needs permission to create local symbolic links. The original source notebooks stay unchanged.

```bash
python src/run_brass_preview.py --root "$PIGEON_DATA" --eds-root "$EDS_ROOT" \
  --prepare-eds --historical-offset-um 1.62 -0.23 --out results/brass
```

To reuse a prepared EDS checkpoint, omit `--prepare-eds`. The runner checks for the NPZ and JSON pairs in `$EDS_ROOT/results/{EDS_brass_native,Brass_multimodal_provisional,Brass_registration_03B}`. Optionally add `--afm-field /path/to/previous/brass` for an unchanged saved AFM registration with its parent summary. Use this alternative only with matching exports from the same field.

The second placement is a historical sensitivity hypothesis in assumed micrometres. The audited brass alignment was unverified, so automatic consensus was unavailable. Never apply the offset twice. The runner uses six named source notebooks. The two offset-preview notebooks are retained for comparison and do not need to be executed separately.

Inspect `results/brass/run_manifest.json`, `unified_decision_map_preview.png`, `candidate_match_sensitivity.csv` and the two `plan05/` tables. The combined candidate inventory differs from the five-visit request below.

## 3. Freeze a plan and inspect separate endpoints

```bash
python src/run_request_planner.py --run results/brass --out results/request \
  --request "Find Cu-rich regions with notable surface relief and recommend where to measure roughness" \
  --budget 5 --exploration 2 --reveal
```

The phrase maps to a supported request ID. Ranking uses survey features. The program writes the plan and hash before the optional joint reveal. To inspect EDS without requiring either AFM placement, run the following command.

```bash
python src/report_eds_evidence.py --run results/brass --plan results/request --out results/eds_evidence.csv
```

The report requires a matching plan, ML inputs, brass grid and complete in-bounds disks. It refuses to overwrite an existing CSV. Compare the CSV with `results/request/retrospective_reveal.csv`. The latter requires common coverage and leaves some rows untested. The EDS report reads the native-grid labels stored in the ML archive and uses no AFM mask. It does not refit the chemical model.

## 4. Replay the joint decision and compare policies

```bash
python src/run_adaptive_replay.py --plan results/request --credits 10 --eds-cost 1 --afm-cost 2 --out results/replay
python src/run_replay_viewer.py --plan results/request --replay results/replay --out results/replay.html
python src/run_measurement_benchmark.py --run results/brass --budget 5 --random-repeats 1000 --seed 42 --out results/benchmark
```

Open the HTML locally. The viewer checks the event log against a rerun of the fixed policy. The replay uses the original joint reveal and illustrative credits. Its ordering is fixed and only follow-up is conditional. The separate five-visit benchmark uses common support. It answers a different question from the three-target EDS-only control analysis in the [evidence notes](PIGEON_EVIDENCE.md).

## 5. Optional polymer and wire examples

The material planner expects a separate summary in each field folder. Create these first, with all packages available.

```bash
for field in polymer_fine polymer_broad wire_afm wire_700um_survey
do
  python src/run_afm.py --root "$PIGEON_DATA" --fields "$field" --out "results/transfer_baseline/$field" || break
done
python src/run_material_planner.py --root "$PIGEON_DATA" --baseline results/transfer_baseline --field all --budget 5 --out results/material
```

Check each field's `manifest.json` and `measurement_plan.png` before using its proposals. For the optional local interface, run the next command and visit http://127.0.0.1:8765 on the same machine. Stop with Ctrl+C.

```bash
python src/run_pigeon_assistant.py --root "$PIGEON_DATA" --baseline results/transfer_baseline --brass-run results/brass --out results/assistant_runs
```

## Verification and release

- `python -m pytest -q -m "not data"` runs software tests and notebook contract checks.
- With all five fields available, run `python src/run_afm.py --check` and `python -m pytest -q -ra`. Check the skip count. Five data tests use fast AFM processing, which skips geometry and landmarks.
- Run the full brass command separately to verify notebook execution. Save the run manifest, local environment versions and Git commit together.
- Keep results, local paths, private audit files, raw data, credentials and executed notebooks outside public commits. Review tracked files too. Ignore rules only protect untracked files.
