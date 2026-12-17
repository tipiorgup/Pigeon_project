---
sd_hide_title: true
---
# Pigeon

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

::::{grid} 1 2 2 3
:gutter: 3

:::{grid-item-card} How it works
:link: pipeline
:link-type: doc
What Pigeon does and every step of the pipeline.
:::
:::{grid-item-card} Installation
:link: installation
:link-type: doc
Requirements, packages and data.
:::
:::{grid-item-card} Running guide
:link: running
:link-type: doc
Every command, its options and outputs.
:::
:::{grid-item-card} Source code
:link: modules
:link-type: doc
Scripts and modules and what each one does.
:::
:::{grid-item-card} Results
:link: results
:link-type: doc
Figures and key numbers for every sample.
:::
:::{grid-item-card} How to read the plots
:link: reading_the_plots
:link-type: doc
Plain-language guide to every figure: what it shows, how to read it, what it cannot tell you.
:::
:::{grid-item-card} Evidence and limits
:link: PIGEON_EVIDENCE
:link-type: doc
What the brass demonstration does and does not establish.
:::
::::

```{admonition} Scope
:class: important
Pigeon proposes regions of interest and records the evidence behind them. It issues no stage commands, and a human
decides whether to remeasure, check alignment or stop. Registration and EDS stage units remain unverified on the
committed datasets.
```

```{toctree}
:hidden:
:maxdepth: 2
:caption: Getting started

quickstart
installation
running
```

```{toctree}
:hidden:
:maxdepth: 2
:caption: How it works

pipeline
modules
METHODS
results
reading_the_plots
```

```{toctree}
:hidden:
:maxdepth: 2
:caption: Measurement planning

PIGEON_QUICKSTART
PIGEON_EVIDENCE
```

```{toctree}
:hidden:
:maxdepth: 1
:caption: Reference

api
```
