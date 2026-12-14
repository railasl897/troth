# Troth

Troth compares two versions of a commitment document (for example a national climate pledge or a city policy) and reports what shifted: values, deadlines, obligation strength, baselines, scope, removed and added commitments. Every reported change links to a quote from the version where the commitment appears. The output is a first-pass check for a human reviewer, not an accusation.

Languages supported: Indonesian and English only.

Status: work in progress for SLAY HACKS 2026. In the repository: the time and number resolver, the change rules, the evidence checker, the Gemini adapter with a recorded-answer cache, the data contract, a React demo UI and the tests. Evaluation results are in the Results section below.

## Design rule

The model does not decide the type of a change, and it does not decide the final numbers and dates. It fills a strict JSON schema and gives a second opinion. Deterministic code resolves dates and numbers, applies the change rules, and checks that each quote exists in the document.

## Install and test

    python3 -m pip install -r requirements.txt
    python3 -m pytest -q
    python3 -m radar.validasi data/contoh/*.json
    python3 -m radar.alur jalankan data/sintetis/pasangan.json data/ndc/pasangan-ndc.json --konfig D

`radar.alur jalankan` reads the model's answers from the recorded cache in `data/cache`, so it runs without an API key.

The resolver uses only the Python standard library. The version aligner (`radar/penjajar.py`) needs `rapidfuzz` and `scipy`.

## Demo UI

    cd ui
    npm install
    npm run dev

Live demo: https://railasl897.github.io/troth/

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

## Data and evaluation

- 21 synthetic pairs in `data/sintetis`. The pairs and their answer keys were written with the help of Claude, a large language model. The documents are fictional.
- Three public pairs from Indonesia's NDCs in `data/ndc`, reported separately: 2016 to 2021, 2021 to 2022 (target section) and 2021 to 2022 (long-term strategy section). The 2016 to 2021 pair has an empty key and is only a sanity check.
- A comparison answer sheet for eight of the synthetic pairs (`data/lembar-jawab-nezsya-gabungan.csv`).

The scoring script `data/hitung_f1.py` and parts of the code, tests, data and documentation were written with the help of Claude, a large language model.

The comparison answer sheet for eight pairs (sint-02, 03, 05, 06, 08, 09, 10, 15) was prepared by a team member (Nezsya) with the help of Claude, a large language model. Claude read the old and new documents and the labeling guide, then filled in the CSV without access to the answer key or any system output. Quotes were automatically verified against the source text. Nezsya re-read every row against the source documents and did not change any label. Because the labeler was a language model rather than a human, agreement with the key is not reported as inter-annotator agreement between human labelers. Eight pairs is a small sample, and one row (sint-15, scope) was marked uncertain.

### How results are scored

The matching rule in item 1 was written on 1 December 2026 (commit 3da9301), before the pipeline results were computed. The counting rules in items 2 to 5 were written with the scoring script, after the model answers were recorded.

1. A prediction matches a key when the change type is the same and both the old and the new quotation overlap. Two quotations overlap when one contains the other after normalisation, with at least 15 characters. An empty quotation matches an empty one. The same normalisation and overlap functions are used for the answer sheet (`data/hitung_kesepakatan.py`) and for the machine evaluation (`data/hitung_f1.py`).
2. A true positive is a prediction that matches a key. A false positive is a prediction that matches no key. A false negative is a key that no prediction found.
3. F1 is micro-averaged over all synthetic pairs. NDC pairs are reported separately, pair by pair. The 2016 to 2021 NDC pair has an empty key, so only its number of predictions is reported, without F1.
4. Configuration A counts every output as a prediction. Configuration D counts only outputs with status verified or needs review. Rejected outputs are reported as a separate count and are not counted as false positives.
5. We also report the number of changes found on the wording-only pair `sint-10`, which should be zero.

Run it with two result files, one per configuration:

    python3 -m radar.alur jalankan data/sintetis/pasangan.json data/ndc/pasangan-ndc.json --konfig A --keluar hasil-a.json
    python3 -m radar.alur jalankan data/sintetis/pasangan.json data/ndc/pasangan-ndc.json --konfig D --keluar hasil-d.json
    python3 data/hitung_f1.py hasil-a.json hasil-d.json

### Results

Results come from the recorded cache (143 entries, recorded on 2 December 2026) and were computed with `data/hitung_f1.py`. The 21 synthetic pairs contain 19 keyed changes. F1 is micro-averaged over these pairs.

| Config | TP | FP | FN | Precision | Recall | F1 | Rejected |
|---|---|---|---|---|---|---|---|
| A | 19 | 5 | 0 | 0.792 | 1.000 | 0.884 | 0 |
| D | 17 | 0 | 2 | 1.000 | 0.895 | 0.944 | 9 |

A counts every output as a prediction (model only). D counts only verified and needs-review outputs (full pipeline). Rejected outputs are listed in their own column and are not counted as false positives.

Configuration D rejected 9 outputs. Two of them were real changes, both in `sint-15` (an obligation change and a deadline change). The other seven were wrong claims. Those two rejected real changes are the two false negatives in D's recall.

Stability. The table is the recorded run of 2 December 2026. We repeated the full run three more times with an empty cache (8 and 11 December 2026). Over the four runs of D, F1 was 0.944, 0.919, 0.944 and 0.914; over the two runs of A it was 0.884 and 0.878. D was above A in every run, mainly because it made 0 to 1 false positives against 4 to 5 for A. The price is lower recall (0.842 to 0.895 against 0.947 to 1.000). The number of outputs D rejected changed between runs (9, 15, 13 and 14), and we do not claim a cause. The two sint-15 false negatives appeared in every run; a third appeared once, on the scope item the labeler marked as uncertain. With 21 pairs, one item moves F1 by about 0.03, so we do not claim that the difference between A and D is significant. Details are in `docs/STABILITAS.md`.

On the wording-only pair `sint-10`, both configurations reported 0 changes.

Public NDC pairs are reported separately and are not part of the F1 above:

| NDC pair | Config | TP | FP | FN | Predictions |
|---|---|---|---|---|---|
| 2021 to 2022, target section | A | 2 | 2 | 1 | 4 |
| 2021 to 2022, target section | D | 2 | 2 | 1 | 4 |
| 2021 to 2022, long-term strategy | A | 1 | 1 | 0 | 2 |
| 2021 to 2022, long-term strategy | D | 0 | 1 | 1 | 1 |
| 2016 to 2021 (sanity check, empty key) | A | n/a | n/a | n/a | 3 |
| 2016 to 2021 (sanity check, empty key) | D | n/a | n/a | n/a | 0 |

On the long-term strategy pair, configuration D scored lower than A. The answer keys were written with the help of a language model, so these numbers measure agreement with those keys, not accuracy on real documents.

Real-document set. After the synthetic and NDC runs, we ran one pass on 8 pairs of real public documents (`data/nyata`; sources in `data/nyata/sumber.md`): 4 pairs with changes and 4 with no meaningful change. The prompt was not tuned on these texts. The answer key (`data/kunci-nyata-claude.csv`, 12 keyed changes) was written by Claude from reading the two versions, not by independent human labelers, and Claude also helped collect and trim the pairs, so the key is not independent of the pair selection. Results are indicative only.

| Config | TP | FP | FN | Precision (95% Wilson) | Recall (95% Wilson) | F1 |
|---|---|---|---|---|---|---|
| A | 5 | 4 | 7 | 0.556 (0.267 to 0.811) | 0.417 (0.193 to 0.680) | 0.476 |
| D | 3 | 15 | 9 | 0.167 (0.058 to 0.392) | 0.250 (0.089 to 0.532) | 0.200 |

On these documents D did not beat A, unlike on the synthetic set. On the four no-change pairs A raised no false alarm, while D raised three, all on one pair where only the wording was rewritten with the same commitments. On a web page that was restructured (bp), D reported all five old items as deleted and four new items as added; we have not yet separated how many of those are real changes missing from the key and how many are errors. It is one run, with 8 pairs and wide intervals, and source type partly predicts the label (government documents mostly changed, company documents mostly unchanged). Details and limits are in `docs/HASIL-NYATA.md`.

## Tuning and held-out data

The model prompt was tuned on the target section of NDC 2022 (8 tuning calls plus 3 test calls, below the cap of 100; see `docs/MODEL.md`). NDC results are therefore **not held-out**. The prompt was frozen afterwards.

## Limits

Test data is small and partly synthetic. Results on it do not show general accuracy. Synthetic documents are fictional and marked as such.

The copy of Indonesia's First NDC (November 2016) used in `data/ndc` comes from the Asian Development Bank, not from the UNFCCC registry. The 2021 and 2022 texts come from the UNFCCC files.

## Novelty

In our search on 30 November 2026, we did not find a tool that specifically compares two versions of a climate commitment document, determines the type of each change with code-based rules, and verifies each change against an exact quotation. General-purpose document comparison tools do exist, including [Continua](https://askcontinua.com/solutions/compare-documents) and Drata's [AI Policy Version Comparison](https://help.drata.com/en/articles/15436872-compare-policy-versions-with-ai). The search covered a few queries, not every paid product or all of GitHub.

## Team

Troth was built for SLAY HACKS 2026 by Rifa Naila Silmi (team lead, resolver, change rules, evidence checker, user interface, integration), Dessi Putri Mardanah (AI and backend), Noval Al Varis (data, research, documentation and evaluation), Nezsya Zifarah Pratama (labeling and final checks) and Ravica Maharani Damayanti (demo recording and voice over).

## License

MIT. See `LICENSE`.
