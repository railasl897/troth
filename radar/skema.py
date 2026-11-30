"""Memuat dan memvalidasi berkas JSON terhadap kontrak data (skema/*.schema.json)."""
from __future__ import annotations

import json
from pathlib import Path

from jsonschema import Draft202012Validator

DIR = Path(__file__).resolve().parent.parent / "skema"
NAMA = {"butir": "butir.schema.json", "perubahan": "perubahan.schema.json", "pasangan": "pasangan.schema.json"}


def muat_skema(nama: str) -> dict:
    return json.loads((DIR / NAMA[nama]).read_text(encoding="utf-8"))


def galat(obj, nama: str) -> list:
    """Daftar pesan galat; kosong berarti valid."""
    v = Draft202012Validator(muat_skema(nama))
    return [f"{'/'.join(map(str, e.path)) or '(akar)'}: {e.message}" for e in sorted(v.iter_errors(obj), key=lambda e: list(map(str, e.path)))]
