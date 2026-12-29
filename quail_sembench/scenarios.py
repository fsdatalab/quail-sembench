"""Scenario definitions and Arrow table loaders for SemBench on Quail."""

from __future__ import annotations

import io
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, Tuple

import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq

DEFAULT_TEXT_IMAGE_MODEL = "qwen3.8-27b-fp8"
DEFAULT_AUDIO_MODEL = "gemma-4-12b-fp8"


@dataclass(frozen=True)
class ScenarioSpec:
    key: str
    title: str
    default_scale: int
    queries: Tuple[str, ...]
    audio_queries: Tuple[str, ...] = ()

    @property
    def text_image_queries(self) -> Tuple[str, ...]:
        audio = set(self.audio_queries)
        return tuple(q for q in self.queries if q not in audio)


SCENARIOS: Dict[str, ScenarioSpec] = {
    "movie": ScenarioSpec(
        key="movie",
        title="Movie",
        default_scale=16000,
        queries=("1", "2", "3", "4", "5", "6", "7", "8", "9", "10"),
    ),
    "mmqa": ScenarioSpec(
        key="mmqa",
        title="MMQA",
        default_scale=800,
        queries=("1", "2a", "2b", "3a", "3f", "4", "5", "6a", "6b", "6c", "7"),
    ),
    "cars": ScenarioSpec(
        key="cars",
        title="Cars",
        default_scale=157376,
        queries=("1", "2", "3", "4", "5", "6", "7", "8", "9", "10"),
        audio_queries=("2", "5", "6", "7", "9"),
    ),
    "ecomm": ScenarioSpec(
        key="ecomm",
        title="E-Commerce",
        default_scale=4000,
        queries=tuple(str(i) for i in range(1, 15)),
    ),
    "animals": ScenarioSpec(
        key="animals",
        title="Wildlife",
        default_scale=1600,
        queries=("1", "2", "3", "4", "5", "6", "7", "8", "9", "10"),
        audio_queries=("2", "4", "5", "6", "8", "9"),
    ),
}

MMQA_TEXT_TABLES = (
    "ap_warrior",
    "ben_piazza",
    "ben_piazza_text_data",
    "lizzy_caplan_text_data",
    "tampa_international_airport",
)

ECOMM_STYLE_SCHEMA = pa.schema([
    ("id", pa.int64()),
    ("productDisplayName", pa.string()),
    ("description", pa.string()),
    ("image_url", pa.string()),
    ("master_category", pa.string()),
    ("sub_category", pa.string()),
    ("baseColour", pa.string()),
    ("colour1", pa.string()),
    ("colour2", pa.string()),
    ("price", pa.float64()),
])


def read_bytes(path: str | Path | None) -> bytes | None:
    if path is None or (isinstance(path, float) and pd.isna(path)):
        return None
    p = Path(path)
    if not p.is_file():
        return None
    return p.read_bytes()


def to_png_if_needed(data: bytes | None) -> bytes | None:
    if data is None:
        return None
    from PIL import Image

    if data[:8] == b"\x89PNG\r\n\x1a\n" or data[:3] == b"\xff\xd8\xff":
        try:
            Image.open(io.BytesIO(data)).load()
        except Exception:
            return None
        return data

    try:
        image = Image.open(io.BytesIO(data)).convert("RGB")
    except Exception:
        return None
    out = io.BytesIO()
    image.save(out, format="PNG")
    return out.getvalue()


def image_column(paths, *, large: bool = False) -> pa.Array:
    dtype = pa.large_binary() if large else pa.binary()
    return pa.array([to_png_if_needed(read_bytes(p)) for p in paths], dtype)


def audio_column(paths, *, large: bool = False) -> pa.Array:
    dtype = pa.large_binary() if large else pa.binary()
    return pa.array([read_bytes(p) for p in paths], dtype)


def model_supports_audio(model_name: str) -> bool:
    try:
        from quail.specs import MODELS

        spec = MODELS.get(model_name)
        return bool(spec and getattr(spec, "audio_tower", False))
    except Exception:
        return False


def _nested(row, *keys):
    for key in keys:
        if not isinstance(row, dict):
            return None
        row = row.get(key)
    return row


def _resolve_animals_path(sembench_root: Path, raw_path: str) -> Path:
    marker = "files/animals/"
    if marker in raw_path:
        return sembench_root / "files" / "animals" / raw_path.split(marker, 1)[1]
    return Path(raw_path)


