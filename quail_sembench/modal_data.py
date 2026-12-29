"""Generate and persist largest-scale SemBench datasets on a Modal volume.

Usage:
  modal run quail_sembench/modal_data.py --specs "movie:16000 mmqa:800 cars:157376 ecomm:4000 animals:1600"

Read datasets back to a machine with:
  modal volume get sembench-data <scenario>/data/sf_<scale> third_party/SemBench/files/<scenario>/data/sf_<scale>
"""

from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path

import modal

REPO_ROOT = Path(__file__).resolve().parents[1]
SEMBENCH_ROOT = REPO_ROOT / "third_party" / "SemBench"

volume = modal.Volume.from_name("sembench-data", create_if_missing=True)
image = (
    modal.Image.debian_slim(python_version="3.12")
    .apt_install("unzip", "wget", "curl")
    .pip_install(
        "pandas<3",
        "pyarrow",
        "numpy",
        "gdown",
        "duckdb",
        "pillow",
        "python-dotenv",
        "tomli",
        "overrides",
        "jinja2",
        "requests",
        "openpyxl",
    )
    .add_local_dir(SEMBENCH_ROOT / "src", "/sb/src")
    .add_local_dir(
        SEMBENCH_ROOT / "files",
        "/sb/files",
        ignore=["**/data/**", "**/source_data/**", "**/raw_results/**", "**/metrics/**"],
    )
)
app = modal.App("quail-sembench-data", image=image)


def _bundle_wildlife_media(sample: Path, scale: int) -> None:
    import pandas as pd

    for csv_name, col_name, subdir in (
        ("image_data.csv", "ImagePath", "images"),
        ("audio_data.csv", "AudioPath", "audio"),
    ):
        csv_path = sample / csv_name
        if not csv_path.is_file():
            continue
        media_dir = sample / subdir
        media_dir.mkdir(exist_ok=True)
        table = pd.read_csv(csv_path)
        paths = []
        for index, raw in enumerate(table[col_name]):
            src = Path(raw)
            name = f"{index:05d}_{src.name}"
            shutil.copy(src, media_dir / name)
            paths.append(f"/sb/files/animals/data/sf_{scale}/{subdir}/{name}")
        table[col_name] = paths
        table.to_csv(csv_path, index=False)


@app.function(
    volumes={"/vol": volume},
    timeout=6 * 3600,
    cpu=8,
    memory=32768,
    ephemeral_disk=600 * 1024,
)
def generate(use_case: str, scale: int) -> str:
    sys.path.insert(0, "/sb/src")
    from runner.generic_runner import GenericRunner

    GenericRunner.get_scenario_handler(use_case, scale).setup_scenario(["lotus"])
    source = Path("/sb/files") / use_case / "data"
    if use_case == "animals":
        _bundle_wildlife_media(source / f"sf_{scale}", scale)
    raw = Path("/sb/files") / use_case / "source_data"
    for archive in raw.glob("*.zip"):
        kept = Path("/vol") / use_case / "source_data" / archive.name
        if not kept.exists():
            kept.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(archive, kept)
    target = Path("/vol") / use_case / "data"
    target.mkdir(parents=True, exist_ok=True)
    subprocess.run(["cp", "-rL", "--no-preserve=mode", f"{source}/.", str(target)], check=True)
    volume.commit()
    size = subprocess.run(["du", "-sh", str(target)], capture_output=True, text=True).stdout
    return f"{use_case} {scale}: {size.strip()}"


@app.local_entrypoint()
def main(specs: str = "movie:16000 mmqa:800 cars:157376 ecomm:4000 animals:1600"):
    calls = []
    for spec in specs.split():
        use_case, scale = spec.split(":")
        calls.append(generate.spawn(use_case, int(scale)))
    for call in calls:
        print(call.get())
