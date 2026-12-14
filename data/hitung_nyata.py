"""Metrik A dan D pada set nyata (docs/PROTOKOL.md bagian 5), memakai aturan pencocokan hitung_f1.py.

Pemakaian: python data/hitung_nyata.py hasil-a.json hasil-d.json
Keluaran: TP, FP, FN, presisi, recall, F1 dengan interval Wilson 95%, rincian per pasangan, dan
jumlah peringatan pada pasangan berkunci kosong (alarm palsu). Kunci set ini disusun Claude, bukan
pelabel manusia mandiri; angka dibaca sebagai indikatif.
"""
import json
import sys
from math import sqrt

from hitung_f1 import hitung_pasangan, muat, muat_prediksi, pilih, rasio

KUNCI_NYATA = "data/nyata/pasangan-nyata.json"


def wilson(k, n, z=1.96):
    if n == 0:
        return (0.0, 0.0)
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (max(0.0, c - h), min(1.0, c + h))


def hitung(pred, kf, pasangan):
    tp = fp = fn = tolak = 0
    per = {}
    for pas in pasangan:
        ps, dt = pilih(pred.get(pas["id_pasangan"], []), kf)
        a, b, c = hitung_pasangan(pas["kunci"], ps)
        tp, fp, fn, tolak = tp + a, fp + b, fn + c, tolak + dt
        per[pas["id_pasangan"]] = {"kunci": len(pas["kunci"]), "prediksi": len(ps), "tp": a, "fp": b, "fn": c}
    pr, rc, f1 = rasio(tp, fp, fn)
    return {"tp": tp, "fp": fp, "fn": fn, "presisi": pr, "recall": rc, "f1": f1,
            "wilson_presisi": wilson(tp, tp + fp), "wilson_recall": wilson(tp, tp + fn),
            "ditolak": tolak, "alarm_palsu_pasangan_kosong": sum(v["prediksi"] for k, v in per.items() if v["kunci"] == 0),
            "per_pasangan": per}


def main(argv):
    pasangan = muat(KUNCI_NYATA)
    hasil = {kf: hitung(muat_prediksi(argv[i]), kf, pasangan) for i, kf in ((1, "A"), (2, "D"))}
    for kf, h in hasil.items():
        print(f"{kf}: TP {h['tp']} FP {h['fp']} FN {h['fn']} | presisi {h['presisi']:.3f} {tuple(round(x, 3) for x in h['wilson_presisi'])}"
              f" recall {h['recall']:.3f} {tuple(round(x, 3) for x in h['wilson_recall'])} F1 {h['f1']:.3f}"
              f" | ditolak {h['ditolak']} | alarm pada pasangan berkunci kosong {h['alarm_palsu_pasangan_kosong']}")
        for pid, v in h["per_pasangan"].items():
            print(f"   {pid}: kunci {v['kunci']} prediksi {v['prediksi']} TP {v['tp']} FP {v['fp']} FN {v['fn']}")
    return 0


if __name__ == "__main__":
    sys.path.insert(0, __file__.rsplit("/", 1)[0])
    sys.exit(main(sys.argv))
