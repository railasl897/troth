"""Hitung kesepakatan dan kappa Cohen antara dua pelabel manusia (docs/PROTOKOL.md bagian 5).

Pemakaian:
    python data/hitung_kappa.py kunci-a.csv kunci-b.csv
    python data/hitung_kappa.py --uji

Masukan: dua CSV berformat sama dengan data/lembar-jawab-nezsya-gabungan.csv
(kolom pasangan,jenis,kutipan_lama,kutipan_baru,ragu). BOM dan pembatas titik koma dapat dibaca,
dengan aturan yang sama seperti data/hitung_kesepakatan.py. norm, tumpang, MIN_TUMPANG, dan TIDAK_ADA
diimpor dari sana (tidak disalin), jadi aturan kutipan tumpang tindih tetap satu.

Cara hitung:
1. Per pasangan, baris A dan B dicocokkan satu-satu bila KEDUANYA, kutipan_lama dan kutipan_baru,
   tumpang tindih (minimal MIN_TUMPANG karakter, seperti di hitung_kesepakatan.py).
   Jenis tidak menentukan sah-tidaknya pencocokan. Jenis hanya dipakai untuk urutan: lewat pertama
   memasangkan baris yang jenisnya sama, lewat kedua memasangkan sisanya tanpa melihat jenis.
   Tujuannya supaya hasil tidak bergantung pada urutan baris bila satu kalimat dilabeli dua jenis.
   Pengecualian: ini tidak berlaku bila salah satu kutipan_baru kosong. Kalau A melabeli satu kalimat
   "dihapus" (kutipan_baru kosong) dan B melabelinya "nilai_berubah" (kutipan_baru terisi),
   tumpang(kosong, terisi) salah, sehingga keduanya tidak cocok dan dihitung dua butir, (dihapus,
   tidak ditemukan) dan (tidak ditemukan, nilai_berubah), bukan satu pasangan. Hal yang sama berlaku
   untuk "tidak ada perubahan bermakna" lawan perubahan nyata.
2. Pasangan yang cocok menjadi (jenis A, jenis B). Baris tanpa pasangan menjadi (jenis, "tidak ditemukan").
   Baris berjenis "tidak ada perubahan bermakna" ikut dihitung sebagai butir (kutipannya kosong, jadi dua
   baris seperti itu pada pasangan yang sama saling cocok). Ini berbeda dari hitung_kesepakatan.py yang
   membuangnya, karena di sini pelabel memang membuat keputusan "tidak ada perubahan".
3. Kesepakatan po = butir dengan jenis sama / semua butir. Kappa = (po - pe) / (1 - pe), pe = kesepakatan
   kebetulan dari marginal tiap kategori, termasuk kategori "tidak ditemukan".
4. Butir ragu tetap dihitung; jumlahnya dilaporkan per berkas.

Kutipan tak kosong yang lebih pendek dari MIN_TUMPANG tidak pernah cocok (aturan yang sama dengan
hitung_kesepakatan.py); jumlahnya dilaporkan.

Hitungan tangan untuk --uji (lihat uji()):
  Berkas A punya 6 baris: kewajiban_berubah, tenggat_bergeser, nilai_berubah, dihapus (pasangan p1),
  cakupan_berubah, ditambahkan (pasangan p2). Berkas B = A dengan SATU jenis diubah (baris 3: nilai_berubah
  menjadi dasar_berubah) dan SATU baris dihapus (baris 6, ditambahkan).
  Butir: 5 pasangan cocok + 1 baris A tanpa pasangan = 6.
  Pasangan jenis (A, B): (kew,kew) (tenggat,tenggat) (nilai,dasar) (dihapus,dihapus) (cakupan,cakupan)
  (ditambahkan,tidak ditemukan). Sama jenis: 4 dari 6, jadi po = 4/6 = 0,6667.
  Marginal A: kew, tenggat, nilai, dihapus, cakupan, ditambahkan, masing-masing 1/6.
  Marginal B: kew, tenggat, dasar, dihapus, cakupan, tidak ditemukan, masing-masing 1/6.
  Kategori yang ada di keduanya: kew, tenggat, dihapus, cakupan (4 kategori), jadi
  pe = 4 x (1/6 x 1/6) = 4/36 = 1/9 = 0,1111.
  kappa = (2/3 - 1/9) / (1 - 1/9) = (5/9) / (8/9) = 5/8 = 0,625.
"""
import csv
import os
import sys
import tempfile
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hitung_kesepakatan import MIN_TUMPANG, TIDAK_ADA, norm, tumpang  # noqa: E402

TIDAK_DITEMUKAN = "tidak ditemukan"
MIN_BUTIR = 30
RAGU_YA = ("ya", "y", "1", "true", "x")
KOLOM_WAJIB = ("pasangan", "jenis", "kutipan_lama", "kutipan_baru")


