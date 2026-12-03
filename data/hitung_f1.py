"""Hitung presisi, recall, dan F1 deteksi perubahan untuk konfigurasi A dan D.

Pemakaian:
    python3 data/hitung_f1.py hasil-a.json hasil-d.json
    python3 data/hitung_f1.py hasil-a.json hasil-d.json --png data/hasil-f1.png --json data/hasil-f1.json
    python3 data/hitung_f1.py --uji        # uji bawaan: prediksi sempurna dan kosong

Aturan pencocokan (diputuskan tim, jangan diubah setelah hasil keluar):
1. Satu prediksi cocok dengan satu kunci bila jenisnya sama, kutipan lama
   tumpang tindih, dan kutipan baru tumpang tindih. Tumpang tindih memakai
   fungsi norm dan tumpang dari hitung_kesepakatan.py (satu kutipan memuat yang
   lain setelah dinormalisasi, minimal 15 karakter, kosong cocok dengan kosong).
2. TP = prediksi yang cocok. FP = prediksi yang tidak cocok kunci mana pun.
   FN = kunci yang tidak ketemu prediksi.
3. F1 mikro, digabung dari semua pasangan sintetis. Pasangan NDC dilaporkan
   terpisah. ndc-2016-2021 berkunci kosong: hanya jumlah prediksi, tanpa F1.
4. Konfigurasi A: semua keluaran dihitung sebagai prediksi. Konfigurasi D:
   hanya status terverifikasi dan perlu_ditinjau. Yang ditolak dilaporkan
   jumlahnya terpisah dan tidak dihitung FP.

Dua berkas hasil, keluaran `python -m radar.alur jalankan ... --konfig A|D --keluar berkas.json`:
baris konfigurasi A diambil dari berkas pertama, baris konfigurasi D dari berkas kedua.
Tiap berkas adalah dict per pasangan: {"sint-01": {"perubahan": [...], ...}, ...}.
Bentuk lain yang tetap diterima: {"sint-01": [perubahan, ...]} dan
[{"id_pasangan": "sint-01", "perubahan": [...]}, ...].
Tiap perubahan berbentuk skema/perubahan.schema.json. Yang dibaca: jenis,
kutipan_lama, kutipan_baru, bukti.status. Perubahan berjenis
tidak_ada_perubahan_bermakna bukan prediksi dan dilewati.
Pasangan yang tidak ada di berkas prediksi dihitung tanpa prediksi.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hitung_kesepakatan import norm, tumpang  # noqa: E402,F401  (aturan yang sama dengan label manusia)

KUNCI_SINTETIS = "data/sintetis/pasangan.json"
KUNCI_NDC = "data/ndc/pasangan-ndc.json"
TIDAK_ADA = "tidak_ada_perubahan_bermakna"
STATUS_D = ("terverifikasi", "perlu_ditinjau")
KUNCI_KOSONG_HANYA_LAPOR = "ndc-2016-2021"


def muat(path):
    with open(path, encoding="utf-8") as f:
        d = json.load(f)
    return [d] if isinstance(d, dict) and "id_pasangan" in d else d


def muat_prediksi(path):
    with open(path, encoding="utf-8") as f:
        d = json.load(f)
    if isinstance(d, list):
        d = {x["id_pasangan"]: x["perubahan"] for x in d}
    d = {k: (v["perubahan"] if isinstance(v, dict) else v) for k, v in d.items()}
    return {k: [p for p in v if p.get("jenis") != TIDAK_ADA] for k, v in d.items()}


def cocok(pred, k):
    return (pred.get("jenis") == k["jenis"]
            and tumpang(pred.get("kutipan_lama"), k["kutipan_lama"])
            and tumpang(pred.get("kutipan_baru"), k["kutipan_baru"]))


def hitung_pasangan(kunci, preds):
    """Pencocokan satu-satu: tiap kunci mengambil prediksi pertama yang belum terpakai."""
    pakai, tp = set(), 0
    for k in kunci:
        for i, p in enumerate(preds):
            if i not in pakai and cocok(p, k):
                pakai.add(i)
                tp += 1
                break
    return tp, len(preds) - tp, len(kunci) - tp


def pilih(preds, konfigurasi):
    """Kembalikan (prediksi yang dihitung, jumlah ditolak yang dilaporkan terpisah)."""
    ditolak = sum(1 for p in preds if p.get("bukti", {}).get("status") == "ditolak")
    if konfigurasi == "A":
        return list(preds), ditolak
    return [p for p in preds if p.get("bukti", {}).get("status") in STATUS_D], ditolak


def rasio(tp, fp, fn):
    pr = tp / (tp + fp) if tp + fp else 0.0
    rc = tp / (tp + fn) if tp + fn else 0.0
    f1 = 2 * pr * rc / (pr + rc) if pr + rc else 0.0
    return pr, rc, f1


def evaluasi(hasil_a, hasil_d, sintetis, ndc):
    hasil = {"jumlah_sintetis": len(sintetis), "jumlah_ndc": len(ndc), "konfigurasi": {}, "ndc": {}, "sint-10": {}}
    for kf in ("A", "D"):
        prediksi = hasil_a if kf == "A" else hasil_d
        tp = fp = fn = ditolak = 0
        per = {}
        for pas in sintetis:
            ps, dt = pilih(prediksi.get(pas["id_pasangan"], []), kf)
            a, b, c = hitung_pasangan(pas["kunci"], ps)
            tp, fp, fn, ditolak = tp + a, fp + b, fn + c, ditolak + dt
            per[pas["id_pasangan"]] = {"tp": a, "fp": b, "fn": c, "prediksi": len(ps)}
        pr, rc, f1 = rasio(tp, fp, fn)
        hasil["konfigurasi"][kf] = {"tp": tp, "fp": fp, "fn": fn, "presisi": pr, "recall": rc, "f1": f1,
                                    "ditolak_dilaporkan_terpisah": ditolak, "per_pasangan": per}
        for pas in ndc:
            ps, dt = pilih(prediksi.get(pas["id_pasangan"], []), kf)
            if pas["id_pasangan"] == KUNCI_KOSONG_HANYA_LAPOR:
                hasil["ndc"].setdefault(pas["id_pasangan"], {})[kf] = {"prediksi": len(ps), "ditolak": dt}
            else:
                a, b, c = hitung_pasangan(pas["kunci"], ps)
                pr2, rc2, f2 = rasio(a, b, c)
                hasil["ndc"].setdefault(pas["id_pasangan"], {})[kf] = {
                    "tp": a, "fp": b, "fn": c, "presisi": pr2, "recall": rc2, "f1": f2, "ditolak": dt}
        ps10, _ = pilih(prediksi.get("sint-10", []), kf)
        hasil["sint-10"][kf] = len(ps10)
    return hasil


def cetak(h):
    print(f"Pasangan sintetis: {h['jumlah_sintetis']}. Pasangan NDC: {h['jumlah_ndc']} (dilaporkan terpisah).")
    print("\nF1 mikro, gabungan pasangan sintetis")
    print("konfigurasi  TP  FP  FN  presisi  recall     F1   ditolak (terpisah)")
    for kf in ("A", "D"):
        c = h["konfigurasi"][kf]
        print(f"{kf:>11} {c['tp']:>3} {c['fp']:>3} {c['fn']:>3} {c['presisi']:>8.3f} {c['recall']:>7.3f} {c['f1']:>6.3f} {c['ditolak_dilaporkan_terpisah']:>8}")
    print("\nPerubahan palsu pada sint-10 (jumlah prediksi, seharusnya 0)")
    print(f"  A: {h['sint-10']['A']}   D: {h['sint-10']['D']}")
    print("\nPasangan NDC (terpisah)")
    for pid, v in h["ndc"].items():
        for kf in ("A", "D"):
            r = v[kf]
            if "f1" in r:
                print(f"  {pid} {kf}: TP {r['tp']} FP {r['fp']} FN {r['fn']} presisi {r['presisi']:.3f} recall {r['recall']:.3f} F1 {r['f1']:.3f} ditolak {r['ditolak']}")
            else:
                print(f"  {pid} {kf}: {r['prediksi']} prediksi, tanpa F1 (kunci kosong, uji kewarasan), ditolak {r['ditolak']}")


def gambar(h, path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    nama = ["Precision", "Recall", "F1"]
    kunci = ["presisi", "recall", "f1"]
    a = [h["konfigurasi"]["A"][k] for k in kunci]
    d = [h["konfigurasi"]["D"][k] for k in kunci]
    fig, ax = plt.subplots(figsize=(6.4, 4), dpi=200)
    x = range(3)
    lebar = 0.36
    b1 = ax.bar([i - lebar / 2 for i in x], a, lebar, label="A (model only)", color="#6b7a8f")
    b2 = ax.bar([i + lebar / 2 for i in x], d, lebar, label="D (full pipeline)", color="#1f6f5c")
    for bars in (b1, b2):
        for r in bars:
            ax.text(r.get_x() + r.get_width() / 2, r.get_height() + 0.015, f"{r.get_height():.3f}", ha="center", fontsize=9)
    ax.set_xticks(list(x))
    ax.set_xticklabels(nama)
    ax.set_ylim(0, 1.12)
    ax.set_ylabel("Score (micro-averaged)")
    ax.set_title(f"Configurations A and D on {h['jumlah_sintetis']} synthetic pairs")
    ax.legend(frameon=False, loc="upper center", bbox_to_anchor=(0.5, -0.1), ncol=2)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(path)


def uji():
    sintetis, ndc = muat(KUNCI_SINTETIS), muat(KUNCI_NDC)
    sempurna = {}
    for pas in sintetis + ndc:
        sempurna[pas["id_pasangan"]] = [
            {"jenis": k["jenis"], "kutipan_lama": k["kutipan_lama"], "kutipan_baru": k["kutipan_baru"],
             "bukti": {"status": "terverifikasi"}} for k in pas["kunci"]]
    h1 = evaluasi(sempurna, sempurna, sintetis, ndc)
    h2 = evaluasi({}, {}, sintetis, ndc)
    for kf in ("A", "D"):
        assert h1["konfigurasi"][kf]["f1"] == 1.0, (kf, h1["konfigurasi"][kf])
        assert h1["konfigurasi"][kf]["fp"] == 0 and h1["konfigurasi"][kf]["fn"] == 0
        assert h2["konfigurasi"][kf]["f1"] == 0.0, (kf, h2["konfigurasi"][kf])
    print("Uji prediksi sempurna: F1 A = %.3f, F1 D = %.3f" % (h1["konfigurasi"]["A"]["f1"], h1["konfigurasi"]["D"]["f1"]))
    print("Uji prediksi kosong:   F1 A = %.3f, F1 D = %.3f" % (h2["konfigurasi"]["A"]["f1"], h2["konfigurasi"]["D"]["f1"]))
    print("Uji lolos")


def main(argv):
    if "--uji" in argv:
        uji()
        return 0
    args = [a for a in argv if not a.startswith("--")]
    opsi = {}
    for i, a in enumerate(argv):
        if a in ("--png", "--json") and i + 1 < len(argv):
            opsi[a] = argv[i + 1]
            args = [x for x in args if x != argv[i + 1]]
    if len(args) != 2:
        print(__doc__)
        return 2
    h = evaluasi(muat_prediksi(args[0]), muat_prediksi(args[1]), muat(KUNCI_SINTETIS), muat(KUNCI_NDC))
    cetak(h)
    if "--json" in opsi:
        with open(opsi["--json"], "w", encoding="utf-8") as f:
            json.dump(h, f, indent=2, ensure_ascii=False)
    if "--png" in opsi:
        gambar(h, opsi["--png"])
        print(f"\nGrafik: {opsi['--png']}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