def load_tables(
    scenario: str,
    scale: int,
    sembench_root: Path,
    *,
    include_audio: bool = False,
) -> Dict[str, pa.Table]:
    data_dir = sembench_root / "files" / scenario / "data" / f"sf_{scale}"
    if not data_dir.is_dir():
        raise FileNotFoundError(f"Scenario data directory missing: {data_dir}")

    if scenario == "movie":
        reviews = pd.read_csv(data_dir / "Reviews.csv")
        movies = pd.read_csv(data_dir / "Movies.csv")
        return {
            "reviews": pa.Table.from_pandas(reviews, preserve_index=False),
            "movies": pa.Table.from_pandas(movies, preserve_index=False),
        }

    if scenario == "mmqa":
        tables: Dict[str, pa.Table] = {}
        for name in MMQA_TEXT_TABLES:
            df = pd.read_csv(data_dir / f"{name}.csv")
            tables[name] = pa.Table.from_pandas(df, preserve_index=False)
        images = pd.read_csv(data_dir / "thalamusdb_images.csv")
        paths = [data_dir / "images" / f for f in images["image_filename"]]
        tables["images"] = pa.table({
            "uri": pa.array(images["image_filename"].tolist(), pa.string()),
            "image": image_column(paths),
        })
        return tables

    if scenario == "cars":
        cars = pd.read_csv(data_dir / f"car_data_{scale}.csv")
        complaints = pd.read_csv(data_dir / f"text_complaints_data_{scale}.csv")
        images = pd.read_csv(data_dir / f"image_car_data_{scale}.csv")
        tables = {
            "cars": pa.Table.from_pandas(cars, preserve_index=False),
            "complaints": pa.Table.from_pandas(complaints, preserve_index=False),
            "car_mm": pa.table({
                "image_id": pa.array(images["image_id"].tolist(), pa.int64()),
                "car_id": pa.array(images["car_id"].tolist(), pa.int64()),
                "image": image_column(
                    [sembench_root / p for p in images["image_path"]],
                    large=True,
                ),
            }),
        }
        audio_csv = data_dir / f"audio_car_data_{scale}.csv"
        if include_audio and audio_csv.exists():
            audios = pd.read_csv(audio_csv)
            tables["audio_mm"] = pa.table({
                "audio_id": pa.array(audios["audio_id"].tolist(), pa.int64()),
                "car_id": pa.array(audios["car_id"].tolist(), pa.int64()),
                "audio": audio_column(
                    [sembench_root / p for p in audios["audio_path"]],
                    large=True,
                ),
            })
        return tables

    if scenario == "ecomm":
        raw = pq.read_table(data_dir / "styles_details.parquet").to_pylist()
        rows = [
            {
                "id": int(r["id"]),
                "productDisplayName": r.get("productDisplayName"),
                "description": _nested(r, "productDescriptors", "description", "value"),
                "image_url": _nested(r, "styleImages", "default", "imageURL"),
                "master_category": _nested(r, "masterCategory", "typeName"),
                "sub_category": _nested(r, "subCategory", "typeName"),
                "baseColour": r.get("baseColour"),
                "colour1": r.get("colour1"),
                "colour2": r.get("colour2"),
                "price": r.get("price"),
            }
            for r in raw
        ]
        styles = pa.Table.from_pylist(rows, schema=ECOMM_STYLE_SCHEMA)
        mapping = pq.read_table(data_dir / "image_mapping.parquet").to_pylist()
        paths = sorted(p for p in (data_dir / "images").iterdir() if p.is_file())
        images = pa.table({
            "id": pa.array([p.name.split(".")[0] for p in paths], pa.string()),
            "filename": pa.array([p.name for p in paths], pa.string()),
            "image": image_column(paths),
        })
        image_rows = {r["filename"]: r for r in images.to_pylist()}
        by_link = defaultdict(list)
        for r in mapping:
            if r.get("link") is not None and r["filename"] in image_rows:
                by_link[r["link"]].append(image_rows[r["filename"]])
        joined = []
        for row in rows:
            for image in by_link.get(row["image_url"], []):
                text = (
                    None
                    if row["productDisplayName"] is None or row["description"] is None
                    else f'{row["productDisplayName"]} {row["description"]} '.encode()
                )
                joined.append({
                    **row,
                    "image_id": image["id"],
                    "filename": image["filename"],
                    "image": image["image"],
                    "doc": (
                        None
                        if text is None or image["image"] is None
                        else [text, image["image"]]
                    ),
                })
        product_schema = pa.schema(
            list(ECOMM_STYLE_SCHEMA)
            + [
                pa.field("image_id", pa.string()),
                pa.field("filename", pa.string()),
                pa.field("image", pa.large_binary()),
                pa.field("doc", pa.large_list(pa.large_binary())),
            ]
        )
        return {
            "styles_details": styles,
            "images": images,
            "product_images": pa.Table.from_pylist(joined, schema=product_schema),
        }

    if scenario == "animals":
        images = pd.read_csv(data_dir / "image_data.csv")
        tables = {
            "image_data": pa.table({
                "image_id": pa.array(range(len(images)), pa.int64()),
                "City": pa.array(images["City"].tolist(), pa.string()),
                "StationID": pa.array(images["StationID"].tolist(), pa.string()),
                "image": image_column(
                    [_resolve_animals_path(sembench_root, p) for p in images["ImagePath"]]
                ),
            })
        }
        audio_csv = data_dir / "audio_data.csv"
        if include_audio and audio_csv.exists():
            audios = pd.read_csv(audio_csv)
            tables["audio_data"] = pa.table({
                "audio_id": pa.array(range(len(audios)), pa.int64()),
                "City": pa.array(audios["City"].tolist(), pa.string()),
                "StationID": pa.array(audios["StationID"].tolist(), pa.string()),
                "audio": audio_column(
                    [_resolve_animals_path(sembench_root, p) for p in audios["AudioPath"]]
                ),
            })
        return tables

    raise ValueError(f"Unknown scenario: {scenario}")
