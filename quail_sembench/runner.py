"""Run Quail on SemBench queries and score outputs with SemBench's official evaluators."""

from __future__ import annotations

import contextlib
import dataclasses
import json
import os
import sys
import time
from pathlib import Path
from typing import Dict, Iterable, List, Optional

import pandas as pd
import pyarrow as pa

from quail_sembench.scenarios import (
    SCENARIOS,
    load_tables,
    model_supports_audio,
)

REPO_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_SEMBENCH_ROOT = REPO_ROOT / "third_party" / "SemBench"
DEFAULT_QUERIES_ROOT = REPO_ROOT / "queries"
WARMUP_TABLE = "__sembench_warmup"


def quality_from_metric(metric: dict) -> Optional[float]:
    if not metric or metric.get("status") not in (None, "success") or "error" in metric:
        return None
    for key, transform in (
        ("f1_score", float),
        ("spearman_correlation", float),
        ("relative_error", lambda v: 1.0 / (1.0 + float(v))),
        ("accuracy", float),
    ):
        if metric.get(key) is not None:
            return transform(metric[key])
    return None


def unqualified(df: pd.DataFrame) -> pd.DataFrame:
    return df.rename(columns=lambda name: str(name).split(".")[-1])


@contextlib.contextmanager
def _sembench_context(sembench_root: Path):
    src_dir = str(sembench_root / "src")
    added = src_dir not in sys.path
    if added:
        sys.path.insert(0, src_dir)
    prev_cwd = Path.cwd()
    os.chdir(sembench_root)
    try:
        yield
    finally:
        os.chdir(prev_cwd)
        if added and src_dir in sys.path:
            sys.path.remove(src_dir)


def _get_evaluator(scenario: str, scale: int, sembench_root: Path):
    with _sembench_context(sembench_root):
        from run import get_evaluator

        return get_evaluator(scenario)(scenario, scale)


def _warm_up(session, tables: Dict[str, pa.Table], *, supports_audio: bool) -> None:
    texts = [
        "The movie was wonderful and moving.",
        "A dull, overlong mess.",
        "The car's brakes squeal when stopping.",
        "Fine product, arrived on time.",
    ]
    columns: Dict[str, object] = {
        "wid": [f"w{i}" for i in range(len(texts))],
        "body": texts,
    }
    sample_image = None
    sample_audio = None
    for table in tables.values():
        for field in table.schema:
            if pa.types.is_binary(field.type) or pa.types.is_large_binary(field.type):
                for value in table.column(field.name).to_pylist():
                    if value is None:
                        continue
                    if field.name == "audio":
                        if sample_audio is None:
                            sample_audio = value
                            break
                    elif value[:8] == b"\x89PNG\r\n\x1a\n" or value[:3] == b"\xff\xd8\xff":
                        if sample_image is None:
                            sample_image = value
                            break

    if sample_image is not None:
        columns["img"] = pa.array([sample_image] * len(texts), pa.binary())
    if sample_audio is not None and supports_audio:
        columns["aud"] = pa.array([sample_audio] * len(texts), pa.binary())

    session.register(WARMUP_TABLE, pa.table(columns), id_col="wid")
    warmups = [
        f"SELECT wid FROM {WARMUP_TABLE} WHERE AI.IF(PROMPT('Is this positive? {{0}}', body))",
        f"SELECT wid, AI.SCORE(PROMPT('How positive is this? {{0}}', body)) AS s FROM {WARMUP_TABLE}",
        f"SELECT wid, AI.CLASSIFY(body, ['movie', 'car', 'product']) AS c FROM {WARMUP_TABLE}",
        f"SELECT wid, AI.MAP(body, 'Summarize in three words.', 16) AS m FROM {WARMUP_TABLE}",
        (
            f"SELECT a.wid, b.wid FROM {WARMUP_TABLE} a JOIN {WARMUP_TABLE} b "
            "ON a.wid <> b.wid AND AI.IF(PROMPT('Same topic? {0} {1}', a.body, b.body))"
        ),
    ]
    if sample_image is not None:
        warmups.append(
            f"SELECT wid FROM {WARMUP_TABLE} "
            "WHERE AI.IF(PROMPT('Is there a car in the image? {0}', img))"
        )
        warmups.append(
            f"SELECT wid, AI.MAP(img, 'Name the main color.', 8) AS m FROM {WARMUP_TABLE}"
        )
    if sample_audio is not None and supports_audio:
        warmups.append(
            f"SELECT wid FROM {WARMUP_TABLE} "
            "WHERE AI.IF(PROMPT('Does this audio contain an animal sound? {0}', aud))"
        )

    for sql in warmups:
        started = time.perf_counter()
        session.sql(sql, dialect="bq").run().collect()
        print(f"  warmup {time.perf_counter() - started:.1f}s: {sql[:70]}", flush=True)


