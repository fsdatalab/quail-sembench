"""Command-line interface for running Quail on SemBench and generating reports."""

from __future__ import annotations

import argparse
from pathlib import Path

from quail_sembench.report import write_report
from quail_sembench.runner import DEFAULT_QUERIES_ROOT, DEFAULT_SEMBENCH_ROOT, run_scenario
from quail_sembench.scenarios import (
    DEFAULT_AUDIO_MODEL,
    DEFAULT_TEXT_IMAGE_MODEL,
    SCENARIOS,
)


def _cmd_run(args: argparse.Namespace) -> None:
    if args.all:
        out_dir = Path(args.out_dir)
        for key, spec in SCENARIOS.items():
            run_scenario(
                key,
                model=args.text_image_model,
                scale=spec.default_scale,
                queries=spec.text_image_queries,
                gpus=args.gpus,
                device=args.device,
                backend=args.backend,
                attention=args.attention,
                image_max_pixels=args.image_max_pixels,
                repeat=args.repeat,
                out_jsonl=out_dir / f"{args.text_image_model}.jsonl",
                sembench_root=Path(args.sembench_root),
                queries_root=Path(args.queries_root),
            )
        for key in ("animals", "cars"):
            spec = SCENARIOS[key]
            run_scenario(
                key,
                model=args.audio_model,
                scale=spec.default_scale,
                queries=spec.audio_queries,
                gpus=args.gpus,
                device=args.device,
                backend=args.backend,
                attention=args.attention,
                image_max_pixels=args.image_max_pixels,
                repeat=args.repeat,
                out_jsonl=out_dir / f"{args.audio_model}.jsonl",
                sembench_root=Path(args.sembench_root),
                queries_root=Path(args.queries_root),
            )
        return

    if not args.scenario:
        raise SystemExit("Pass --scenario <name> or --all.")
    spec = SCENARIOS[args.scenario]
    out_jsonl = Path(args.out) if args.out else Path(args.out_dir) / f"{args.model}.jsonl"
    run_scenario(
        args.scenario,
        model=args.model,
        scale=args.scale or spec.default_scale,
        queries=args.queries,
        gpus=args.gpus,
        device=args.device,
        backend=args.backend,
        attention=args.attention,
        image_max_pixels=args.image_max_pixels,
        repeat=args.repeat,
        out_jsonl=out_jsonl,
        sembench_root=Path(args.sembench_root),
        queries_root=Path(args.queries_root),
    )


def _cmd_report(args: argparse.Namespace) -> None:
    md = write_report(
        [Path(p) for p in args.results],
        out_json=Path(args.out_json) if args.out_json else None,
        sembench_root=Path(args.sembench_root),
        label=args.label,
    )
    print(md)


def main() -> None:
    parser = argparse.ArgumentParser(prog="quail-sembench")
    sub = parser.add_subparsers(dest="command", required=True)

    p_run = sub.add_parser("run", help="Run SemBench queries on Quail.")
    p_run.add_argument("--scenario", choices=sorted(SCENARIOS))
    p_run.add_argument("--all", action="store_true", help="Run all 55 queries across all 5 scenarios.")
    p_run.add_argument("--scale", type=int)
    p_run.add_argument("--model", default=DEFAULT_TEXT_IMAGE_MODEL)
    p_run.add_argument("--text-image-model", default=DEFAULT_TEXT_IMAGE_MODEL)
    p_run.add_argument("--audio-model", default=DEFAULT_AUDIO_MODEL)
    p_run.add_argument("--queries", nargs="*")
    p_run.add_argument("--gpus", type=int, default=8)
    p_run.add_argument("--device", default="h100-sxm")
    p_run.add_argument("--backend", default="quail")
    p_run.add_argument("--attention")
    p_run.add_argument("--image-max-pixels", type=int)
    p_run.add_argument("--repeat", type=int, default=1)
    p_run.add_argument("--out", help="Output JSONL path for single-scenario runs.")
    p_run.add_argument("--out-dir", default="results", help="Output directory for --all runs.")
    p_run.add_argument("--sembench-root", default=str(DEFAULT_SEMBENCH_ROOT))
    p_run.add_argument("--queries-root", default=str(DEFAULT_QUERIES_ROOT))
    p_run.set_defaults(func=_cmd_run)

    p_rep = sub.add_parser("report", help="Compare Quail JSONL runs against SemBench baselines.")
    p_rep.add_argument("--results", nargs="+", required=True)
    p_rep.add_argument("--out-json")
    p_rep.add_argument("--label", default="Quail")
    p_rep.add_argument("--sembench-root", default=str(DEFAULT_SEMBENCH_ROOT))
    p_rep.set_defaults(func=_cmd_report)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
