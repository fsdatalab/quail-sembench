# quail-sembench

`quail-sembench` runs [Quail](https://github.com/fsdatalab/quail) on [SemBench](https://github.com/SemBench/SemBench) (VLDB 2026) and scores every query with SemBench's unmodified official evaluators.

## Overview

`quail-sembench` pins upstream `SemBench/SemBench` as a git submodule at `third_party/SemBench` (`c4b2bcf`) and adds only Quail's integration:

- **55 native Quail SQL queries** under `queries/{movie,mmqa,cars,ecomm,animals}/` (all 5 scenarios at the largest scale any baseline ran).
- **Arrow table loaders** (`quail_sembench/scenarios.py`) and a **session runner** (`quail_sembench/runner.py`) that measures query execution time only (excluding model load and warmup) and evaluates saved CSV outputs through upstream SemBench's evaluators.
- **Reporting** (`quail_sembench/report.py`) that compares Quail JSONL runs against SemBench's published Gemini 2.5 Flash baseline metrics (`BigQuery`, `Palimpzest`, `LOTUS`, `ThalamusDB`).
- **Optional Modal dataset builder** (`quail_sembench/modal_data.py`) to generate and cache the 5 largest-scale datasets on a Modal volume (`sembench-data`).

Raw result files stay out of git (stored in Modal volume `sembench-data:/results/`).

## Quail Version Pin

`pyproject.toml` pins `fsdatalab/quail` to commit [`06977d70`](https://github.com/fsdatalab/quail/commit/06977d703d33098925ebbd1c2aded587c12b907c), which includes all four PRs needed to run all 55 queries verbatim:

- [fsdatalab/quail#422](https://github.com/fsdatalab/quail/pull/422): `DISTINCT` per-key early-stop schema mapping for `NOT EXISTS` / `IN (SELECT ...)` with `AI.IF` (closes [#421](https://github.com/fsdatalab/quail/issues/421)).
- [fsdatalab/quail#419](https://github.com/fsdatalab/quail/pull/419): shared document scan and KV reuse across self-join aliases.
- [fsdatalab/quail#349](https://github.com/fsdatalab/quail/pull/349): vision input-norm fix, transparent PNG white compositing, 512-token default plain-image cap, multi-way multimodal join fixes, `AS` aliases, Qwen3.5 2B spec.
- [fsdatalab/quail#415](https://github.com/fsdatalab/quail/pull/415): native audio and unified Gemma 4 12B vision support (`gemma-4-12b-fp8`).

## Setup

```bash
git clone --recurse-submodules https://github.com/fsdatalab/quail-sembench.git
cd quail-sembench
pip install -e ".[quail,dev]"
```

Download or generate the largest-scale datasets into `third_party/SemBench/files/<scenario>/data/sf_<scale>`:

| Scenario | Scale | Queries | Text/Image (`qwen3.8-27b-fp8`) | Audio / Image+Audio (`gemma-4-12b-fp8`) |
|---|---:|---:|---|---|
| Movie | 16,000 | 10 | Q1–Q10 | — |
| MMQA | 800 | 11 | Q1, Q2a, Q2b, Q3a, Q3f, Q4, Q5, Q6a–c, Q7 | — |
| Cars | 157,376 | 10 | Q1, Q3, Q4, Q8, Q10 | Q2, Q5, Q6, Q7, Q9 |
| E-Commerce | 4,000 | 14 | Q1–Q14 | — |
| Wildlife (`animals`) | 1,600 | 10 | Q1, Q3, Q7, Q10 | Q2, Q4, Q5, Q6, Q8, Q9 |

Users with access to the `sembench-data` Modal volume can sync datasets directly:

```bash
for spec in "movie:16000" "mmqa:800" "cars:157376" "ecomm:4000" "animals:1600"; do
  sc="${spec%%:*}"; sf="${spec##*:}"
  modal volume get sembench-data "${sc}/data/sf_${sf}" "third_party/SemBench/files/${sc}/data/sf_${sf}"
done
```

Otherwise, generate datasets with SemBench's scripts or `modal run quail_sembench/modal_data.py`.

## Reproduce All 55 Queries

```bash
# Run all 55 queries on 8 GPUs (44 text/image on qwen3.8-27b-fp8 + 11 audio/image+audio on gemma-4-12b-fp8)
quail-sembench run --all --gpus 8 --device h100-sxm --out-dir results/

# Run one scenario or query subset
quail-sembench run --scenario movie --scale 16000 --model qwen3.8-27b-fp8 --gpus 8 --out results/movie.jsonl

# Compare against SemBench's published Gemini 2.5 Flash baselines
quail-sembench report --results results/*.jsonl --out-json results/summary.json
```

## Reference Results (8×GPU, 55/55 Queries)

| Scenario (Scale) | Quail (55/55) | Best Baseline (All-Query Acc) |
|---|---|---|
| Movie (16,000 · 10 q) | **82.5%** · 48.4 s · $0.42 | BigQuery 73.8% (523 s, $5.63) / Palimpzest 73.8% (2,355 s, $10.96) |
| MMQA (800 · 11 q) | **74.5%** · 60.7 s · $0.48 | Palimpzest 71.5% (10/11 · 31,420 s, $250.10) |
| Cars (157,376 · 10 q) | **64.4%** · 1,740 s · $14.89 | Palimpzest 58.0% (58,924 s, $177.06) / BigQuery 55.6% (2,916 s, $120.77) |
| E-Commerce (4,000 · 14 q) | **61.4%** · 2,465 s · $21.42 | BigQuery 59.9% (6,954 s, $471.35) / LOTUS 58.2% (27,919 s, $61.96) |
| Wildlife (1,600 · 10 q) | **78.1%** · 157.1 s · $1.32 | Palimpzest 73.1% (1,053 s, $8.29) / BigQuery 72.9% (375 s, $9.17) |

Pairwise per-query geomean speedups over shared queries: **5.2×** vs BigQuery (54 shared, 7.0× cheaper), **15.4×** vs Palimpzest (53 shared, 7.6× cheaper), **20.2×** vs LOTUS (35 shared, 4.9× cheaper), and **5.4×** vs ThalamusDB (38 shared).