def run_scenario(
    scenario: str,
    *,
    model: str,
    scale: Optional[int] = None,
    queries: Optional[Iterable[str]] = None,
    gpus: int = 8,
    device: str = "h100-sxm",
    backend: str = "quail",
    attention: Optional[str] = None,
    image_max_pixels: Optional[int] = None,
    repeat: int = 1,
    out_jsonl: Path,
    sembench_root: Path = DEFAULT_SEMBENCH_ROOT,
    queries_root: Path = DEFAULT_QUERIES_ROOT,
) -> List[dict]:
    import quail

    spec = SCENARIOS[scenario]
    scale = scale or spec.default_scale
    supports_audio = model_supports_audio(model)
    if queries is not None:
        selected = [str(q) for q in queries]
    elif supports_audio:
        selected = list(spec.audio_queries or spec.queries)
    else:
        selected = list(spec.text_image_queries)

    tables = load_tables(scenario, scale, sembench_root, include_audio=supports_audio)
    evaluator = _get_evaluator(scenario, scale, sembench_root)

    config_kwargs = dict(
        model=model,
        device=device,
        gpus=gpus,
        backend=backend,
        attention=attention,
    )
    if image_max_pixels is not None:
        config_kwargs["image_max_pixels"] = image_max_pixels

    out_jsonl.parent.mkdir(parents=True, exist_ok=True)
    csv_dir = out_jsonl.with_suffix("")
    csv_dir.mkdir(parents=True, exist_ok=True)

    records: List[dict] = []
    with quail.Session(config=quail.EngineConfig(**config_kwargs)) as session:
        for name, table in tables.items():
            session.register(name, table)
        _warm_up(session, tables, supports_audio=supports_audio)

        with out_jsonl.open("a") as out_fp:
            for qid in selected:
                sql_path = queries_root / scenario / f"Q{qid}.sql"
                if not sql_path.is_file():
                    raise FileNotFoundError(f"Query SQL missing: {sql_path}")
                sql = sql_path.read_text()

                for rep in range(repeat):
                    record: Dict[str, object] = {
                        "use_case": scenario,
                        "scale": scale,
                        "model": model,
                        "gpus": gpus,
                        "device": device,
                        "query": qid,
                        "repeat": rep,
                    }
                    try:
                        started = time.perf_counter()
                        result = session.sql(sql, dialect="bq").run()
                        df = unqualified(result.collect().to_pandas())
                        record["time_s"] = time.perf_counter() - started

                        saved = csv_dir / f"{scenario}-{scale}-{model}-Q{qid}-r{rep}.csv"
                        df.to_csv(saved, index=False)
                        try:
                            scored_df = pd.read_csv(saved)
                        except pd.errors.EmptyDataError:
                            scored_df = pd.DataFrame()

                        report = dict(result.report or {})
                        record["saved"] = str(saved)
                        record["rows"] = len(scored_df)
                        record["usd"] = float(report.get("usd_per_query", 0.0) or 0.0)
                        record["fresh_tokens"] = int(report.get("fresh_tokens", 0) or 0)

                        eval_qid = int(qid) if qid.isdigit() else qid
                        with _sembench_context(sembench_root):
                            gt = evaluator._get_ground_truth(eval_qid)
                            metric = evaluator._evaluate_single_query(eval_qid, scored_df, gt)
                        metric_dict = dataclasses.asdict(metric)
                        record["quality"] = quality_from_metric(metric_dict)
                        record["metric"] = {
                            k: v for k, v in metric_dict.items() if isinstance(v, (int, float))
                        }
                    except Exception as error:
                        record["error"] = f"{type(error).__name__}: {error}"[-4000:]

                    line = json.dumps(record)
                    print(line, flush=True)
                    out_fp.write(line + "\n")
                    out_fp.flush()
                    records.append(record)
    return records
