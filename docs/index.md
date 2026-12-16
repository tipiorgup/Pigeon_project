---
sd_hide_title: true
---
# Pigeon

```{image} ../pigeon.png
:width: 180px
:align: center
```

<h1 style="text-align:center;margin-bottom:0">Pigeon</h1>
<p style="text-align:center;font-size:1.2em;opacity:.8">AI-guided correlative microscopy · FusionScope SEM · BSD · EDS · AFM</p>
<p style="text-align:center"><em>Team Pigeon · Machine Learning for Microscopy Hackathon 3 · Challenge “Find It, Measure It” (Quantum Design)</em></p>

Fast electron-microscopy signals (SE, BSD, EDS) are used to **find** relevant features, **explain** their contrast
(composition vs. surface relief) and **recommend** where a detailed AFM or EDS measurement is most valuable —
with the evidence and uncertainty behind every recommendation.

## Highlights

::::{grid} 2 2 4 4
:gutter: 2

:::{grid-item-card} 5 fields
:text-align: center
Brass, polymer (fine/broad), Nb₃Sn wire + 700 µm survey, one pipeline
:::
:::{grid-item-card} 1.5–5.2 nm
:text-align: center
Measured AFM noise floor; every decision expressed in σ
:::
:::{grid-item-card} r = 0.72
:text-align: center
Held-out BSD-quadrant → height prediction on brass
:::
:::{grid-item-card} 228 candidates
:text-align: center
Ranked, labelled, with next measurement & stability
:::
::::

## Explore

::::{grid} 1 2 2 2
:gutter: 3

:::{grid-item-card} 🧭 Pipeline
:link: pipeline
:link-type: doc
How the AFM and EDS pipelines fit together, and how each challenge task is solved.
:::
:::{grid-item-card} 🖼️ Results
:link: results
:link-type: doc
Figures and key numbers for every sample.
:::
:::{grid-item-card} 🚀 Quickstart
:link: quickstart
:link-type: doc
Install, point at the data, run in one command.
:::
:::{grid-item-card} 🔬 Methods
:link: METHODS
:link-type: doc
Measurement physics, algorithms and validation.
:::
::::

```{toctree}
:hidden:
:maxdepth: 2

pipeline
results
quickstart
METHODS
api
```
