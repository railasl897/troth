import { describe, expect, it } from "vitest";
import {
  diffKata, ringkas, hitungJenis, urutkan, STATUS_URUT,
  selisihNilai, namaSatuan, kekuatan, saring, statistik, eksporMarkdown, bagiTeks, tahunDari, gulirDalam,
} from "./logika.js";

describe("diffKata", () => {
  it("marks only the words that differ", () => {
    const { lama, baru } = diffKata("sebesar 30 persen dibanding 2020", "sebesar 25 persen dibanding 2020");
    expect(lama.filter((s) => s.beda).map((s) => s.teks.trim())).toEqual(["30"]);
    expect(baru.filter((s) => s.beda).map((s) => s.teks.trim())).toEqual(["25"]);
  });
  it("keeps the full text when segments are joined", () => {
    const a = "wajib menyediakan 20 halte sampai 2028";
    const b = "wajib menyediakan 20 halte sampai 2032";
    const { lama, baru } = diffKata(a, b);
    expect(lama.map((s) => s.teks).join("")).toBe(a);
    expect(baru.map((s) => s.teks).join("")).toBe(b);
  });
  it("merges neighbouring changed words into one mark", () => {
    const { lama } = diffKata("a wajib mengelola b", "a berupaya mengelola b");
    expect(lama.filter((s) => s.beda)).toHaveLength(1);
  });
  it("treats a missing side as no segments", () => {
    expect(diffKata("hanya lama", null)).toEqual({ lama: [{ teks: "hanya lama", beda: false }], baru: [] });
    expect(diffKata(null, "hanya baru")).toEqual({ lama: [], baru: [{ teks: "hanya baru", beda: false }] });
  });
  it("marks everything when nothing is shared", () => {
    const { lama, baru } = diffKata("alpha", "beta");
    expect(lama.every((s) => s.beda)).toBe(true);
    expect(baru.every((s) => s.beda)).toBe(true);
  });
  it("ignores punctuation at the edges of a word, but not inside numbers or units", () => {
    const sama = diffKata("by 2030, capacity building", "by (2030) capacity building.");
    expect([...sama.lama, ...sama.baru].some((s) => s.beda)).toBe(false);
    expect(sama.baru.map((s) => s.teks).join("")).toBe("by (2030) capacity building.");
    const beda = (a, b) => diffKata(a, b).baru.filter((s) => s.beda).map((s) => s.teks.trim());
    expect(beda("up to 41% now", "up to 4.1% now")).toEqual(["4.1%"]);
    expect(beda("up to 41% now", "up to 41 now")).toEqual(["41"]);
    expect(beda("a . b", "a ( b")).toEqual(["("]);
  });
});

describe("ringkas", () => {
  it("value change with unit", () => {
    expect(ringkas({ jenis: "nilai_berubah", detail: { dari: 29, ke: 31.89, satuan: "persen" } })).toBe("29 → 31.89 percent");
  });
  it("deadline with months", () => {
    expect(ringkas({ jenis: "tenggat_bergeser", detail: { dari: "2028-12-31", ke: "2032-12-31", selisih_bulan: 48 } })).toBe(
      "2028-12-31 → 2032-12-31 (+48 months)"
    );
  });
  it("deadline moved earlier", () => {
    expect(ringkas({ jenis: "tenggat_bergeser", detail: { dari: "2035-12-31", ke: "2030-12-31", selisih_bulan: -60 } })).toBe(
      "2035-12-31 → 2030-12-31 (-60 months)"
    );
  });
  it("obligation", () => {
    expect(ringkas({ jenis: "kewajiban_berubah", detail: { dari: "wajib", ke: "diupayakan" } })).toBe("must → tries to");
  });
  it("removed and added have fixed wording", () => {
    expect(ringkas({ jenis: "dihapus", detail: {} })).toBe("Not in the new version");
    expect(ringkas({ jenis: "ditambahkan", detail: {} })).toBe("Not in the old version");
  });
  it("range values print both bounds", () => {
    expect(ringkas({ jenis: "nilai_berubah", detail: { dari: [10, 20], ke: [10, 30], satuan: "ton", rentang: true } })).toBe(
      "10–20 → 10–30 ton"
    );
  });
  it("null side prints a dash", () => {
    expect(ringkas({ jenis: "nilai_berubah", detail: { dari: null, ke: 30, satuan: "persen" } })).toBe("none → 30 percent");
  });
});

