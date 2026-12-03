# Troth

Troth compares two versions of a commitment document (for example a national climate pledge or a city policy) and reports what shifted: values, deadlines, obligation strength, baselines, scope, removed and added commitments. Every reported change links to the exact quote in both versions. The output is a first-pass check for a human reviewer, not an accusation.

Languages supported: Indonesian and English only.

Status: work in progress for SLAY HACKS 2026. In the repository: the time and number resolver, the change rules, the evidence checker, the Gemini adapter with a recorded-answer cache, the data contract, a React demo UI and the tests. Evaluation numbers come last and are not in this file yet.

## Design rule

The LLM never decides what changed and never writes a final date. It fills a strict JSON schema and gives a second opinion. Deterministic code resolves dates and numbers, applies the change rules, and checks that each quote exists in the document.

## Install and test

    python3 -m pip install pytest jsonschema rapidfuzz scipy
    python3 -m pytest -q
    python3 -m radar.validasi data/contoh/*.json

The resolver uses only the Python standard library. The version aligner (`radar/penjajar.py`) needs `rapidfuzz` and `scipy`.

## Demo UI

    cd ui
    npm install
    npm run dev

The UI is in English and Indonesian (toggle at the top right). It shows results the real pipeline computed beforehand for two ready pairs, replayed from the recorded model answers. It does not run the pipeline on files you drop in, and it says so on screen. The support judge writes its note in Indonesian, so the English view leaves that note out and the Indonesian view shows it. See `ui/README.md` for fonts and the build.

## Date conventions (from `radar/waktu.py`)

| Phrase | Resolved to |
|---|---|
| `2030`, `end of 2030`, `akhir 2030` | 2030-12-31 |
| `mid-2030`, `pertengahan 2030` | 2030-06-30 |
| `early 2030`, `awal 2030` | 2030-03-31 (end of quarter 1) |
| `June 2030` | last day of the month |
| `Q2 2030`, `kuartal II 2030` | last day of the quarter |
| `12/03/2030` | day/month/year |
| `five years after adoption` | needs an anchor date, otherwise flagged for review |
| `before 2030`, `soon` | flagged for review (ambiguous) |

## Number conventions (from `radar/angka.py`)

Decimal comma and decimal point are both read (`31,89%` and `31.89 percent`). A single separator followed by exactly three digits (`1.000`) is ambiguous between languages, so it is flagged unless the language is given. Ranges (`65-75%`) keep both bounds.

## Data contract

See `docs/KONTRAK.md` (Indonesian) and the JSON schemas in `skema/`.

## Tuning and held-out data

The model prompt was tuned on the target section of NDC 2022 (8 tuning calls plus 3 test calls, below the cap of 100; see `docs/MODEL.md`). NDC results are therefore **not held-out**. The prompt was frozen afterwards.

## Limits

Test data is small and partly synthetic. Results on it do not show general accuracy. Synthetic documents are fictional and marked as such.

The copy of Indonesia's First NDC (November 2016) used in `data/ndc` comes from the Asian Development Bank, not from the UNFCCC registry. The 2021 and 2022 texts come from the UNFCCC files.
