import { describe, expect, it } from "vitest";
import { diffKata, ringkas, hitungJenis, urutkan, STATUS_URUT } from "./logika.js";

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
});

describe("ringkas", () => {
  it("value change with unit", () => {
    expect(ringkas({ jenis: "nilai_berubah", detail: { dari: 29, ke: 31.89, satuan: "persen" } })).toBe("29 → 31.89 persen");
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
    expect(ringkas({ jenis: "kewajiban_berubah", detail: { dari: "wajib", ke: "diupayakan" } })).toBe("wajib → diupayakan");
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
    expect(ringkas({ jenis: "nilai_berubah", detail: { dari: null, ke: 30, satuan: "persen" } })).toBe("none → 30 persen");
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