def baca(path):
    """Baca satu CSV label. Aturan BOM dan pembatas sama dengan hitung_kesepakatan.main."""
    with open(path, encoding="utf-8-sig", newline="") as f:
        header = f.readline()
        f.seek(0)
        delim = ";" if (";" in header and "," not in header) else ","
        reader = csv.DictReader(f, delimiter=delim)
        kolom = [(c or "").strip().lower() for c in (reader.fieldnames or [])]
        hilang = [k for k in KOLOM_WAJIB if k not in kolom]
        if hilang:
            sys.exit(f"{path}: kolom {hilang} tidak ditemukan. Kolom terbaca: {kolom}")
        baris = []
        for r in reader:
            r = {(k or "").strip().lower(): (v or "") for k, v in r.items() if k is not None}
            if not r.get("pasangan", "").strip():
                continue
            baris.append(r)
    return baris


def _jenis(r):
    return r["jenis"].strip().lower() or "(jenis kosong)"


def _cocok(a, b):
    return tumpang(a["kutipan_lama"], b["kutipan_lama"]) and tumpang(a["kutipan_baru"], b["kutipan_baru"])


def pasangkan(a, b):
    """Satu pasangan dokumen. Kembalikan (daftar (jenis_a, jenis_b), jumlah_ambigu)."""
    sisa_a, sisa_b, hasil, ambigu = list(range(len(a))), list(range(len(b))), [], 0
    for syarat_jenis in (True, False):
        belum = []
        for i in sisa_a:
            kand = [j for j in sisa_b if _cocok(a[i], b[j]) and (not syarat_jenis or _jenis(a[i]) == _jenis(b[j]))]
            if not syarat_jenis and len(kand) > 1:
                ambigu += 1
            if kand:
                sisa_b.remove(kand[0])
                hasil.append((_jenis(a[i]), _jenis(b[kand[0]])))
            else:
                belum.append(i)
        sisa_a = belum
    hasil += [(_jenis(a[i]), TIDAK_DITEMUKAN) for i in sisa_a]
    hasil += [(TIDAK_DITEMUKAN, _jenis(b[j])) for j in sisa_b]
    return hasil, ambigu


def kappa_cohen(pasang):
    """Kembalikan (po, pe, kappa). kappa None bila tidak terdefinisi (pe = 1 dan po < 1, atau tanpa butir)."""
    n = len(pasang)
    if n == 0:
        return None, None, None
    po = sum(1 for x, y in pasang if x == y) / n
    ca, cb = Counter(x for x, _ in pasang), Counter(y for _, y in pasang)
    pe = sum(ca[k] * cb[k] for k in ca) / (n * n)
    if pe >= 1:
        return po, pe, (1.0 if po == 1 else None)
    return po, pe, (po - pe) / (1 - pe)


def hitung(path_a, path_b):
    a, b = baca(path_a), baca(path_b)
    per_a, per_b = {}, {}
    for r in a:
        per_a.setdefault(r["pasangan"].strip(), []).append(r)
    for r in b:
        per_b.setdefault(r["pasangan"].strip(), []).append(r)
    pasang, ambigu = [], 0
    for pid in sorted(set(per_a) | set(per_b)):
        p, amb = pasangkan(per_a.get(pid, []), per_b.get(pid, []))
        pasang += p
        ambigu += amb
    po, pe, kappa = kappa_cohen(pasang)

    def ragu(rows):
        return sum(1 for r in rows if r.get("ragu", "").strip().lower() in RAGU_YA)

    def pendek(rows):
        n = 0
        for r in rows:
            for k in ("kutipan_lama", "kutipan_baru"):
                x = norm(r[k])
                if x is not None and len(x) < MIN_TUMPANG:
                    n += 1
        return n

    return {"n": len(pasang), "po": po, "pe": pe, "kappa": kappa, "pasang": pasang, "ambigu": ambigu,
            "baris_a": len(a), "baris_b": len(b), "ragu_a": ragu(a), "ragu_b": ragu(b),
            "pendek_a": pendek(a), "pendek_b": pendek(b),
            "hanya_a": sorted(set(per_a) - set(per_b)), "hanya_b": sorted(set(per_b) - set(per_a)),
            "pasangan_dok": len(set(per_a) | set(per_b))}


