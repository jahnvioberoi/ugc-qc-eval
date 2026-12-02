# UGC Moderation Quality Evaluation Harness

A Python and SQLite project that evaluates whether a candidate content-moderation classifier can safely replace a legacy classifier. It compares predictions on **400 synthetic place reviews** and applies quality gates before recommending promotion.

**Tech stack:** Python · SQLite · SQL window functions and joins · `unittest` · GitHub Actions

> **Scope:** Both classifiers are rule-based simulations, not machine learning or LLM models. All reviews are synthetic; this is an evaluation-workflow prototype, not a production moderation system.

## What it does

- **Creates an adversarial test set:** Generates labeled reviews covering personally identifiable information (PII), keyword stuffing, vandalism, and clean content, including obfuscated examples.
- **Reconciles classifier results in SQL:** Uses `ROW_NUMBER()` to select the latest verdict per item and classifier, then `FULL OUTER JOIN` to retain items scored by only one classifier.
- **Applies a promotion gate:** Checks that precision stays within a 2-percentage-point tolerance, recall improves, at least 75% of items receive an automatic verdict, and no harmful-content class loses recall.
- **Surfaces failure cases:** Lists classifier disagreements and mistakes both classifiers make. Includes an illustrative threshold-based check for shifts in harmful-content prevalence.
- **Verifies behavior:** Includes 12 unit tests and a GitHub Actions workflow.

## Run locally

Requires Python 3.9+ with SQLite 3.39+ (for `FULL OUTER JOIN`). No third-party packages are needed.

```bash
python3 run.py
python3 -m unittest discover -s tests -t . -v
```

The runner prints both classifiers' precision, recall, and automatic-decision rate, the pass/fail result of each promotion gate, and examples for manual inspection.

## A regression the evaluation caught

An early version of the candidate classifier converted digits into letters to recognize obfuscated words. This inadvertently caused it to **miss ordinary numeric phone numbers**, even while aggregate recall improved.

The fix checks the original text for phone numbers before normalization. A dedicated regression test and a **per-class recall gate** guard against similar failures. The key lesson: aggregate quality improvements can hide regressions in individual safety categories.

## Code map

| File | Responsibility |
| --- | --- |
| [`data.py`](qc_eval/data.py) | Generate reproducible, labeled synthetic reviews |
| [`classifiers.py`](qc_eval/classifiers.py) | Implement legacy and candidate rule-based classifiers |
| [`store.py`](qc_eval/store.py) | Store verdicts, deduplicate runs, and compare models with SQL |
| [`metrics.py`](qc_eval/metrics.py) | Compute quality metrics, promotion gates, and failure samples |
| [`run.py`](run.py) | Run the end-to-end evaluation |
| [`test_qc.py`](tests/test_qc.py) | Exercise comparison logic and regression safeguards |

**Limitations:** The 400 reviews are sampled from a small set of handcrafted templates, so evaluation scores are not representative of real-world performance. The project does not train or deploy ML models, use real user data, or operate a live human-review or drift-monitoring service.
