import { readFileSync } from "node:fs";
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

// Geser keeps its position in state, so another change must give React a different element key.
const cariGeser = (el) => {
  if (Array.isArray(el)) return el.map(cariGeser).find(Boolean);
  if (!el?.props) return undefined;
  return el.type?.name === "Geser" ? el : cariGeser(el.props.children);
};

describe("quote wipe between changes", () => {
  it("gets a fresh start when Next or Previous opens another change", () => {
    const pasangan = DEMO.en.pasangan[0];
    const nol = () => {};
    const geser = (indeks) =>
      cariGeser(Bukti({
        t: T.en, bahasa: "en", pasangan, indeks, ke: nol, kembali: nol, ulasan: {}, setUlasan: nol,
        jumlah: pasangan.perubahan.length,
      }));
    expect(geser(0).key).toBeTruthy();
    expect(geser(0).key).not.toBe(geser(1).key);
    expect(geser(0).key).toBe(geser(0).key);
  });

  it("keeps the handle inside the card at both ends, on the same line as the reveal edge", () => {
    const css = readFileSync(new URL("../styles.css", import.meta.url), "utf8");
    const aman = "clamp(13px, var(--x), calc(100% - 13px))";
    expect(css).toContain(`left: ${aman}`);
    expect(css).toContain(`clip-path: inset(0 0 0 ${aman})`);
  });
});

describe("opening evidence", () => {
  it("scrolls only the document box, never the whole page", () => {
    const sumber = readFileSync(new URL("./Bukti.jsx", import.meta.url), "utf8");
    expect(sumber).not.toContain("scrollIntoView");
    expect(sumber).toContain("gulirDalam(");
  });
});