def cetak(h, nama_a, nama_b):
    n = h["n"]
    cocok = sum(1 for x, y in h["pasang"] if TIDAK_DITEMUKAN not in (x, y))
    print(f"Berkas A: {nama_a} ({h['baris_a']} baris, ragu {h['ragu_a']})")
    print(f"Berkas B: {nama_b} ({h['baris_b']} baris, ragu {h['ragu_b']})")
    print(f"Pasangan dokumen: {h['pasangan_dok']}")
    print(f"Jumlah butir: {n} (kutipan cocok {cocok}, hanya di A {sum(1 for _, y in h['pasang'] if y == TIDAK_DITEMUKAN)}, "
          f"hanya di B {sum(1 for x, _ in h['pasang'] if x == TIDAK_DITEMUKAN)})")
    if n == 0:
        print("Tidak ada butir, tidak ada yang dihitung.")
        return
    sama = sum(1 for x, y in h["pasang"] if x == y)
    print(f"Kesepakatan jenis: {100 * h['po']:.1f}% ({sama} dari {n} butir)")
    if h["kappa"] is None:
        print("Kappa Cohen: tidak terdefinisi (semua butir satu kategori dan tidak sepakat penuh)")
    else:
        print(f"Kappa Cohen: {h['kappa']:.3f} (kesepakatan kebetulan pe = {h['pe']:.3f})")
    print("Pasangan jenis (A -> B), '=' sepakat, 'x' beda:")
    for (x, y), c in sorted(Counter(h["pasang"]).items(), key=lambda kv: (-kv[1], kv[0])):
        print(f"  {'=' if x == y else 'x'} {x} -> {y}: {c}")
    if n < MIN_BUTIR:
        print(f"PERINGATAN: hanya {n} butir (kurang dari {MIN_BUTIR}). Kappa tidak stabil. Tulis apa adanya dan "
              "jangan dibulatkan menjadi klaim kuat (docs/PROTOKOL.md bagian 5).")
    if h["ambigu"]:
        print(f"PERINGATAN: {h['ambigu']} baris A tumpang tindih dengan lebih dari satu baris B pada lewat kedua "
              "(dipasangkan menurut urutan berkas). Periksa tangan.")
    for nama, k in (("A", "pendek_a"), ("B", "pendek_b")):
        if h[k]:
            print(f"PERINGATAN: berkas {nama} punya {h[k]} kutipan tak kosong lebih pendek dari {MIN_TUMPANG} karakter; "
                  "kutipan seperti itu tidak pernah cocok.")
    if h["hanya_a"] or h["hanya_b"]:
        print(f"PERINGATAN: pasangan hanya di A: {h['hanya_a']}; hanya di B: {h['hanya_b']}")


# ---------------------------------------------------------------- uji

_Q = {  # kutipan karangan, tiap satu >= 15 karakter dan tidak saling tumpang tindih
    1: ("Setiap unit kerja harus memilih pemasok", "Setiap unit kerja berupaya memilih pemasok"),
    2: ("Dinas Contoh akan memilah sampah pada 2028", "Dinas Contoh akan memilah sampah pada 2031"),
    3: ("Kota Fiktif menanam 100 pohon di taman", "Kota Fiktif menanam 300 pohon di taman"),
    4: ("Dinas Pesisir wajib memasang papan informasi", ""),
    5: ("Pemerintah Kabupaten Fiktif menurunkan emisi semua sektor", "Pemerintah Kabupaten Fiktif menurunkan emisi sektor energi"),
    6: ("", "Dinas Kesehatan akan membangun stasiun pemantau udara"),
}


def _tulis(path, baris, delim, bom):
    with open(path, "w", encoding="utf-8-sig" if bom else "utf-8", newline="") as f:
        w = csv.writer(f, delimiter=delim)
        w.writerow(["pasangan", "jenis", "kutipan_lama", "kutipan_baru", "ragu"])
        w.writerows(baris)


