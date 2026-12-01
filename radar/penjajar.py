"""Penjajar versi: memasangkan butir lama dengan butir baru, satu lawan satu.

Langkah (rancangan 5.2):
1. Skor kemiripan tiap pasangan butir lama dan baru: rapidfuzz `token_set_ratio` pada teks
   tindakan dan nilai (0 sampai 100).
2. Pasangan satu lawan satu dengan algoritma penugasan (`scipy.optimize.linear_sum_assignment`)
   yang memaksimalkan jumlah skor.
3. Skor pasangan hasil penugasan menentukan nasibnya:
   - skor >= ambang_atas: langsung dipasangkan, tanpa panggilan model.
   - skor < ambang_bawah: tidak dipasangkan, tanpa panggilan model.
   - di antaranya (zona abu-abu): ditanyakan ke `hakim` (judge_match). "sama" memasangkan,
     "berbeda" tidak. "tidak_pasti" (abstain) atau tanpa hakim: tidak dipasangkan dan pasangan itu
     dicatat di `ragu` supaya tahap berikutnya menandainya perlu ditinjau.
4. Butir lama tanpa pasangan menjadi kandidat `dihapus`, butir baru tanpa pasangan menjadi
   kandidat `ditambahkan`.

Penjajar tidak menilai jenis perubahan (tugas `pembanding`) dan hanya memanggil model untuk zona
abu-abu, sehingga jumlah panggilan `judge_match` paling banyak sebanyak pasangan hasil penugasan
yang skornya di zona itu.

Masukan: butir hasil `extract` (kunci `tindakan`, `nilai.jumlah_teks`) atau butir hasil
`pemecah` (kunci `teks`) bila belum diekstraksi. Hasilnya langsung dapat diberikan ke
`pembanding.susun_perubahan(pasangan, lama_tanpa_pasangan, baru_tanpa_pasangan)`.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Callable, List, Optional, Tuple

from rapidfuzz import fuzz
from scipy.optimize import linear_sum_assignment

AMBANG_ATAS = 85.0
AMBANG_BAWAH = 55.0


@dataclass
class Penjajaran:
    pasangan: List[Tuple[dict, dict]] = field(default_factory=list)
    lama_tanpa_pasangan: List[dict] = field(default_factory=list)
    baru_tanpa_pasangan: List[dict] = field(default_factory=list)
    ragu: List[Tuple[dict, dict]] = field(default_factory=list)
    ditanya: int = 0


def teks_skor(butir: dict) -> str:
    """Teks yang dibandingkan: tindakan dan teks nilai; jatuh ke `teks` atau `kutipan`."""
    nilai = butir.get("nilai") or {}
    bagian = [butir.get("tindakan"), nilai.get("jumlah_teks")]
    teks = " ".join(str(b) for b in bagian if b)
    return " ".join((teks or butir.get("teks") or butir.get("kutipan") or "").lower().split())


def skor(lama: dict, baru: dict) -> float:
    return float(fuzz.token_set_ratio(teks_skor(lama), teks_skor(baru)))


def jajarkan(lama: List[dict], baru: List[dict],
             hakim: Optional[Callable[[dict, dict], str]] = None,
             ambang_atas: float = AMBANG_ATAS, ambang_bawah: float = AMBANG_BAWAH) -> Penjajaran:
    """Pasangkan butir lama dengan butir baru. `hakim(butir_lama, butir_baru)` mengembalikan
    "sama", "berbeda", atau "tidak_pasti" (mis. `Model.judge_match`)."""
    if not 0 <= ambang_bawah <= ambang_atas <= 100:
        raise ValueError("syarat: 0 <= ambang_bawah <= ambang_atas <= 100")
    hasil = Penjajaran()
    if not lama or not baru:
        hasil.lama_tanpa_pasangan = list(lama)
        hasil.baru_tanpa_pasangan = list(baru)
        return hasil

    biaya = [[100.0 - skor(a, b) for b in baru] for a in lama]
    baris, kolom = linear_sum_assignment(biaya)

    terpasang_lama, terpasang_baru = set(), set()
    pilihan = sorted(zip(baris.tolist(), kolom.tolist()))
    for i, j in pilihan:
        nilai = 100.0 - biaya[i][j]
        if nilai >= ambang_atas:
            sama = True
        elif nilai < ambang_bawah:
            continue
        elif hakim is None:
            hasil.ragu.append((lama[i], baru[j]))
            continue
        else:
            hasil.ditanya += 1
            jawab = hakim(lama[i], baru[j])
            if jawab != "sama":
                if jawab != "berbeda":
                    hasil.ragu.append((lama[i], baru[j]))
                continue
        hasil.pasangan.append((lama[i], baru[j]))
        terpasang_lama.add(i)
        terpasang_baru.add(j)

    hasil.lama_tanpa_pasangan = [b for i, b in enumerate(lama) if i not in terpasang_lama]
    hasil.baru_tanpa_pasangan = [b for j, b in enumerate(baru) if j not in terpasang_baru]
    return hasil
