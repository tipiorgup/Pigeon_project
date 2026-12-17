# Results

All numbers come from the committed run in `AFM_test/afm_out_pipeline/` (see its `REPORT.md`).

```{admonition} New to these figures?
:class: tip
Start with {doc}`reading_the_plots`: a plain-language, step-by-step explanation of every plot (01–09), what it shows,
how to read it, and what it cannot tell you. It uses the same brass figures shown below.
```

## Key numbers

| | brass | polymer_fine | polymer_broad | wire_afm | wire survey |
|---|---|---|---|---|---|
| AFM field (µm) | 24.0 | 22.0 | 22.0 | 19.7 | – |
| Noise (nm) | 5.24 | 3.98 | 2.83 | 1.51 | – |
| AFM features | 23 | 33 | 28 | 26 | – |
| Candidates | 38 | 76 | 41 | 51 | 22 |
| Stable / uncertain | 18 / 12 | 40 / 5 | 24 / 5 | 50 / 0 | 22 / 0 |
| Top feature | pit −486 nm, 2.8 µm | bump 127 nm, 0.6 µm | bump 195 nm, 1.4 µm | pit −246 nm, 0.6 µm | – |
| BSD → height held-out r | 0.54 / 0.72 | 0.50 / 0.15 | – | – | – |
| Registration flag | OFFSET 1.6 µm | OFFSET 4.8 µm (applied in this older run) | UNVERIFIED | OFFSET 1.5 µm | – |

```{admonition} Reading the registration flags
:class: tip
**CONSISTENT**: at least two detector families agree with each other and with the saved position (within 1 µm).
**OFFSET**: the families agree on a clearly shifted position; the shift is proposed for human review, not applied.
**UNVERIFIED**: no clear match, a single detector family, or candidates straddling the threshold, so combined
AFM + SEM results for that field are reported but not trusted. **CONFLICT**: channels disagree by more than 1 µm.
None of these flags is an independent metrological validation.
AFM-only results (noise, features, profiles) do not depend on registration.
```

## Brass (Cu–Zn), the showcase field

Every run produces the same nine figures, numbered 01–09. Each tab links to its plain-language explanation in
{doc}`reading_the_plots`.

::::{tab-set}
:::{tab-item} 01 Levelling
```{figure} ../Figures/01_level.png
:width: 100%

Raw AFM height, fitted tilt, and the levelled surface used by every later step.
```

[How to read plot 01](reading_the_plots.md#01--levelling-what-does-the-surface-look-like-once-the-tilt-is-removed)
:::
:::{tab-item} 02 Feature maps
```{figure} ../Figures/02_feature_maps.png
:width: 100%

Height, gradient, local standard deviation and entropy of the levelled scan.
```

[How to read plot 02](reading_the_plots.md#02--feature-maps-where-is-the-surface-doing-something-interesting)
:::
:::{tab-item} 03 Alignment
```{figure} ../Figures/03_alignment.png
:width: 100%

AFM placed onto the SEM image (provisional registration).
```

[How to read plot 03](reading_the_plots.md#03--alignment-where-does-the-afm-scan-sit-on-the-sem-image)
:::
:::{tab-item} 04 AFM vs reference
```{figure} ../Figures/04_afm_minus_reference.png
:width: 100%

AFM relief, BSD-derived relief and their difference.
```

[How to read plot 04](reading_the_plots.md#04--afm-vs-reference-height-do-two-height-measurements-agree-and-where-dont-they)
:::
:::{tab-item} 05 Decision map
```{figure} ../Figures/05_decision_map.png
:width: 100%

Each candidate labelled shape / composition / mixed / flat, with its recommended next measurement.
```

[How to read plot 05](reading_the_plots.md#05--decision-map-what-is-each-feature-and-what-should-i-measure-next-main-output)
:::
:::{tab-item} 06 Information tiles
```{figure} ../Figures/06_entropy_tiles.png
:width: 100%

Information above the noise floor per tile: where a finer scan adds most.
```

[How to read plot 06](reading_the_plots.md#06--information-tiles-where-would-a-finer-afm-scan-add-the-most)
:::
:::{tab-item} 07 BSD to height
```{figure} ../Figures/07_bsd_geometry.png
:width: 100%

Height predicted from the four BSD quadrants vs. AFM (held-out r = 0.54 / 0.72).
```

[How to read plot 07](reading_the_plots.md#07--height-from-the-four-bsd-quadrants-task-2-can-the-fast-detector-predict-the-slow-measurement)
:::
:::{tab-item} 08 Top-feature profile
```{figure} ../Figures/08_top_feature_profile.png
:width: 100%

Profile of the inclusion pit: 486 nm deep, 2.8 µm wide.
```

[How to read plot 08](reading_the_plots.md#08--top-feature-profile-how-big-is-the-main-feature-in-numbers)
:::
:::{tab-item} 09 Registration landmarks
```{figure} ../Figures/09_registration_landmarks.png
:width: 100%

Residual shift of 12 landmarks under each AFM placement.
```

[How to read plot 09](reading_the_plots.md#09--registration-landmarks-how-far-off-might-the-afm-placement-be)
:::
::::

## Brass measurement planning

The request *find higher relative copper signal with notable relief* produced three targets and two diagnostic ROIs.
All three targets met the EDS criterion, but no target met the joint EDS + AFM criterion under both AFM placements
(see {doc}`PIGEON_EVIDENCE`).

```{figure} ../Figures/request_plan.png
:width: 100%
:alt: Frozen request plan: targets 1–3 (cyan) and exploration ROIs 4–5 (orange) on the EDS grid

Frozen request plan: targets 1–3 (cyan) and exploration ROIs 4–5 (orange) on the EDS grid.
```

```{figure} ../Figures/unified_decision_map_preview.png
:width: 100%
:alt: Unified brass decision map: AFM pipeline candidates and EDS recommendation ROIs E1–E5 on SEM, EDS and AFM

Unified brass decision map: AFM pipeline candidates and EDS recommendation ROIs E1–E5 on SEM, EDS and AFM.
```

```{figure} ../Figures/measurement_efficiency_preview.png
:width: 100%
:alt: Budget-matched benchmark of joint target hits under each AFM placement and under both

Budget-matched benchmark of joint target hits under each AFM placement and under both.
```

## Transfer to other samples

::::{grid} 1 1 2 2
:gutter: 3
:::{grid-item-card} PS/LDPE polymer (fine)
```{figure} ../AFM_test/afm_out_pipeline/polymer_fine/05_decision_map.png
:width: 100%

76 candidates, 40 stable.
```

:::
:::{grid-item-card} PS/LDPE polymer (broad)
```{figure} ../AFM_test/afm_out_pipeline/polymer_broad/05_decision_map.png
:width: 100%

41 candidates, mostly shape contrast.
```

:::
:::{grid-item-card} Nb₃Sn wire (AFM field)
```{figure} ../AFM_test/afm_out_pipeline/wire_afm/05_decision_map.png
:width: 100%

AFM placed by matching against the EDS Nb map.
```

:::
:::{grid-item-card} Nb₃Sn wire (AFM features)
```{figure} ../AFM_test/afm_out_pipeline/wire_afm/02_feature_maps.png
:width: 100%

1.5 nm noise floor from a repeat scan.
```

:::
::::

```{toctree}
:hidden:

reading_the_plots
```
