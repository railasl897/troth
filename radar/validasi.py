"""Validasi berkas JSON terhadap kontrak: python -m radar.validasi data/contoh/*.json

Nama skema ditebak dari nama berkas (butir, perubahan, atau pasangan). Satu berkas
boleh berisi satu objek atau daftar objek.
"""
import json
import sys
from pathlib import Path

from .skema import NAMA, galat


def main(argv) -> int:
    gagal = 0
    for p in map(Path, argv):
        galat_berkas = 0
        nama = next((k for k in NAMA if k in p.stem.lower()), None)
        if nama is None:
            print(f"LEWAT  {p}: nama berkas tidak memuat butir, perubahan, atau pasangan")
            continue
        data = json.loads(p.read_text(encoding="utf-8"))
        for i, obj in enumerate(data if isinstance(data, list) else [data]):
            pesan = galat(obj, nama)
            for m in pesan:
                print(f"GALAT  {p} [{i}] {m}")
            galat_berkas += len(pesan)
        gagal += galat_berkas
        print(f"OK     {p}" if not galat_berkas else f"GAGAL  {p}")
    return 1 if gagal else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
