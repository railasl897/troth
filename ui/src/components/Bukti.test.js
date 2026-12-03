import { createElement } from "react";
import { renderToStaticMarkup } from "react-dom/server";
import { describe, expect, it } from "vitest";
import Bukti from "./Bukti.jsx";
import { DEMO } from "../data.js";
import { T } from "../i18n.js";

describe("quote wipe", () => {
  it("starts at the far end, so the old quote is fully visible", () => {
    const pasangan = DEMO.en.pasangan[0];
    const nol = () => {};
    const html = renderToStaticMarkup(
      createElement(Bukti, {
        t: T.en, bahasa: "en", pasangan, indeks: 0, ke: nol, kembali: nol, ulasan: {}, setUlasan: nol,
        jumlah: pasangan.perubahan.length,
      })
    );
    expect(html).toContain("--x:100%");
    expect(html).toMatch(/<input type="range"[^>]*value="100"/);
  });
});