def uji():
    d = tempfile.mkdtemp()
    p = lambda n: os.path.join(d, n)  # noqa: E731
    jenis = {1: "kewajiban_berubah", 2: "tenggat_bergeser", 3: "nilai_berubah", 4: "dihapus",
             5: "cakupan_berubah", 6: "ditambahkan"}
    pas = {1: "p1", 2: "p1", 3: "p1", 4: "p1", 5: "p2", 6: "p2"}
    a = [[pas[i], jenis[i], _Q[i][0], _Q[i][1], "tidak"] for i in range(1, 7)]
    _tulis(p("a.csv"), a, ";", True)          # BOM dan titik koma
    _tulis(p("a-salinan.csv"), a, ",", False)  # sama persis, pembatas koma

    # (a) dua berkas sama persis: kappa 1.0
    h = hitung(p("a.csv"), p("a-salinan.csv"))
    assert h["n"] == 6 and abs(h["kappa"] - 1.0) < 1e-12 and abs(h["po"] - 1.0) < 1e-12, h

    # (b) satu jenis diubah (baris 3) dan satu baris dihapus (baris 6): kappa 5/8, po 4/6
    b = [r[:] for r in a]
    b[2][1] = "dasar_berubah"
    b = b[:5]
    _tulis(p("b.csv"), b, ",", False)
    h = hitung(p("a.csv"), p("b.csv"))
    assert h["n"] == 6, h["n"]
    assert abs(h["po"] - 4 / 6) < 1e-12 and abs(h["pe"] - 1 / 9) < 1e-12, (h["po"], h["pe"])
    assert abs(h["kappa"] - 5 / 8) < 1e-12, h["kappa"]
    assert h["pasang"].count(("ditambahkan", TIDAK_DITEMUKAN)) == 1

    # (c) satu kalimat dilabeli dua jenis, urutan baris dibalik: hasil tidak boleh bergantung pada urutan.
    # Hitungan tangan: 2 butir, keduanya sepakat, po = 1; dua kategori masing-masing 1/2 di A dan di B,
    # pe = 2 x (1/2 x 1/2) = 1/2; kappa = (1 - 1/2) / (1 - 1/2) = 1.
    kal = ("Dinas Contoh akan memilah 60 persen sampah pada 2027", "Dinas Contoh akan memilah 80 persen sampah pada 2030")
    c1 = [["p9", "nilai_berubah", kal[0], kal[1], ""], ["p9", "tenggat_bergeser", kal[0], kal[1], ""]]
    _tulis(p("c1.csv"), c1, ",", False)
    _tulis(p("c2.csv"), c1[::-1], ",", False)
    h = hitung(p("c1.csv"), p("c2.csv"))
    assert h["n"] == 2 and abs(h["kappa"] - 1.0) < 1e-12 and h["ambigu"] == 0, h

    # (d) baris "tidak ada perubahan bermakna" pada pasangan yang sama saling cocok
    e = [["p8", TIDAK_ADA, "", "", ""], ["p8b", "dihapus", "Dinas Contoh wajib memasang papan informasi", "", ""]]
    _tulis(p("e1.csv"), e, ",", False)
    _tulis(p("e2.csv"), e, ";", True)
    h = hitung(p("e1.csv"), p("e2.csv"))
    assert h["n"] == 2 and abs(h["po"] - 1.0) < 1e-12, h
    # (e) kutipan_baru kosong lawan terisi: jenis tidak menolong, keduanya tidak cocok.
    # A melabeli "dihapus" (kutipan_baru kosong), B "nilai_berubah" (kutipan_baru terisi), kutipan_lama sama.
    # tumpang(kosong, terisi) salah, jadi bukan 1 pasangan tetapi 2 butir:
    # (dihapus, tidak ditemukan) dan (tidak ditemukan, nilai_berubah).
    # Hitungan tangan: po = 0. Marginal A: dihapus 1/2, tidak ditemukan 1/2.
    # Marginal B: tidak ditemukan 1/2, nilai_berubah 1/2. pe = 1/2 x 1/2 = 1/4 (hanya "tidak ditemukan"
    # ada di keduanya). kappa = (0 - 1/4) / (1 - 1/4) = -1/3.
    lama_e = "Dinas Contoh wajib memasang papan informasi"
    baru_e = "Dinas Contoh wajib memasang papan informasi di setiap kantor"
    _tulis(p("g1.csv"), [["p11", "dihapus", lama_e, "", ""]], ",", False)
    _tulis(p("g2.csv"), [["p11", "nilai_berubah", lama_e, baru_e, ""]], ",", False)
    h = hitung(p("g1.csv"), p("g2.csv"))
    assert h["n"] == 2 and h["ambigu"] == 0, h
    assert h["pasang"].count(("dihapus", TIDAK_DITEMUKAN)) == 1, h["pasang"]
    assert h["pasang"].count((TIDAK_DITEMUKAN, "nilai_berubah")) == 1, h["pasang"]
    assert abs(h["po"] - 0.0) < 1e-12 and abs(h["pe"] - 1 / 4) < 1e-12, (h["po"], h["pe"])
    assert abs(h["kappa"] - (-1 / 3)) < 1e-12, h["kappa"]

    print("UJI LULUS: (a) berkas sama kappa 1.0; (b) satu jenis diubah + satu baris dihapus -> po 4/6, kappa 5/8 = 0.625;"
          " (c) urutan baris tidak berpengaruh; (d) 'tidak ada perubahan bermakna' saling cocok;"
        " (e) kutipan_baru kosong lawan terisi tidak cocok: dua butir, kappa -1/3.")


def main(argv):
    if len(argv) == 2 and argv[1] == "--uji":
        uji()
        return 0
    if len(argv) != 3:
        print(__doc__)
        return 2
    cetak(hitung(argv[1], argv[2]), argv[1], argv[2])
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
