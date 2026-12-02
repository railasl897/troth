"""Alur Troth ujung ke ujung: pemecah, extract, perkaya, penjajar, pembanding, bukti.

Satu fungsi per tahap, dirangkai di `analisis_pasangan`. Model dipanggil lewat adaptor
(`radar.model.Adaptor`): `extract` per butir, `judge_match` hanya untuk zona abu-abu penjajaran,
`judge_support` per perubahan (konfigurasi D). Jenis perubahan, angka, dan tanggal tetap
diputuskan kode.

Konfigurasi evaluasi:
  A  LLM saja (`analisis_llm_saja`), tanpa kode lain.
  B  extract + perkaya + penjajar + pembanding. Tanpa pemeriksa bukti.
  C  B + kutipan harus ada persis di dokumen (tanpa penilai).
  D  C + penilai dukungan (`judge_support`) dan abstain.

Urutan merekam cache (docs/MODEL.md): `ekstrak`, lalu `penjajaran` (offline, tanpa panggilan
model), lalu `jalankan` (memanggil judge_match dan judge_support).

    python -m radar.alur ekstrak data/sintetis/pasangan.json data/ndc/pasangan-ndc.json
    python -m radar.alur penjajaran data/sintetis/pasangan.json
    python -m radar.alur jalankan data/sintetis/pasangan.json --konfig D --keluar hasil-d.json
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Optional

from .bukti import lengkapi_bukti
from .model import EkstraksiGagal, ModelGalat, adaptor as adaptor_bawaan
from .pembanding import susun_perubahan
from .pemecah import pecah_butir
from .penjajar import AMBANG_ATAS, AMBANG_BAWAH, jajarkan
from .perkaya import perkaya

ROOT = Path(__file__).resolve().parent.parent
KONFIG = ("A", "B", "C", "D")
RAGU = {"en": "Matching the old and new items was uncertain, so this change needs review.",
        "id": "Pemasangan butir lama dan baru tidak pasti, jadi perubahan ini perlu ditinjau."}


def ekstrak_dokumen(teks: str, versi: str, awalan: str, bahasa: str, adaptor, gagal: Optional[list] = None) -> list:
    """Pecah dokumen, ekstrak tiap butir. Butir yang bukan komitmen dibuang. Butir yang gagal
    diekstrak (keluaran model rusak dua kali) dicatat di `gagal` dan dilewati."""
    hasil = []
    for b in pecah_butir(teks, versi, awalan):
        try:
            x = adaptor.extract(b["teks"], bahasa, id_butir=b["id"], versi=versi, halaman=b["halaman"])
        except EkstraksiGagal as e:
            if gagal is None:
                raise
            gagal.append({"id": b["id"], "alasan": str(e)})
            continue
        if x is not None:
            hasil.append(x)
    return hasil


def analisis_pasangan(teks_lama: str, teks_baru: str, bahasa: str, konfig: str = "D", adaptor=None,
                      keluaran: str = "en", versi_lama: str = "v1", versi_baru: str = "v2",
                      tanpa_hakim: bool = False, ambang_atas: float = AMBANG_ATAS,
                      ambang_bawah: float = AMBANG_BAWAH) -> dict:
    """Jalankan satu pasangan dokumen. Hasil: {"konfig", "perubahan", "butir_lama", "butir_baru",
    "ragu", "ditanya", "gagal"}. tanpa_hakim=True: zona abu-abu tidak ditanyakan (tanpa panggilan model)."""
    if konfig not in KONFIG:
        raise ValueError(f"konfig harus salah satu dari {KONFIG}")
    a = adaptor or adaptor_bawaan()
    if konfig == "A":
        return {"konfig": "A", "perubahan": a.analisis_llm_saja(teks_lama, teks_baru, bahasa),
                "butir_lama": [], "butir_baru": [], "ragu": [], "ditanya": 0, "gagal": []}
    gagal: list = []
    lama = [perkaya(b, bahasa, keluaran=keluaran) for b in ekstrak_dokumen(teks_lama, versi_lama, "v1", bahasa, a, gagal)]
    baru = [perkaya(b, bahasa, keluaran=keluaran) for b in ekstrak_dokumen(teks_baru, versi_baru, "v2", bahasa, a, gagal)]
    penj = jajarkan(lama, baru, hakim=None if tanpa_hakim else a.judge_match,
                    ambang_atas=ambang_atas, ambang_bawah=ambang_bawah)
    perubahan = susun_perubahan(penj.pasangan, penj.lama_tanpa_pasangan, penj.baru_tanpa_pasangan,
                                bahasa=bahasa, keluaran=keluaran)
    id_ragu = {b["id"] for pas in penj.ragu for b in pas}
    for p in perubahan:  # pemasangan tidak pasti: jangan tampil sebagai dihapus atau ditambahkan yang pasti
        if p["jenis"] in ("dihapus", "ditambahkan") and (p["butir_lama"] or p["butir_baru"]) in id_ragu:
            p["detail"] = {**p["detail"], "perlu_ditinjau": RAGU[keluaran]}
    if konfig in ("C", "D"):
        penilai = a.judge_support if konfig == "D" else None
        perubahan = [lengkapi_bukti(p, teks_lama, teks_baru, penilai, keluaran) for p in perubahan]
    return {"konfig": konfig, "perubahan": perubahan, "butir_lama": lama, "butir_baru": baru,
            "ragu": [[x["id"], y["id"]] for x, y in penj.ragu], "ditanya": penj.ditanya, "gagal": gagal}


def _pasangan(berkas: list, hanya: Optional[set]) -> list:
    hasil = []
    for nama in berkas:
        data = json.loads((ROOT / nama).read_text(encoding="utf-8")) if not Path(nama).is_absolute() \
            else json.loads(Path(nama).read_text(encoding="utf-8"))
        for p in data if isinstance(data, list) else [data]:
            if hanya and p["id_pasangan"] not in hanya:
                continue
            baca = lambda f: (ROOT / f).read_text(encoding="utf-8")
            hasil.append((p["id_pasangan"], p["bahasa"], baca(p["berkas_lama"]), baca(p["berkas_baru"])))
    return hasil


def _main(argv: list) -> int:
    ap = argparse.ArgumentParser(prog="python -m radar.alur")
    ap.add_argument("perintah", choices=["ekstrak", "penjajaran", "jalankan"])
    ap.add_argument("berkas", nargs="+", help="berkas pasangan (data/sintetis/pasangan.json, dst.)")
    ap.add_argument("--konfig", default="D", choices=KONFIG)
    ap.add_argument("--hanya", help="id pasangan dipisah koma")
    ap.add_argument("--keluar", help="berkas JSON hasil (perintah jalankan)")
    ap.add_argument("--keluaran", default="en", choices=["en", "id"], help="bahasa langkah dan alasan")
    arg = ap.parse_args(argv)
    a = adaptor_bawaan()
    print(f"mode={a.k.mode} model={a.k.model_ekstraksi} cache={a.k.cache} entri awal={a.cache.ukuran()}")
    semua = {}
    for pid, bahasa, lama, baru in _pasangan(arg.berkas, set(arg.hanya.split(",")) if arg.hanya else None):
        if arg.perintah == "ekstrak":
            gagal: list = []
            n1 = len(ekstrak_dokumen(lama, "v1", "v1", bahasa, a, gagal))
            n2 = len(ekstrak_dokumen(baru, "v2", "v2", bahasa, a, gagal))
            print(f"{pid}: butir lama {n1}, butir baru {n2}, gagal {len(gagal)}")
            continue
        h = analisis_pasangan(lama, baru, bahasa, arg.konfig, a, arg.keluaran, tanpa_hakim=arg.perintah == "penjajaran")
        if arg.perintah == "penjajaran":
            print(f"{pid}: perubahan {len(h['perubahan'])}, zona abu-abu (calon judge_match) {len(h['ragu'])}, gagal {len(h['gagal'])}")
        else:
            semua[pid] = h
            ditolak = sum(1 for p in h["perubahan"] if p.get("bukti", {}).get("status") == "ditolak")
            print(f"{pid}: perubahan {len(h['perubahan'])}, ditolak {ditolak}, judge_match {h['ditanya']}, ragu {len(h['ragu'])}, gagal {len(h['gagal'])}")
    print(f"entri akhir={a.cache.ukuran()}")
    if arg.perintah == "jalankan" and arg.keluar:
        Path(arg.keluar).write_text(json.dumps(semua, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print("ditulis", arg.keluar)
    return 0


if __name__ == "__main__":
    try:
        sys.exit(_main(sys.argv[1:]))
    except ModelGalat as e:
        print(f"{type(e).__name__}: {e}")
        sys.exit(1)
