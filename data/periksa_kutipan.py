"""Periksa berkas pasangan: setiap kutipan kunci harus muncul persis di berkasnya.

Pemakaian (dari akar repo):
    python3 data/periksa_kutipan.py data/sintetis/pasangan.json data/ndc/pasangan-ndc.json

Ini pemeriksa sementara buatan Noval. Bukan pengganti radar.validasi.
"""
import json
import pathlib
import sys

JENIS = {"dihapus", "ditambahkan", "nilai_berubah", "tenggat_bergeser",
         "kewajiban_berubah", "dasar_berubah", "cakupan_berubah"}
SUMBER = {"publik", "sintetis"}


def main(paths):
    galat, peringatan, total = [], [], 0
    for p in paths:
        data = json.loads(pathlib.Path(p).read_text(encoding="utf-8"))
        if isinstance(data, dict):
            data = [data]
        for pas in data:
            total += 1
            pid = pas.get("id_pasangan", "?")
            if pas.get("sumber") not in SUMBER:
                galat.append(f"{pid}: sumber harus salah satu dari {sorted(SUMBER)}")
            teks = {}
            for fld in ("berkas_lama", "berkas_baru"):
                f = pathlib.Path(pas[fld])
                if not f.exists():
                    galat.append(f"{pid}: {fld} tidak ada: {pas[fld]}")
                    teks[fld] = ""
                else:
                    teks[fld] = f.read_text(encoding="utf-8")
            for k in pas["kunci"]:
                j = k.get("jenis")
                if j not in JENIS:
                    galat.append(f"{pid}: jenis tidak dikenal: {j}")
                if j == "dihapus" and k.get("kutipan_baru") is not None:
                    galat.append(f"{pid}: dihapus harus kutipan_baru null")
                if j == "ditambahkan" and k.get("kutipan_lama") is not None:
                    galat.append(f"{pid}: ditambahkan harus kutipan_lama null")
                if j not in ("dihapus", "ditambahkan"):
                    for fld in ("kutipan_lama", "kutipan_baru"):
                        if k.get(fld) is None:
                            galat.append(f"{pid}: {j} butuh {fld}")
                for fld, berkas in (("kutipan_lama", "berkas_lama"), ("kutipan_baru", "berkas_baru")):
                    q = k.get(fld)
                    if q is None:
                        continue
                    c = teks[berkas].count(q)
                    if c == 0:
                        galat.append(f"{pid}: {fld} tidak muncul persis di {pas[berkas]}: {q!r}")
                    elif c > 1:
                        peringatan.append(f"{pid}: {fld} muncul {c} kali di {pas[berkas]}: {q!r}")
    for w in peringatan:
        print("PERINGATAN", w)
    for e in galat:
        print("GALAT", e)
    print(f"{total} pasangan diperiksa, {len(galat)} galat, {len(peringatan)} peringatan")
    return 1 if galat else 0


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(2)
    sys.exit(main(sys.argv[1:]))
