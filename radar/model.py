"""Adaptor model (milik Dessi): satu-satunya tempat kode memanggil LLM.

Tiga fungsi sesuai docs/KONTRAK.md:
    extract(teks_butir, bahasa)                       -> butir (dict) | None bila bukan komitmen
    judge_match(butir_lama, butir_baru)               -> "sama" | "berbeda" | "tidak_pasti"
    judge_support(klaim, kutipan_lama, kutipan_baru)  -> {"dukungan": ..., "alasan": "..."}

Mode dipilih lewat variabel lingkungan TROTH_MODE:
    contoh  (bawaan) hanya membaca jawaban tersimpan di cache. Tanpa jaringan, tanpa kunci API,
            tanpa pustaka google-genai. Cache meleset -> CacheMeleset (tidak pernah mengarang).
    gemini  cache lebih dulu; bila meleset, panggil Gemini lalu simpan jawabannya ke cache.
            TROTH_SEGAR=1 melewati pembacaan cache (jawaban baru menimpa yang lama).

Aturan yang dijaga di sini, bukan hanya di prompt:
    - nilai.jumlah, nilai.satuan, dan tenggat.iso selalu null dari LLM (diisi kode Rifa).
    - kutipan harus potongan persis dari teks butir; jumlah_teks harus tertulis di teks;
      tahun pada ekspresi tenggat harus tertulis di teks. Pelanggaran -> coba ulang sekali
      dengan pesan galat, lalu gagal (EkstraksiGagal). Tidak ada tebakan.
    - Gangguan jaringan atau kuota (PenyediaGagal) TIDAK diubah menjadi "tidak_pasti",
      supaya angka evaluasi tidak tercemar diam-diam oleh galat teknis.
"""
from __future__ import annotations

import hashlib
import json
import os
import random
import re
import threading
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Optional, Protocol

from jsonschema import Draft202012Validator

from . import prompt as P
from .skema import galat as galat_kontrak

RAIZ = Path(__file__).resolve().parent.parent
CACHE_BAWAAN = RAIZ / "data" / "cache" / "model.jsonl"
BAHASA = ("id", "en")
KODE_ULANG = {429, 500, 502, 503, 504}


def _timeout(e):
    """Timeout klien tidak punya kode HTTP; kenali dari nama kelas atau pesannya."""
    return "timeout" in type(e).__name__.lower() or "timed out" in str(e).lower()
ALASAN_A = "konfigurasi A: tanpa pemeriksaan"


class ModelGalat(Exception):
    """Induk semua galat adaptor."""


class CacheMeleset(ModelGalat):
    """Mode contoh: jawaban untuk masukan ini belum tersimpan."""


class CacheRusak(ModelGalat):
    """Berkas cache tidak bisa dibaca."""


class PenyediaGagal(ModelGalat):
    """Panggilan ke penyedia model gagal (kunci, jaringan, kuota, skema ditolak)."""


class EkstraksiGagal(ModelGalat):
    """LLM tidak menghasilkan butir yang lolos validasi setelah satu kali coba ulang."""


# ---------------------------------------------------------------- konfigurasi

def _env_int(nama: str, bawaan: int) -> int:
    try:
        return int(os.environ.get(nama, bawaan))
    except ValueError:
        raise ModelGalat(f"{nama} harus berupa bilangan bulat")


def _env_float(nama: str, bawaan: float) -> float:
    try:
        return float(os.environ.get(nama, bawaan))
    except ValueError:
        raise ModelGalat(f"{nama} harus berupa bilangan")


@dataclass
class Konfigurasi:
    mode: str = "contoh"
    cache: Path = CACHE_BAWAAN
    segar: bool = False
    model_ekstraksi: str = "gemini-3.5-flash-lite"
    model_penilai: str = ""          # kosong = sama dengan model_ekstraksi
    thinking: str = "low"            # hemat kuota; naikkan bila mutu ekstraksi kurang
    jeda_detik: float = 4.0          # jarak minimum antarpanggilan: 60/RPM, kuota gratis 15 RPM
    timeout_detik: float = 90.0
    maks_coba_jaringan: int = 4
    skema_ringan: bool = False

    @classmethod
    def dari_env(cls) -> "Konfigurasi":
        e = os.environ.get
        k = cls(
            mode=e("TROTH_MODE", "contoh").strip().lower(),
            cache=Path(e("TROTH_CACHE", str(CACHE_BAWAAN))),
            segar=e("TROTH_SEGAR", "") == "1",
            model_ekstraksi=e("TROTH_MODEL", "gemini-3.5-flash-lite"),
            model_penilai=e("TROTH_MODEL_PENILAI", ""),
            thinking=e("TROTH_THINKING", "low"),
            jeda_detik=_env_float("TROTH_JEDA_DETIK", 4.0),
            timeout_detik=_env_float("TROTH_TIMEOUT", 90.0),
            maks_coba_jaringan=_env_int("TROTH_MAKS_COBA", 4),
            skema_ringan=e("TROTH_SKEMA_RINGAN", "") == "1",
        )
        if k.mode not in ("contoh", "gemini"):
            raise ModelGalat(f"TROTH_MODE={k.mode!r} tidak dikenal; pilih contoh atau gemini")
        return k

    @property
    def penilai(self) -> str:
        return self.model_penilai or self.model_ekstraksi


