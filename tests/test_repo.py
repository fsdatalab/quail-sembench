"""Offline sanity tests for quail-sembench queries, baseline loading, and evaluator wiring."""

from __future__ import annotations

from pathlib import Path

from quail_sembench.report import load_baselines
from quail_sembench.runner import DEFAULT_QUERIES_ROOT, DEFAULT_SEMBENCH_ROOT
from quail_sembench.scenarios import SCENARIOS


def test_all_55_query_files_exist() -> None:
    total = 0
    for key, spec in SCENARIOS.items():
        for qid in spec.queries:
            sql_file = DEFAULT_QUERIES_ROOT / key / f"Q{qid}.sql"
            assert sql_file.is_file(), f"Missing {sql_file}"
            assert sql_file.read_text().strip(), f"Empty {sql_file}"
            total += 1
    assert total == 55


def test_text_image_and_audio_partition() -> None:
    text_image = sum(len(s.text_image_queries) for s in SCENARIOS.values())
    audio = sum(len(s.audio_queries) for s in SCENARIOS.values())
    assert text_image == 44
    assert audio == 11


def test_upstream_baselines_load_for_all_55_queries() -> None:
    assert (DEFAULT_SEMBENCH_ROOT / "src" / "run.py").is_file()
    baselines = load_baselines(DEFAULT_SEMBENCH_ROOT)
    assert sum(len(v["queries"]) for v in baselines.values()) == 55
    for key, spec in SCENARIOS.items():
        assert baselines[key]["sf"] == spec.default_scale
        assert baselines[key]["systems"]["bigquery"]["done"] > 0


def test_no_raw_results_committed() -> None:
    repo = Path(__file__).resolve().parents[1]
    assert not list(repo.glob("results/*.jsonl"))
    assert not list(repo.glob("results/*.csv"))


def test_quail_pin_is_exact_commit_sha() -> None:
    import re
    import tomllib

    repo = Path(__file__).resolve().parents[1]
    cfg = tomllib.loads((repo / "pyproject.toml").read_text())
    deps = cfg["project"]["optional-dependencies"]["quail"]
    assert any(
        re.search(r"fsdatalab/quail\.git@[0-9a-f]{40}$", dep) for dep in deps
    ), f"Expected pinned 40-char commit SHA, got: {deps}"