describe("hitungJenis and urutkan", () => {
  const daftar = [
    { jenis: "nilai_berubah", bukti: { status: "ditolak" } },
    { jenis: "nilai_berubah", bukti: { status: "terverifikasi" } },
    { jenis: "dihapus", bukti: { status: "perlu_ditinjau" } },
  ];
  it("counts per type excluding rejected by default", () => {
    expect(hitungJenis(daftar)).toEqual({ nilai_berubah: 1, dihapus: 1 });
  });
  it("counts rejected when asked", () => {
    expect(hitungJenis(daftar, true)).toEqual({ nilai_berubah: 2, dihapus: 1 });
  });
  it("sorts review first, then verified, rejected last", () => {
    const hasil = urutkan(daftar.map((p, i) => ({ ...p, i }))).map((p) => p.bukti.status);
    expect(hasil).toEqual(["perlu_ditinjau", "terverifikasi", "ditolak"]);
    expect(STATUS_URUT.perlu_ditinjau).toBeLessThan(STATUS_URUT.ditolak);
  });
});


const contoh = [
  { jenis: "nilai_berubah", detail: { dari: 30, ke: 25, satuan: "persen" }, kutipan_lama: "sebesar 30 persen", kutipan_baru: "sebesar 25 persen", bukti: { status: "terverifikasi" } },
  { jenis: "kewajiban_berubah", detail: { dari: "wajib", ke: "diupayakan" }, kutipan_lama: "wajib mengelola sampah", kutipan_baru: "berupaya mengelola sampah", bukti: { status: "perlu_ditinjau" } },
  { jenis: "dihapus", detail: {}, kutipan_lama: "wajib menghentikan pembakaran", kutipan_baru: null, bukti: { status: "ditolak" } },
];

describe("selisihNilai", () => {
  it("gives the signed difference, the percent change and the direction", () => {
    expect(selisihNilai({ dari: 30, ke: 25 })).toEqual({ delta: -5, persen: -16.7, arah: "turun" });
    expect(selisihNilai({ dari: 29, ke: 31.89 })).toEqual({ delta: 2.89, persen: 10, arah: "naik" });
  });
  it("has no percent when the old value is zero and no result when a side is missing", () => {
    expect(selisihNilai({ dari: 0, ke: 4 })).toEqual({ delta: 4, persen: null, arah: "naik" });
    expect(selisihNilai({ dari: null, ke: 4 })).toBeNull();
    expect(selisihNilai({ dari: "a", ke: 4 })).toBeNull();
  });
  it("calls equal values unchanged", () => {
    expect(selisihNilai({ dari: 5, ke: 5 }).arah).toBe("tetap");
  });
});

describe("kekuatan", () => {
  it("ranks obligation words on a three step scale", () => {
    expect(kekuatan("tidak_jelas")).toBe(0);
    expect(kekuatan("diupayakan")).toBe(1);
    expect(kekuatan("wajib")).toBe(2);
    expect(kekuatan("lain")).toBeNull();
  });
});

describe("saring", () => {
  it("filters by type, by status and by a search text over the quotes", () => {
    expect(saring(contoh, { jenis: "nilai_berubah" })).toHaveLength(1);
    expect(saring(contoh, { status: "ditolak" })).toHaveLength(1);
    expect(saring(contoh, { cari: "BERUPAYA" })).toHaveLength(1);
    expect(saring(contoh, { cari: "  " })).toHaveLength(3);
    expect(saring(contoh, { jenis: "nilai_berubah", status: "ditolak" })).toHaveLength(0);
  });
});

describe("statistik", () => {
  it("counts every status, rejected ones included, and the total", () => {
    expect(statistik(contoh)).toEqual({ terverifikasi: 1, perlu_ditinjau: 1, ditolak: 1, total: 3 });
  });
});

describe("bagiTeks", () => {
  it("splits a document around the exact quote", () => {
    expect(bagiTeks("a wajib b c", "wajib b")).toEqual([{ teks: "a ", sorot: false }, { teks: "wajib b", sorot: true }, { teks: " c", sorot: false }]);
  });
  it("returns one plain segment when the quote is absent or empty", () => {
    expect(bagiTeks("abc", "x")).toEqual([{ teks: "abc", sorot: false }]);
    expect(bagiTeks("abc", null)).toEqual([{ teks: "abc", sorot: false }]);
  });
});

describe("tahunDari", () => {
  it("reads the year from an ISO date and ignores anything else", () => {
    expect(tahunDari("2032-12-31")).toBe(2032);
    expect(tahunDari(null)).toBeNull();
    expect(tahunDari("soon")).toBeNull();
  });
});

