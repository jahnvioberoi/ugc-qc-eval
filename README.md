# Moderation Model Migration: QC Evaluation Harness

A small **Python + SQLite** portfolio project simulating quality control for a migration from a legacy content-moderation classifier to a candidate classifier on **400 synthetic place reviews**. Built with AI assistance as a learning project.

> **Important:** Both "models" are **deterministic rule-based classifiers**, not machine learning or LLM models. The examples are fictional and do not use Google Maps, internal systems, user data, or production infrastructure. Scores are from deliberately simple synthetic cases; they are not evidence of real-world classifier accuracy.

## What it demonstrates

- **Adversarial benchmark data:** Includes obfuscated email addresses, phone numbers, keyword-stuffing, and vandalism examples, plus tricky clean cases.
- **SQL verdict comparisons:** Uses `ROW_NUMBER()` to keep the latest verdict per item/model and a `FULL OUTER JOIN` to preserve items processed by either model.
- **Promotion quality gate:** Checks precision retention (maximum 2 percentage-point drop), recall improvement, candidate automatic-decision rate (at least 75%), and no regression in recall for any harmful class.
- **Human review and failure analysis:** Surfaces model disagreements and shared mistakes; rule systems may abstain and route items to reviewers.
- **Simple drift threshold:** Flags an absolute harmful-content prevalence change exceeding a given tolerance. This is a demonstration function, **not** ongoing drift monitoring.
- **Regression tests:** 12 unit tests, including a test protecting plain phone-number detection.

## Quick start

Requires Python 3.9+ and **SQLite 3.39+** for `FULL OUTER JOIN`. Uses only the Python standard library.

```bash
python3 run.py
python3 -m unittest discover -s tests -t . -v
```

### Example on the fixed synthetic dataset

```text
Items evaluated: 400
legacy     precision=0.699  recall=0.712  auto_rate=0.885
candidate  precision=0.766  recall=1.0  auto_rate=1.0

QC gate:
  [PASS] precision held
  [PASS] recall improved
  [PASS] auto rate above floor
  [PASS] no class regressed
Decision: PROMOTE candidate
```

These unusually favorable numbers reflect a small, easy, hand-constructed dataset and should not be used as estimates of real model performance.

## Project structure

| File | Purpose |
|---|---|
| `qc_eval/data.py` | Deterministic synthetic place-review dataset |
| `qc_eval/classifiers.py` | Legacy and candidate rule-based classifiers |
| `qc_eval/store.py` | SQLite tables, SQL deduplication, and full outer join |
| `qc_eval/metrics.py` | Precision/recall, per-class regression, promotion gates, disagreement and drift checks |
| `run.py` | End-to-end comparison and console report |
| `tests/test_qc.py` | 12 automated tests |
| `.github/workflows/tests.yml` | CI tests and smoke run on commits and pull requests |

## Engineering story: aggregate improvements hid a regression

An early candidate implementation normalized digits into letters to detect leetspeak. That accidentally caused the classifier to **miss ordinary numeric phone numbers**, even as aggregate recall improved. The implementation was corrected to check the raw input for phone numbers, and a per-class regression gate and unit test were added.

This illustrates why a migration should not be approved on aggregate metrics alone: important categories can regress while the overall score improves.

## Scope and limitations

This is **not** a production model-migration pipeline. It does not run real ML, Gemini, or LLM inference; it does not perform model training or retraining, use real place reviews, access Google Maps systems, deploy a reviewer interface, or continuously monitor drift. Thresholds were chosen for demonstration, not based on policy or production SLAs.

The value of the project is in its **quality-control design**: label-based evaluation, SQL reconciliation, rollout gates, negative testing, and transparent failure analysis.

## Resume-ready bullet

> Built a Python/SQLite evaluation harness comparing rule-based legacy and candidate content-moderation classifiers on 400 synthetic place reviews; implemented SQL verdict deduplication and full outer joins, precision/recall and per-class quality gates, human-review routing, drift-threshold checks, and 12 automated tests.
