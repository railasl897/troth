# Devpost text: Troth

## 1. Name and summary

**Troth**

Troth compares two versions of a commitment document, such as a national climate pledge, and reports what shifted. Every change comes with a quote from the version where the commitment appears. The model does not decide the type of a change or the final numbers and dates. Code does.

## 2. Problem, users and how Troth helps

Climate commitments change between versions. A deadline moves, an obligation gets weaker, a sector leaves the scope, a paragraph is removed. In a long document these changes are easy to miss, and a summary without sources is hard to check.

Troth is for people who read and compare such documents: researchers, analysts and anyone who follows a country's climate commitments. It works on Indonesian and English documents and reports seven kinds of change: value, deadline, strength of obligation, baseline, scope, removed and added. Each change links to a quote from the version where the commitment appears, and an evidence checker marks it as verified, needs review or rejected. The output is a first-pass check for a human reviewer.

## 3. How AI is used

The pipeline has five steps: an item splitter, LLM extraction, alignment, a resolver and rules in code for dates, numbers and change types, and an evidence checker.

The model (Gemini through Google AI Studio, free tier, `gemini-3.5-flash-lite`) fills a strict JSON schema and gives a second opinion. It does not decide the type of a change or the final numbers and dates. Model answers are recorded in a cache, so judges can run the repository without an API key. Claude, a large language model, was used to build the repository, the synthetic data and the documentation.

## 4. Demo

Live demo: https://railasl897.github.io/troth/

The browser demo shows results the pipeline computed beforehand. It does not run the pipeline when a file is uploaded. The interface is in English and Indonesian.

## 5. Screenshots

Screenshots of the demo interface are attached to the submission.

## 6. Repository and installation

Repository: https://github.com/railasl897/troth

```
python3 -m pip install -r requirements.txt
python3 -m pytest -q
python3 -m radar.validasi data/contoh/*.json
python3 -m radar.alur jalankan data/sintetis/pasangan.json data/ndc/pasangan-ndc.json --konfig D
cd ui
npm install
npm run dev
```

The `radar.alur jalankan` command reads model answers from the recorded cache, so it runs without an API key.

## 7. Video

Video link: to be added when the video is uploaded.

## Team

Rifa Naila Silmi (team lead, resolver, change rules, evidence checker, user interface, integration), Dessi Putri Mardanah (AI and backend), Noval Al Varis (data, research, documentation and evaluation), Nezsya Zifarah Pratama (labeling and final checks) and Ravica Maharani Damayanti (demo recording and voice over).

## Evaluation and limits

The scoring script `data/hitung_f1.py` and parts of the code, tests, data and documentation were written with the help of Claude, a large language model.

The evaluation uses 21 synthetic pairs and their answer keys, written with the help of Claude, a large language model. Three public pairs from Indonesia's NDCs (2016 to 2021, and 2021 to 2022 for both the target section and the long-term strategy section) are reported separately, and the 2016 to 2021 pair is only a sanity check. The copy of the 2016 NDC comes from the Asian Development Bank.

The comparison answer sheet for eight pairs (sint-02, 03, 05, 06, 08, 09, 10, 15) was prepared by a team member (Nezsya) with the help of Claude, a large language model. Claude read the old and new documents and the labeling guide, then filled in the CSV without access to the answer key or any system output. Quotes were automatically verified against the source text. Nezsya re-read every row against the source documents and did not change any label. Because the labeler was a language model rather than a human, agreement with the key is not reported as inter-annotator agreement between human labelers. Eight pairs is a small sample, and one row (sint-15, scope) was marked uncertain.

Scoring rules (the matching rule dates from 1 December 2026, commit 3da9301, before the pipeline results; the counting rules were written with the scoring script, after the model answers were recorded): a prediction matches a key when the change type is the same and both quotations overlap (one contains the other after normalisation, at least 15 characters). F1 is micro-averaged over the synthetic pairs. NDC pairs are reported separately. Configuration A counts every output as a prediction; configuration D counts only verified and needs-review outputs, and rejected outputs are reported as a separate count, not as false positives.

Results on the 21 synthetic pairs (19 keyed changes):