# ---------------------------------------------------------------- cache JSONL

def _rapikan(teks: Any) -> Any:
    return " ".join(teks.split()) if isinstance(teks, str) else teks


def kunci_cache(fungsi: str, masukan: dict, versi: Optional[str] = None) -> str:
    """Hash stabil: tidak terpengaruh urutan kunci atau spasi ganda. Memuat versi prompt,
    sehingga mengubah prompt otomatis membuat cache lama tidak terpakai."""
    baku = {k: _rapikan(v) for k, v in masukan.items()}
    mentah = json.dumps({"f": fungsi, "m": baku, "p": versi or P.PROMPT_VERSI}, sort_keys=True, ensure_ascii=False)
    return hashlib.sha256(mentah.encode("utf-8")).hexdigest()[:24]


class Cache:
    """Satu baris JSON per jawaban. Hanya menambah di akhir, jadi aman di git dan mudah ditinjau.
    Bila kunci sama muncul lagi, baris paling akhir yang berlaku."""

    def __init__(self, path: Path):
        self.path = Path(path)
        self._kunci: Optional[dict] = None
        self._kunci_lock = threading.Lock()

    def _muat(self) -> dict:
        if self._kunci is not None:
            return self._kunci
        data: dict = {}
        if self.path.exists():
            for no, baris in enumerate(self.path.read_text(encoding="utf-8").splitlines(), 1):
                if not baris.strip():
                    continue
                try:
                    entri = json.loads(baris)
                    data[entri["kunci"]] = entri
                except (json.JSONDecodeError, KeyError, TypeError) as e:
                    raise CacheRusak(f"{self.path} baris {no} tidak valid ({e}). Hapus baris itu lalu ulangi.")
        self._kunci = data
        return data

    def ambil(self, kunci: str) -> Optional[dict]:
        with self._kunci_lock:
            return self._muat().get(kunci)

    def simpan(self, kunci: str, fungsi: str, masukan: dict, model: str, keluaran: Optional[dict], galat: list,
               versi: Optional[str] = None) -> None:
        entri = {"kunci": kunci, "fungsi": fungsi, "prompt": versi or P.PROMPT_VERSI, "model": model,
                 "masukan": masukan, "keluaran": keluaran, "galat": galat}
        with self._kunci_lock:
            self._muat()[kunci] = entri
            self.path.parent.mkdir(parents=True, exist_ok=True)
            with self.path.open("a", encoding="utf-8") as f:
                f.write(json.dumps(entri, ensure_ascii=False, sort_keys=True) + "\n")

    def ukuran(self) -> int:
        with self._kunci_lock:
            return len(self._muat())


# ---------------------------------------------------------------- penyedia

class Penyedia(Protocol):
    def hasilkan(self, *, sistem: str, pesan: str, skema: dict, model: str) -> str:
        """Kembalikan teks JSON mentah. Galat teknis dilaporkan sebagai PenyediaGagal."""


class _Pengatur:
    """Menjaga jarak minimum antarpanggilan (untuk batas RPM)."""

    def __init__(self, jeda: float):
        self.jeda, self._terakhir, self._lock = jeda, 0.0, threading.Lock()

    def tunggu(self) -> None:
        if self.jeda <= 0:
            return
        with self._lock:
            sisa = self._terakhir + self.jeda - time.monotonic()
            if sisa > 0:
                time.sleep(sisa)
            self._terakhir = time.monotonic()


