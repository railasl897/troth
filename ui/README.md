# Troth UI

React (Vite) screens for Troth: Upload, Results, Evidence, and Limits and ethics.

```bash
cd ui
npm install
npm run dev      # http://localhost:5173
npm test         # diff and summary helpers
npm run build
```

The UI reads `data/demo/demo.json`, which `python -m radar.demo` regenerates. In it the extracted items are written by hand, while the comparer (`radar/pembanding.py`) and the evidence check (`radar/bukti.py`) are the real code. One rejected claim is a hand-made example and is labelled as such.

Live mode is off unless `VITE_API_URL` is set. It then posts `{teks_lama, teks_baru, bahasa}` to `${VITE_API_URL}/compare` and expects one object in the same shape as an entry of `pasangan` in `demo.json`. No backend serves that route yet.

Colours and fonts are CSS variables at the top of `src/styles.css`, so the design file's tokens can replace them without touching components.
