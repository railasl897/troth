# Troth UI

React (Vite) screens for Troth: Upload, Results, Evidence, and Limits and ethics.

```bash
cd ui
npm install
npm run dev      # http://localhost:5173
npm test         # diff and summary helpers
npm run build
```

The UI reads `data/demo/demo.json` and `data/demo/demo.id.json`, which `python -m radar.demo` regenerates. They hold real output of the full pipeline (configuration D) for the `ndc-2021-2022` and `sint-01` pairs, replayed from the recorded model answers, so no API key is needed. The support judge writes its note in Indonesian, so the English file leaves that note out.

Live mode is off unless `VITE_API_URL` is set. It then posts `{teks_lama, teks_baru, bahasa}` to `${VITE_API_URL}/compare` and expects one object in the same shape as an entry of `pasangan` in `demo.json`. No backend serves that route yet.

Colours and fonts are CSS variables at the top of `src/styles.css`, so the design file's tokens can replace them without touching components.

## Fonts

The page is set in Apple Garamond with SF as the companion face, and falls back to EB Garamond (open licence, bundled) when Apple Garamond is not available.

Apple Garamond is a proprietary Apple font. It is not in this repository, and a normal `npm run build` does not ship it. The contest rules require rights to every asset, so the public demo and the repository stay clean.

To record the demo video or take screenshots with Apple Garamond on your own machine:

1. Put the TTFs in `ui/public/fonts-local/` (git-ignored): `AppleGaramond.ttf`, `AppleGaramond-Light.ttf`, `AppleGaramond-LightItalic.ttf`, `AppleGaramond-Italic.ttf`, `AppleGaramond-Bold.ttf`.
2. `VITE_TROTH_FONTS=1 npm run build` for a private build that embeds them, or `VITE_TROTH_FONTS=1 npm run dev` while developing.
3. If Apple Garamond is installed on the computer, the page uses that copy automatically, with no flag needed.