| Config | TP | FP | FN | Precision | Recall | F1 | Rejected |
|---|---|---|---|---|---|---|---|
| A | 19 | 5 | 0 | 0.792 | 1.000 | 0.884 | 0 |
| D | 17 | 0 | 2 | 1.000 | 0.895 | 0.944 | 9 |

A counts every output as a prediction (model only). D counts only verified and needs-review outputs (full pipeline). Configuration D rejected 9 outputs. Two of them were real changes, both in `sint-15` (an obligation change and a deadline change). The other seven were wrong claims. Those two are the two false negatives in D's recall. On the wording-only pair `sint-10`, both configurations reported 0 changes.

Stability: the table is the recorded run of 2 December 2026. We repeated the full run three more times with an empty cache (8 and 11 December 2026). Over the four runs of D, F1 was 0.944, 0.919, 0.944 and 0.914; over the two runs of A it was 0.884 and 0.878. D was above A in every run, mainly because it made 0 to 1 false positives against 4 to 5 for A. The price is lower recall (0.842 to 0.895 against 0.947 to 1.000). The number of outputs D rejected changed between runs (9, 15, 13 and 14), and we do not claim a cause. The two sint-15 false negatives appeared in every run; a third appeared once, on the scope item the labeler marked as uncertain. With 21 pairs, one item moves F1 by about 0.03, so we do not claim that the difference between A and D is significant. Details are in `docs/STABILITAS.md` in the repository.

Public NDC pairs, reported separately:

| NDC pair | Config | TP | FP | FN | Predictions |
|---|---|---|---|---|---|
| 2021 to 2022, target section | A | 2 | 2 | 1 | 4 |
| 2021 to 2022, target section | D | 2 | 2 | 1 | 4 |
| 2021 to 2022, long-term strategy | A | 1 | 1 | 0 | 2 |
| 2021 to 2022, long-term strategy | D | 0 | 1 | 1 | 1 |
| 2016 to 2021 (sanity check, empty key) | A | n/a | n/a | n/a | 3 |
| 2016 to 2021 (sanity check, empty key) | D | n/a | n/a | n/a | 0 |

On the long-term strategy pair, configuration D scored lower than A.

Real-document set. After the synthetic and NDC runs, we ran one pass on 8 pairs of real public documents (`data/nyata`; sources in `data/nyata/sumber.md`): 4 pairs with changes and 4 with no meaningful change. The prompt was not tuned on these texts. The answer key (`data/kunci-nyata-claude.csv`, 12 keyed changes) was written by Claude from reading the two versions, not by independent human labelers, and Claude also helped collect and trim the pairs, so the key is not independent of the pair selection. Results are indicative only.

| Config | TP | FP | FN | Precision (95% Wilson) | Recall (95% Wilson) | F1 |
|---|---|---|---|---|---|---|
| A | 5 | 4 | 7 | 0.556 (0.267 to 0.811) | 0.417 (0.193 to 0.680) | 0.476 |
| D | 3 | 15 | 9 | 0.167 (0.058 to 0.392) | 0.250 (0.089 to 0.532) | 0.200 |

On these documents D did not beat A, unlike on the synthetic set. On the four no-change pairs A raised no false alarm, while D raised three, all on one pair where only the wording was rewritten with the same commitments. On a web page that was restructured (bp), D reported all five old items as deleted and four new items as added; we have not yet separated how many of those are real changes missing from the key and how many are errors. It is one run, with 8 pairs and wide intervals, and source type partly predicts the label (government documents mostly changed, company documents mostly unchanged). Details and limits are in `docs/HASIL-NYATA.md`.

The answer keys were written with the help of a language model, so these numbers measure agreement with those keys, not accuracy on real documents. The prompt was tuned on the text of NDC 2022, so NDC results are not held-out. Changes can be missed, rejected outputs are still shown, and tables and scanned pages must be converted to text first.

## Novelty

In our search on 30 November 2026, we did not find a tool that specifically compares two versions of a climate commitment document, determines the type of each change with code-based rules, and verifies each change against an exact quotation. General-purpose document comparison tools do exist, including [Continua](https://askcontinua.com/solutions/compare-documents) and Drata's [AI Policy Version Comparison](https://help.drata.com/en/articles/15436872-compare-policy-versions-with-ai). The search covered a few queries, not every paid product or all of GitHub.
