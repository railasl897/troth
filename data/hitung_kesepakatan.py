"""Hitung persen kesepakatan per pasangan antara kunci dan lembar jawab manusia.

Pemakaian:
    python3 data/hitung_kesepakatan.py data/sintetis/pasangan.json lembar-jawab-nezsya.csv

Aturan (sesuai arahan Rifa):
- Satu butir kunci dianggap cocok dengan satu baris label bila jenisnya sama
  dan kutipannya tumpang tindih. Kutipan tumpang tindih bila salah satu
  memuat yang lain (huruf besar kecil diabaikan) dan yang lebih pendek
  paling sedikit MIN_TUMPANG karakter (15), supaya potongan kecil tidak
  dianggap cocok. Dua null cocok, null dengan teks tidak cocok.
- Persen pasangan = butir cocok / max(jumlah butir kunci, jumlah baris label).
- Pasangan tanpa kunci: 100 bila tidak ada label perubahan, selain itu 0.
- Kappa tidak dihitung (terlalu sedikit pasangan).

Kolom CSV: pasangan,jenis,kutipan_lama,kutipan_baru,ragu
Berkas dari Excel (BOM, pembatas titik koma) dapat dibaca.
Jenis untuk pasangan tanpa perubahan: tidak ada perubahan bermakna
"""
import csv
import json
import sys
from collections import defaultdict

TIDAK_ADA = "tidak ada perubahan bermakna"
MIN_TUMPANG = 15


def norm(x):
    if x is None:
        return None
    x = x.strip()
    if x == "" or x.lower() == "null":
        return None
    return x.lower()


def tumpang(a, b):
    a, b = norm(a), norm(b)
    if a is None and b is None:
        return True
    if a is None or b is None:
        return False
    if min(len(a), len(b)) < MIN_TUMPANG:
        return False
    return a in b or b in a


def main(kunci_path, csv_path):
    kunci = json.load(open(kunci_path, encoding="utf-8"))
    if isinstance(kunci, dict):
        kunci = [kunci]
    label = defaultdict(list)
    # utf-8-sig membuang BOM dari Excel. Pembatas ditentukan dari baris header:
    # titik koma (Excel lokal Indonesia) bila ada titik koma dan tidak ada koma.
    with open(csv_path, encoding="utf-8-sig", newline="") as f:
        header = f.readline()
        f.seek(0)
        delim = ";" if (";" in header and "," not in header) else ","
        reader = csv.DictReader(f, delimiter=delim)
        kolom = [(c or "").strip().lower() for c in (reader.fieldnames or [])]
        if "pasangan" not in kolom:
            sys.exit(f"Kolom 'pasangan' tidak ditemukan. Kolom terbaca: {kolom}")
        for r in reader:
            r = {(k or "").strip().lower(): (v or "") for k, v in r.items() if k is not None}
            if not r.get("pasangan", "").strip():
                continue
            label[r["pasangan"].strip()].append(r)
    hasil = []
    for pas in kunci:
        pid = pas["id_pasangan"]
        if pid not in label:
            continue
        baris = [r for r in label[pid] if r["jenis"].strip().lower() != TIDAK_ADA]
        if not pas["kunci"]:
            pct = 100.0 if not baris else 0.0
            cocok = 0
        else:
            pakai, cocok = set(), 0
            for k in pas["kunci"]:
                for i, r in enumerate(baris):
                    if i in pakai:
                        continue
                    if (r["jenis"].strip() == k["jenis"]
                            and tumpang(r["kutipan_lama"], k["kutipan_lama"])
                            and tumpang(r["kutipan_baru"], k["kutipan_baru"])):
                        pakai.add(i)
                        cocok += 1
                        break
            pct = 100.0 * cocok / max(len(pas["kunci"]), len(baris))
        ragu = sum(1 for r in label[pid] if r.get("ragu", "").strip().lower() in ("ya", "y", "1", "true", "x"))
        hasil.append((pid, pct, cocok, len(pas["kunci"]), len(baris), ragu))
    for pid, pct, c, nk, nl, ragu in hasil:
        print(f"{pid}: {pct:.0f}% (cocok {c}, kunci {nk}, label {nl}, ragu {ragu})")
    if hasil:
        print(f"rata-rata: {sum(h[1] for h in hasil) / len(hasil):.0f}% dari {len(hasil)} pasangan")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print(__doc__)
        sys.exit(2)
    main(sys.argv[1], sys.argv[2])
