# Kontrak data Goalpost Radar

Dibuat Rifa, 30 November 2026. Semua anggota bekerja sejajar di atas kontrak ini. Skema resmi ada di folder `skema/`, dan contoh yang valid ada di `data/contoh/`. Cek berkas apa pun dengan:

    python -m radar.validasi berkas.json

## Siapa mengisi apa

| Bidang | Diisi oleh | Catatan |
|---|---|---|
| `kutipan`, `pelaku`, `tindakan`, `dasar`, `kewajiban`, `cakupan` | LLM (Dessi) | `kutipan` harus potongan persis dari dokumen |
| `nilai.jumlah_teks`, `tenggat.ekspresi` | LLM (Dessi) | LLM menulis teks angka dan ekspresi terstruktur, bukan hasil hitungan |
| `nilai.jumlah`, `nilai.satuan`, `tenggat.iso` | Kode (Rifa) | Diisi `radar/angka.py` dan `radar/waktu.py`. Isi `null` dulu dari LLM |
| `jenis` perubahan, `detail`, `langkah` | Kode (Rifa) | LLM tidak pernah memutuskan jenis perubahan |
| `bukti.kutipan_ada` | Kode (Rifa) | Pencocokan persis pada teks dokumen |
| `bukti.dukungan`, `bukti.alasan` | LLM penilai (Dessi) | Prompt terpisah dari ekstraksi |
| `bukti.status` | Kode (Rifa) | Dari tabel keputusan di rancangan |

## Tiga objek

1. Butir komitmen: `skema/butir.schema.json`, contoh `data/contoh/butir.json`.
2. Perubahan: `skema/perubahan.schema.json`, contoh `data/contoh/perubahan.json`.
3. Pasangan uji beserta kunci jawaban (untuk Noval): `skema/pasangan.schema.json`, contoh `data/contoh/pasangan.json` dan dua dokumen `data/sintetis/s01lama.txt` dan `s01baru.txt`.

## Dua perubahan dari rancangan awal (mohon disetujui)

1. Kunci jawaban pasangan uji memakai potongan kutipan, bukan id butir. Id butir dibuat otomatis oleh pemecah butir Dessi, jadi Noval tidak bisa mengetahuinya sebelumnya. Harness mencocokkan perubahan hasil sistem dengan kunci jika kutipan perubahan memuat potongan kutipan kunci. Untuk jenis `dihapus`, `kutipan_baru` bernilai `null`. Untuk `ditambahkan`, `kutipan_lama` bernilai `null`.
2. Butir punya bidang opsional `catatan` (daftar teks). Dipakai kode untuk mencatat alasan perlu ditinjau, misalnya angka ambigu atau tanggal jangkar tidak ada.

## Ekspresi tenggat (yang ditulis LLM)

| tipe | bidang |
|---|---|
| `tahun` | `nilai` (angka), `bagian`: `akhir`, `pertengahan`, `awal`, atau `null` |
| `bulan` | `bulan` (1 sampai 12), `tahun` |
| `kuartal` | `kuartal` (1 sampai 4), `tahun` |
| `tanggal` | `hari`, `bulan`, `tahun` |
| `relatif` | `jumlah`, `satuan` (hari, minggu, bulan, tahun), `arah` (setelah, sebelum), `jangkar` (label teks) |
| `rentang` | `dari`, `sampai` (masing-masing ekspresi lain) |
| `tanpa_tenggat` | tanpa bidang lain |
| `tidak_jelas` | `alasan` |

LLM tidak boleh menulis tanggal ISO. Bila frasa ragu (misalnya "segera" atau "sebelum 2030"), pilih `tidak_jelas` dan beri alasan.

## Antarmuka model (Dessi)

    extract(teks_butir, bahasa)         -> JSON butir sesuai skema, suhu 0, coba ulang sekali bila JSON rusak
    judge_match(butir_lama, butir_baru) -> "sama" | "berbeda" | "tidak_pasti"
    judge_support(klaim, kutipan_lama, kutipan_baru) -> {"dukungan": ..., "alasan": "satu kalimat"}

## Fungsi kode Rifa yang bisa langsung dipakai

    from radar.waktu import selesaikan, baca_teks, periksa_selaras
    from radar.angka import baca_angka, bandingkan

    selesaikan({"tipe": "tahun", "nilai": 2030, "bagian": "akhir"})   # Hasil(iso="2030-12-31", status="ok", langkah=[...])
    baca_angka("31,89%")                                              # Angka(jumlah=31.89, satuan="persen")
    periksa_selaras("akhir 2030", ekspresi_llm)                        # pemeriksa silang ekspresi LLM dengan aturan

Bila `status` bernilai `perlu_ditinjau`, jangan pakai `iso` atau `jumlah`. Teruskan alasannya ke `catatan`.
