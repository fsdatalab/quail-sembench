"""Aggregate Quail JSONL runs against SemBench's published Gemini 2.5 Flash baselines."""

from __future__ import annotations

import collections
import json
import math
from pathlib import Path
from typing import Dict, Iterable, List, Optional

from quail_sembench.runner import DEFAULT_SEMBENCH_ROOT, quality_from_metric
from quail_sembench.scenarios import SCENARIOS

BASELINES = ("bigquery", "palimpzest", "lotus", "thalamusdb")


def load_baselines(sembench_root: Path = DEFAULT_SEMBENCH_ROOT) -> Dict[str, dict]:
    out: Dict[str, dict] = {}
    for key, spec in SCENARIOS.items():
        base = (
            sembench_root
            / "docs"
            / "static"
            / "data"
            / "paper-2025-10-01"
            / key
            / "metrics"
            / f"across_system_2.5flash_sf{spec.default_scale}"
        )
        dirs = [base] + [Path(f"{base}_repeat{i}") for i in range(1, 6)]
        per = collections.defaultdict(lambda: collections.defaultdict(list))
        runs = collections.Counter()
        for directory in dirs:
            for system in BASELINES:
                metric_file = directory / f"{system}.json"
                if not metric_file.is_file():
                    continue
                runs[system] += 1
                for qk, m in json.loads(metric_file.read_text()).items():
                    per[system][qk.lstrip("Qq")].append(m)

        systems: Dict[str, dict] = {}
        for system, qmap in per.items():
            q_sum = t_sum = c_sum = 0.0
            done = 0
            per_query = {}
            for qid in spec.queries:
                ok = [m for m in qmap.get(qid, []) if quality_from_metric(m) is not None]
                if not ok:
                    continue
                done += 1
                mq = sum(quality_from_metric(m) for m in ok) / len(ok)
                mt = sum(m["execution_time"] for m in ok) / len(ok)
                mc = sum(m.get("money_cost") or 0.0 for m in ok) / len(ok)
                q_sum += mq
                t_sum += mt
                c_sum += mc
                per_query[qid] = {"quality": mq, "time_s": mt, "cost": mc}
            systems[system] = {
                "quality_all": q_sum / len(spec.queries),
                "quality_done": (q_sum / done) if done else 0.0,
                "time": t_sum,
                "cost": c_sum,
                "done": done,
                "total": len(spec.queries),
                "runs": runs[system],
                "per_query": per_query,
            }
        out[key] = {
            "name": spec.title,
            "sf": spec.default_scale,
            "queries": list(spec.queries),
            "systems": systems,
        }
    return out