describe("eksporMarkdown", () => {
  const md = eksporMarkdown({ judul: "Pair", versiLama: "2025", versiBaru: "2027", perubahan: contoh, ulasan: { 0: "benar" } });
  it("lists reported changes with status and both quotes, and keeps rejected ones apart", () => {
    expect(md).toContain("# Pair");
    expect(md).toContain("sebesar 30 persen");
    expect(md).toContain("Needs review");
    expect(md).toContain("## Rejected");
    expect(md).not.toContain("undefined");
  });
  it("records the human review mark", () => {
    expect(md).toContain("Reviewer: marked right");
  });
});


describe("ringkas in Indonesian", () => {
  it("translates the fixed phrases and keeps the numbers", () => {
    expect(ringkas({ jenis: "tenggat_bergeser", detail: { dari: "2028-12-31", ke: "2032-12-31", selisih_bulan: 48 } }, "id")).toBe("2028-12-31 → 2032-12-31 (+48 bulan)");
    expect(ringkas({ jenis: "dihapus" }, "id")).toBe("Tidak ada di versi baru");
    expect(ringkas({ jenis: "ditambahkan" }, "id")).toBe("Tidak ada di versi lama");
    expect(ringkas({ jenis: "cakupan_berubah", detail: { ditambah: ["a"], dihapus: [] } }, "id")).toBe("1 ditambah, 0 dihapus");
    expect(ringkas({ jenis: "kewajiban_berubah", detail: { dari: "wajib", ke: null } }, "id")).toBe("wajib → tidak ada");
  });
  it("stays English by default", () => {
    expect(ringkas({ jenis: "dihapus" })).toBe("Not in the new version");
  });
});


describe("namaSatuan", () => {
  it("writes the percent unit as a word in English and leaves other units alone", () => {
    expect(namaSatuan("persen", "en")).toBe("percent");
    expect(namaSatuan("persen", "id")).toBe("persen");
    expect(namaSatuan("laporan", "en")).toBe("laporan");
    expect(namaSatuan(null, "en")).toBe("");
  });
  it("shows the unit in the summary line", () => {
    expect(ringkas({ jenis: "nilai_berubah", detail: { dari: 41, ke: 43.2, satuan: "persen" } }, "en")).toBe("41 → 43.2 percent");
    expect(ringkas({ jenis: "nilai_berubah", detail: { dari: 41, ke: 43.2, satuan: "persen" } }, "id")).toBe("41 → 43.2 persen");
  });
});


describe("obligation words in the summary", () => {
  it("writes the stored level as a plain phrase in English", () => {
    expect(ringkas({ jenis: "kewajiban_berubah", detail: { dari: "wajib", ke: "diupayakan" } }, "en")).toBe("must → tries to");
    expect(ringkas({ jenis: "kewajiban_berubah", detail: { dari: "tidak_jelas", ke: "wajib" } }, "en")).toBe("unclear → must");
  });
  it("keeps the Indonesian words in Indonesian", () => {
    expect(ringkas({ jenis: "kewajiban_berubah", detail: { dari: "wajib", ke: "diupayakan" } }, "id")).toBe("wajib → diupayakan");
  });
  it("leaves a baseline untouched", () => {
    expect(ringkas({ jenis: "dasar_berubah", detail: { dari: "tahun 2015", ke: "BAU" } }, "en")).toBe("tahun 2015 → BAU");
  });
});

describe("showing the highlighted quote inside the document box", () => {
  const elemen = (top, height) => ({ getBoundingClientRect: () => ({ top, height }) });
  const kotak = (scrollTop) => ({ ...elemen(700, 300), clientHeight: 300, clientTop: 0, scrollTop });
  it("scrolls the box down to a quote below its edge", () => {
    const wadah = kotak(0);
    gulirDalam(wadah, elemen(1200, 40));
    expect(wadah.scrollTop).toBe(252); // quote ends at 540, box is 300 high, 12 spare
  });
  it("scrolls the box up to a quote above its edge", () => {
    const wadah = kotak(400);
    gulirDalam(wadah, elemen(600, 40)); // starts at 300 inside the content
    expect(wadah.scrollTop).toBe(288);
  });
  it("leaves the box alone when the quote already shows", () => {
    const wadah = kotak(100);
    gulirDalam(wadah, elemen(800, 40));
    expect(wadah.scrollTop).toBe(100);
  });
  it("shows the start of a quote taller than the box", () => {
    const wadah = kotak(0);
    gulirDalam(wadah, elemen(900, 500));
    expect(wadah.scrollTop).toBe(188);
  });
  it("does nothing without a highlighted quote", () => {
    const wadah = kotak(50);
    gulirDalam(wadah, null);
    expect(wadah.scrollTop).toBe(50);
  });
});
