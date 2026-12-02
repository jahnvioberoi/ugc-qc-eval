"""Metrics and the quality-control gate. Pure functions, easy to test."""

HARMFUL = ("pii", "stuffing", "vandalism")


def auto_rate(rows, model):
    """Share of items the model decided itself (not sent to a human)."""
    decided = [r for r in rows if r[model] is not None]
    return len(decided) / len(rows) if rows else 0.0


def precision_recall(rows, model):
    """Micro-averaged over harmful classes. A human-routed item counts as no verdict."""
    tp = fp = fn = 0
    for r in rows:
        pred, truth = r[model], r["truth"]
        pred_harm = pred in HARMFUL
        truth_harm = truth in HARMFUL
        if pred_harm and pred == truth:
            tp += 1
        elif pred_harm:
            fp += 1
            if truth_harm:
                fn += 1          # right to flag, wrong class: also a miss for the true class
        elif truth_harm:
            fn += 1
    p = tp / (tp + fp) if tp + fp else 0.0
    r_ = tp / (tp + fn) if tp + fn else 0.0
    return round(p, 3), round(r_, 3)


def class_recall(rows, model, label):
    """Recall for one harmful class: how many true items of this class were caught."""
    truth = [r for r in rows if r["truth"] == label]
    if not truth:
        return None
    return round(sum(r[model] == label for r in truth) / len(truth), 3)


def regressions(rows, tolerance=0.0):
    """Classes where the candidate catches fewer items than the legacy model."""
    out = {}
    for label in HARMFUL:
        lo, ca = class_recall(rows, "legacy", label), class_recall(rows, "candidate", label)
        if lo is not None and ca < lo - tolerance:
            out[label] = (lo, ca)
    return out


def disagreements(rows, k=5):
    """Items where the models differ, for human inspection. Candidate-wrong first."""
    diff = [r for r in rows if r["legacy"] != r["candidate"]]
    diff.sort(key=lambda r: (r["candidate"] == r["truth"], r["item_id"]))
    return diff[:k]


def shared_errors(rows, k=5):
    """Items where both models are wrong in the same way: disagreement sampling cannot see these."""
    both = [r for r in rows if r["legacy"] == r["candidate"] and r["candidate"] not in (None, r["truth"])]
    seen, out = set(), []
    for r in both:
        if r["text"] not in seen:
            seen.add(r["text"])
            out.append(r)
    return out[:k]


def qc_gate(rows, max_precision_drop=0.02, min_auto_rate=0.75):
    """Decide whether the candidate can replace the legacy model."""
    lp, lr = precision_recall(rows, "legacy")
    cp, cr = precision_recall(rows, "candidate")
    auto = auto_rate(rows, "candidate")
    checks = {
        "precision held": cp >= lp - max_precision_drop,
        "recall improved": cr > lr,
        "auto rate above floor": auto >= min_auto_rate,
        "no class regressed": not regressions(rows),
    }
    return {
        "legacy": {"precision": lp, "recall": lr, "auto_rate": round(auto_rate(rows, "legacy"), 3)},
        "candidate": {"precision": cp, "recall": cr, "auto_rate": round(auto, 3)},
        "checks": checks,
        "pass": all(checks.values()),
    }


def drift(baseline_rate, current_rate, tolerance=0.05):
    """Flag when the harmful-content rate moves more than the tolerance (absolute)."""
    return abs(current_rate - baseline_rate) > tolerance
