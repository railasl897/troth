import { readFileSync } from "node:fs";
import { describe, expect, it } from "vitest";

const baca = (p) => readFileSync(new URL(p, import.meta.url), "utf8");

describe("font policy", () => {
  it("public stylesheet never points at a font file, so no 404 and no redistribution", () => {
    expect(baca("./fonts.css")).not.toMatch(/url\(/);
  });
  it("proprietary font files stay out of git", () => {
    expect(baca("../../.gitignore")).toMatch(/ui\/public\/fonts-local\//);
  });
  it("embedded font css is only loaded behind the private build flag", () => {
    expect(baca("./main.jsx")).toMatch(/VITE_TROTH_FONTS === "1"/);
  });
});
