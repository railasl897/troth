import { rmSync } from "node:fs";
import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

// Apple Garamond is proprietary. It is only served when you build with VITE_TROTH_FONTS=1
// (for a private demo or video). A normal build removes it, so a public deploy never ships it.
const sansFontPrivate = () => ({
  name: "troth-strip-private-fonts",
  apply: "build",
  closeBundle() {
    if (process.env.VITE_TROTH_FONTS !== "1") rmSync("dist/fonts-local", { recursive: true, force: true });
  },
});

export default defineConfig({
  base: "./",
  plugins: [react(), sansFontPrivate()],
  server: { fs: { allow: [".."] } },
  test: { environment: "node", include: ["src/**/*.test.js"] },
});