def aggregate_results(
    jsonl_paths: Iterable[Path],
    *,
    sembench_root: Path = DEFAULT_SEMBENCH_ROOT,
    label: str = "Quail",
) -> dict:
    data = load_baselines(sembench_root)
    rows: Dict[tuple, dict] = {}
    for path in jsonl_paths:
        for line in path.read_text().splitlines():
            if not line.strip():
                continue
            r = json.loads(line)
            if r.get("error") or r.get("quality") is None:
                continue
            sc = r["use_case"]
            if sc not in SCENARIOS:
                continue
            target_sf = SCENARIOS[sc].default_scale
            if r.get("scale") is not None and int(r["scale"]) != target_sf:
                continue
            if r.get("scale") is None and r.get("saved") and f"-{target_sf}-" not in r["saved"]:
                continue
            rows[(sc, str(r["query"]))] = r

    rates_by_model = collections.defaultdict(list)
    for r in rows.values():
        if r.get("usd") and r.get("time_s"):
            rates_by_model[r["model"]].append(r["usd"] / r["time_s"])
    median_rate = {m: sorted(v)[len(v) // 2] for m, v in rates_by_model.items()}

    for key, entry in data.items():
        q_sum = t_sum = c_sum = 0.0
        done = 0
        est: List[str] = []
        per_query = {}
        for qid in entry["queries"]:
            r = rows.get((key, qid))
            if not r:
                continue
            done += 1
            t = float(r["time_s"])
            if r.get("usd"):
                c = float(r["usd"])
            else:
                c = t * median_rate.get(r["model"], 0.0)
                est.append(qid)
            q_sum += float(r["quality"])
            t_sum += t
            c_sum += c
            per_query[qid] = {
                "quality": float(r["quality"]),
                "time_s": t,
                "cost": c,
                "model": r["model"],
            }
        entry["systems"][label] = {
            "quality_all": q_sum / len(entry["queries"]),
            "quality_done": (q_sum / done) if done else 0.0,
            "time": t_sum,
            "cost": c_sum,
            "done": done,
            "total": len(entry["queries"]),
            "estimated_cost_queries": est,
            "runs": 1,
            "per_query": per_query,
        }
    return data


def pairwise_geomeans(data: dict, *, label: str = "Quail") -> Dict[str, dict]:
    summary: Dict[str, dict] = {}
    for bsys in BASELINES:
        ratios_t: List[float] = []
        ratios_c: List[float] = []
        q_acc: List[float] = []
        b_acc: List[float] = []
        for entry in data.values():
            qpq = entry["systems"].get(label, {}).get("per_query", {})
            bpq = entry["systems"].get(bsys, {}).get("per_query", {})
            for qid in entry["queries"]:
                if qid not in qpq or qid not in bpq:
                    continue
                if qpq[qid]["time_s"] > 0 and bpq[qid]["time_s"] > 0:
                    ratios_t.append(bpq[qid]["time_s"] / qpq[qid]["time_s"])
                if qpq[qid]["cost"] > 0 and bpq[qid]["cost"] > 0:
                    ratios_c.append(bpq[qid]["cost"] / qpq[qid]["cost"])
                q_acc.append(qpq[qid]["quality"])
                b_acc.append(bpq[qid]["quality"])
        summary[bsys] = {
            "shared": len(q_acc),
            "speedup_geomean": (
                math.exp(sum(math.log(x) for x in ratios_t) / len(ratios_t)) if ratios_t else 0.0
            ),
            "cost_ratio_geomean": (
                math.exp(sum(math.log(x) for x in ratios_c) / len(ratios_c)) if ratios_c else 0.0
            ),
            "quail_acc": (sum(q_acc) / len(q_acc)) if q_acc else 0.0,
            "baseline_acc": (sum(b_acc) / len(b_acc)) if b_acc else 0.0,
        }
    return summary


def format_markdown_report(data: dict, *, label: str = "Quail") -> str:
    lines: List[str] = []
    for entry in data.values():
        lines.append(f"### {entry['name']} (sf={entry['sf']:,}, {len(entry['queries'])} queries)")
        lines.append("| System | Done | Acc (all) | Acc (done) | Latency | Cost |")
        lines.append("|---|---:|---:|---:|---:|---:|")
        ordered = sorted(
            entry["systems"].items(),
            key=lambda kv: (-kv[1]["quality_all"], kv[1]["time"]),
        )
        for sysname, v in ordered:
            if v["done"] == 0:
                continue
            lines.append(
                f"| {sysname} | {v['done']}/{v['total']} | "
                f"{v['quality_all'] * 100:.1f}% | {v['quality_done'] * 100:.1f}% | "
                f"{v['time']:.1f} s | ${v['cost']:.2f} |"
            )
        lines.append("")

    gm = pairwise_geomeans(data, label=label)
    lines.append("### Pairwise Per-Query Geomean Speedups")
    lines.append("| Baseline | Shared | Speedup (geomean) | Cost ratio (geomean) | Mean Acc |")
    lines.append("|---|---:|---:|---:|---:|")
    for bsys, m in gm.items():
        if m["shared"] == 0:
            continue
        lines.append(
            f"| {bsys} | {m['shared']} | {m['speedup_geomean']:.1f}x | "
            f"{m['cost_ratio_geomean']:.1f}x | "
            f"{m['quail_acc'] * 100:.1f}% vs {m['baseline_acc'] * 100:.1f}% |"
        )
    return "\n".join(lines)


def write_report(
    jsonl_paths: Iterable[Path],
    *,
    out_json: Optional[Path] = None,
    sembench_root: Path = DEFAULT_SEMBENCH_ROOT,
    label: str = "Quail",
) -> str:
    data = aggregate_results(jsonl_paths, sembench_root=sembench_root, label=label)
    if out_json is not None:
        out_json.parent.mkdir(parents=True, exist_ok=True)
        out_json.write_text(json.dumps(data, indent=2))
    return format_markdown_report(data, label=label)