class PenyediaGemini:
    """Memakai Interactions API (google-genai >= 3.2.0). Suhu 0, store=False, thinking dibatasi."""

    def __init__(self, konfig: Konfigurasi, klien: Any = None, tidur=time.sleep):
        self.k, self._klien, self._tidur = konfig, klien, tidur
        self._pengatur = _Pengatur(konfig.jeda_detik)

    def _ambil_klien(self):
        if self._klien is None:
            if not (os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")):
                raise PenyediaGagal("GEMINI_API_KEY belum diatur. Isi di lingkungan atau berkas .env (jangan di-commit).")
            try:
                from google import genai
            except ImportError:
                raise PenyediaGagal("pustaka google-genai belum terpasang: pip install -U google-genai")
            self._klien = genai.Client()
        return self._klien

    def hasilkan(self, *, sistem: str, pesan: str, skema: dict, model: str) -> str:
        klien = self._ambil_klien()
        galat_akhir = None
        for percobaan in range(self.k.maks_coba_jaringan):
            self._pengatur.tunggu()
            try:
                hasil = klien.interactions.create(
                    model=model,
                    input=pesan,
                    system_instruction=sistem,
                    response_format={"type": "text", "mime_type": "application/json", "schema": skema},
                    generation_config={"temperature": 0, "thinking_level": self.k.thinking},
                    store=False,
                    timeout=self.k.timeout_detik,
                )
                return hasil.output_text or ""
            except Exception as e:  # SDK memakai beberapa kelas galat; kodenya yang dipakai
                kode = getattr(e, "code", None) or getattr(e, "status_code", None)
                galat_akhir = e
                if (kode in KODE_ULANG or _timeout(e)) and percobaan + 1 < self.k.maks_coba_jaringan:
                    self._tidur(min(60.0, 2.0 ** (percobaan + 1)) + random.uniform(0, 1))
                    continue
                if kode == 429:
                    raise PenyediaGagal(f"kuota habis (429) setelah {percobaan + 1} percobaan: {e}")
                raise PenyediaGagal(f"panggilan Gemini gagal (kode {kode}): {e}")
        raise PenyediaGagal(f"panggilan Gemini gagal: {galat_akhir}")


class PenyediaTertutup:
    """Dipakai pada mode contoh: tidak pernah memanggil apa pun."""

    def hasilkan(self, **_):
        raise CacheMeleset("mode contoh tidak boleh memanggil model")


# ---------------------------------------------------------------- validasi semantik

_PAGAR = re.compile(r"^\s*```(?:json)?\s*|\s*```\s*$")


def _urai_json(teks: str) -> Any:
    return json.loads(_PAGAR.sub("", teks or ""))


def _ada(potongan: str, teks: str) -> bool:
    return bool(potongan) and _rapikan(potongan) in _rapikan(teks)


def _periksa_ekspresi(e: Any, teks: str, dalam_rentang: bool = False) -> tuple[Optional[dict], list]:
    """Bersihkan ekspresi ke bidang yang berlaku untuk tipenya dan periksa kelengkapannya."""
    if not isinstance(e, dict):
        return None, ["ekspresi tenggat kosong"]
    tipe = e.get("tipe")
    galat: list = []
    if tipe == "rentang" and dalam_rentang:
        return None, ["rentang tidak boleh bersarang"]
    bersih: dict = {"tipe": tipe}
    for b in P.BIDANG_TIPE[tipe]:
        if b in ("dari", "sampai"):
            sub, g = _periksa_ekspresi(e.get(b), teks, dalam_rentang=True)
            bersih[b] = sub
            galat += [f"{b}: {x}" for x in g]
        else:
            bersih[b] = e.get(b)
    wajib = {"tahun": ["nilai"], "bulan": ["bulan", "tahun"], "kuartal": ["kuartal", "tahun"],
             "tanggal": ["hari", "bulan", "tahun"], "relatif": ["jumlah", "satuan", "arah", "jangkar"],
             "tidak_jelas": ["alasan"]}.get(tipe, [])
    for b in wajib:
        if bersih.get(b) in (None, ""):
            galat.append(f"tipe {tipe} memerlukan bidang {b}")
    if tipe == "tahun" and bersih.get("nilai") and str(bersih["nilai"]) not in teks:
        galat.append(f"tahun {bersih['nilai']} tidak tertulis di teks butir")
    if tipe in ("bulan", "kuartal", "tanggal") and bersih.get("tahun") and str(bersih["tahun"]) not in teks:
        galat.append(f"tahun {bersih['tahun']} tidak tertulis di teks butir")
    return bersih, galat


def _semantik_butir(obj: dict, teks_butir: str) -> list:
    if not obj["ada_komitmen"]:
        return []
    galat = []
    if not _ada(obj["kutipan"], teks_butir):
        galat.append("kutipan bukan potongan persis dari teks butir; salin karakter demi karakter")
    if not obj["tindakan"].strip():
        galat.append("tindakan kosong")
    n = obj["nilai"]
    if n is not None and not _ada(n["jumlah_teks"], teks_butir):
        galat.append(f"jumlah_teks {n['jumlah_teks']!r} tidak tertulis persis di teks; salin angka seperti tertulis, jangan dihitung atau diformat ulang")
    _, g = _periksa_ekspresi(obj["tenggat"], teks_butir)
    galat += g
    return galat


def _semantik_match(obj: dict, _teks: str = "") -> list:
    return [] if obj["alasan"].strip() else ["alasan kosong"]


def _semantik_dukungan(obj: dict, _teks: str = "") -> list:
    return [] if obj["alasan"].strip() else ["alasan kosong"]


# ---------------------------------------------------------------- adaptor

class Adaptor:
    def __init__(self, konfig: Optional[Konfigurasi] = None, penyedia: Optional[Penyedia] = None):
        self.k = konfig or Konfigurasi.dari_env()
        self.cache = Cache(self.k.cache)
        if penyedia is not None:
            self.penyedia = penyedia
        elif self.k.mode == "gemini":
            self.penyedia = PenyediaGemini(self.k)
        else:
            self.penyedia = PenyediaTertutup()

    # inti: cache -> panggilan -> validasi -> coba ulang sekali -> simpan
    def _jalankan(self, fungsi: str, masukan: dict, sistem: str, pesan: str, skema: dict,
                  semantik, teks_acuan: str, model: str,
                  versi: Optional[str] = None) -> tuple[Optional[dict], list]:
        kunci = kunci_cache(fungsi, masukan, versi)
        if not self.k.segar:
            ada = self.cache.ambil(kunci)
            if ada is not None:
                return self._periksa_ulang(ada, skema, semantik, teks_acuan)
        if self.k.mode == "contoh":
            raise CacheMeleset(
                f"mode contoh: jawaban {fungsi} belum tersimpan (kunci {kunci}). "
                "Rekam dulu dengan TROTH_MODE=gemini, atau periksa versi prompt dan masukan.")

        validator = Draft202012Validator(skema)
        galat: list = []
        pesan_kini = pesan
        for percobaan in range(2):  # satu kali coba ulang bila keluaran rusak
            mentah = self.penyedia.hasilkan(sistem=sistem, pesan=pesan_kini, skema=skema, model=model)
            try:
                obj = _urai_json(mentah)
            except json.JSONDecodeError as e:
                galat = [f"bukan JSON yang valid ({e.msg})"]
            else:
                galat = [f"{'/'.join(map(str, x.path)) or '(akar)'}: {x.message}" for x in validator.iter_errors(obj)]
                if not galat:
                    galat = semantik(obj, teks_acuan)
                if not galat:
                    self.cache.simpan(kunci, fungsi, masukan, model, obj, [], versi)
                    return obj, []
            pesan_kini = (pesan + "\n\n<galat_sebelumnya>\n" + "\n".join(f"- {g}" for g in galat) +
                          "\n</galat_sebelumnya>\nPerbaiki semua galat di atas dan jawab ulang.")
        self.cache.simpan(kunci, fungsi, masukan, model, None, galat, versi)
        return None, galat

    @staticmethod
    def _periksa_ulang(entri: dict, skema: dict, semantik, teks_acuan: str) -> tuple[Optional[dict], list]:
        """Cache dipercaya tetapi tetap divalidasi: berkas yang disunting tangan tidak lolos diam-diam."""
        if entri.get("keluaran") is None:
            return None, list(entri.get("galat") or ["gagal tanpa keterangan"])
        galat = [x.message for x in Draft202012Validator(skema).iter_errors(entri["keluaran"])]
        galat = galat or semantik(entri["keluaran"], teks_acuan)
        if galat:
            raise CacheRusak(f"entri cache {entri.get('kunci')} tidak lolos validasi: {galat[0]}")
        return entri["keluaran"], []

    # -- fungsi kontrak ------------------------------------------------------

    def extract(self, teks_butir: str, bahasa: str, *, id_butir: str = "tmp-0", versi: str = "tmp",
                halaman: Optional[int] = None) -> Optional[dict]:
        """Butir sesuai skema (skema/butir.schema.json), atau None bila teks bukan komitmen.
        id_butir, versi, halaman dipasang pemecah butir; bawaannya hanya penanda sementara."""
        if bahasa not in BAHASA:
            raise ValueError(f"bahasa harus salah satu dari {BAHASA}")
        skema = P.skema_ekstraksi(self.k.skema_ringan)
        obj, galat = self._jalankan(
            "extract", {"teks": teks_butir, "bahasa": bahasa}, P.SISTEM_EKSTRAKSI,
            P.pesan_ekstraksi(teks_butir, bahasa), skema, _semantik_butir, teks_butir, self.k.model_ekstraksi)
        if obj is None:
            raise EkstraksiGagal("; ".join(galat))
        if not obj["ada_komitmen"]:
            return None
        ekspresi, _ = _periksa_ekspresi(obj["tenggat"], teks_butir)
        nilai = obj["nilai"]
        catatan = ["teks butir memuat lebih dari satu komitmen; hanya yang pertama diekstrak"] if obj["lebih_dari_satu"] else []
        butir = {
            "id": id_butir, "versi": versi, "halaman": halaman,
            "kutipan": obj["kutipan"].strip(), "pelaku": obj["pelaku"], "tindakan": obj["tindakan"].strip(),
            # jumlah dan satuan sengaja null: diisi radar/angka.py (Rifa). LLM tidak menulis hasil hitungan.
            "nilai": None if nilai is None else {"jumlah_teks": nilai["jumlah_teks"], "jumlah": None, "satuan": None, "kondisi": nilai["kondisi"]},
            # iso sengaja null: diisi radar/waktu.py (Rifa).
            "tenggat": {"ekspresi": ekspresi, "iso": None},
            "dasar": obj["dasar"], "kewajiban": obj["kewajiban"], "cakupan": list(obj["cakupan"]), "catatan": catatan,
        }
        pelanggaran = galat_kontrak(butir, "butir")
        if pelanggaran:  # bug di sini, bukan salah LLM
            raise ModelGalat(f"butir hasil extract melanggar kontrak: {pelanggaran[0]}")
        return butir

    def judge_match(self, butir_lama: dict, butir_baru: dict) -> str:
        """Hanya untuk zona abu-abu penjajaran. Keluaran rusak -> "tidak_pasti" (abstain)."""
        masukan = {"lama": [butir_lama.get("kutipan"), butir_lama.get("pelaku"), butir_lama.get("tindakan")],
                   "baru": [butir_baru.get("kutipan"), butir_baru.get("pelaku"), butir_baru.get("tindakan")]}
        obj, _ = self._jalankan("judge_match", masukan, P.SISTEM_MATCH, P.pesan_match(butir_lama, butir_baru),
                                P.SKEMA_MATCH, _semantik_match, "", self.k.penilai)
        return "tidak_pasti" if obj is None else obj["jawaban"]

    def judge_support(self, klaim: str, kutipan_lama: Optional[str], kutipan_baru: Optional[str]) -> dict:
        """Prompt dan (bila TROTH_MODEL_PENILAI diisi) model terpisah dari ekstraksi.
        Keluaran rusak -> tidak_pasti, yang oleh tabel keputusan Rifa menjadi perlu_ditinjau."""
        masukan = {"klaim": klaim, "kutipan_lama": kutipan_lama, "kutipan_baru": kutipan_baru}
        obj, galat = self._jalankan("judge_support", masukan, P.SISTEM_DUKUNGAN,
                                    P.pesan_dukungan(klaim, kutipan_lama, kutipan_baru),
                                    P.SKEMA_DUKUNGAN, _semantik_dukungan, "", self.k.penilai)
        if obj is None:
            return {"dukungan": "tidak_pasti", "alasan": "Keluaran penilai tidak valid, diperlakukan sebagai tidak pasti."}
        return {"dukungan": obj["dukungan"], "alasan": " ".join(obj["alasan"].split())}


    def analisis_llm_saja(self, teks_lama: str, teks_baru: str, bahasa: str) -> list:
        """Konfigurasi A (LLM saja): dua dokumen utuh, satu panggilan, daftar perubahan sesuai
        skema/perubahan.schema.json. LLM hanya mengisi jenis, kutipan_lama, kutipan_baru, detail,
        langkah. butir_lama dan butir_baru null. Bidang bukti diisi di sini, bukan oleh LLM, dan
        tidak ada pemeriksaan yang menyaring hasil: kutipan_ada hanya untuk mengukur.
        Cache memakai PROMPT_VERSI_A, jadi menyetel prompt A tidak membatalkan cache B sampai D."""
        if bahasa not in BAHASA:
            raise ValueError(f"bahasa harus salah satu dari {BAHASA}")
        masukan = {"lama": teks_lama, "baru": teks_baru, "bahasa": bahasa}
        obj, galat = self._jalankan(
            "llm_saja", masukan, P.SISTEM_A, P.pesan_a(teks_lama, teks_baru, bahasa), P.SKEMA_ANALISIS_A,
            lambda _obj, _teks: [], "", self.k.model_ekstraksi, versi=P.PROMPT_VERSI_A)
        if obj is None:
            raise EkstraksiGagal("konfigurasi A: " + "; ".join(galat))
        hasil = []
        for p in obj["perubahan"]:
            from radar.bukti import kutipan_ada  # normalisasi sama dengan B sampai D
            lama, baru = p["kutipan_lama"], p["kutipan_baru"]
            ada = ((lama is not None or baru is not None)
                   and (lama is None or kutipan_ada(lama, teks_lama))
                   and (baru is None or kutipan_ada(baru, teks_baru)))
            hasil.append({
                "jenis": p["jenis"], "butir_lama": None, "butir_baru": None,
                "detail": p["detail"], "kutipan_lama": lama, "kutipan_baru": baru,
                "langkah": list(p["langkah"]),
                "bukti": {"kutipan_ada": ada, "dukungan": "tidak_pasti", "status": "perlu_ditinjau",
                          "alasan": ALASAN_A},
            })
        return hasil


# ---------------------------------------------------------------- antarmuka modul

_bawaan: Optional[Adaptor] = None
_kunci_bawaan = threading.Lock()


def adaptor() -> Adaptor:
    global _bawaan
    with _kunci_bawaan:
        if _bawaan is None:
            _bawaan = Adaptor()
        return _bawaan


def atur_ulang() -> None:
    """Buang adaptor bawaan (dipakai pengujian atau setelah variabel lingkungan berubah)."""
    global _bawaan
    with _kunci_bawaan:
        _bawaan = None


def extract(teks_butir, bahasa, **kw):
    return adaptor().extract(teks_butir, bahasa, **kw)


def judge_match(butir_lama, butir_baru):
    return adaptor().judge_match(butir_lama, butir_baru)


def judge_support(klaim, kutipan_lama, kutipan_baru):
    return adaptor().judge_support(klaim, kutipan_lama, kutipan_baru)


def analisis_llm_saja(teks_lama, teks_baru, bahasa):
    return adaptor().analisis_llm_saja(teks_lama, teks_baru, bahasa)


# ---------------------------------------------------------------- uji cepat

def _main(argv: list) -> int:
    """python -m radar.model info   : tampilkan konfigurasi dan isi cache
       python -m radar.model uji    : satu panggilan nyata per fungsi (butuh TROTH_MODE=gemini dan kunci)"""
    a = adaptor()
    perintah = argv[0] if argv else "info"
    print(f"mode={a.k.mode} model={a.k.model_ekstraksi} penilai={a.k.penilai} thinking={a.k.thinking} "
          f"jeda={a.k.jeda_detik}s prompt={P.PROMPT_VERSI}")
    print(f"cache={a.k.cache} entri={a.cache.ukuran()}")
    if perintah == "info":
        return 0
    if perintah != "uji":
        print("perintah: info | uji")
        return 2
    if a.k.mode != "gemini":
        print("uji memerlukan TROTH_MODE=gemini")
        return 2
    t0 = time.monotonic()
    teks = "Pemerintah Kabupaten Contoh wajib menanam 500 pohon pada akhir 2029."
    b = a.extract(teks, "id", id_butir="uji-1", versi="uji")
    print("extract      ->", json.dumps(b, ensure_ascii=False))
    print("judge_match  ->", a.judge_match(b, b))
    print("judge_support->", a.judge_support("Tenggat bergeser dari 2029 ke 2031.", "pada akhir 2029", "pada akhir 2031"))
    print(f"selesai dalam {time.monotonic() - t0:.1f} detik; 3 panggilan (kurang bila ada yang dari cache)")
    return 0


if __name__ == "__main__":
    import sys
    try:
        sys.exit(_main(sys.argv[1:]))
    except ModelGalat as e:
        print(f"{type(e).__name__}: {e}")
        sys.exit(1)
