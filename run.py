"""Run the synthetic review-classifier evaluation: python3 run.py"""
from qc_eval import data, classifiers, store, metrics


def main():
    items = data.generate()
    con = store.connect()
    store.load_labels(con, items)
    store.record(con, "legacy", classifiers.legacy, items)
    store.record(con, "candidate", classifiers.candidate, items)
    store.record(con, "candidate", classifiers.candidate, items[:20], run_seq=2)
    rows = store.compare(con)
    res = metrics.qc_gate(rows)
    print(f"Items evaluated: {len(rows)}")
    for name in ("legacy", "candidate"):
        m = res[name]
        print(f"{name:10} precision={m['precision']}  recall={m['recall']}  auto_rate={m['auto_rate']}")
    print("\nQC gate:")
    for check, ok in res["checks"].items():
        print(f"  [{'PASS' if ok else 'FAIL'}] {check}")
    for label, (lo, ca) in metrics.regressions(rows).items():
        print(f"  regression in {label}: legacy recall {lo} -> candidate {ca}")
    print("Decision:", "PROMOTE candidate" if res["pass"] else "HOLD: investigate")
    print("\nDisagreement samples (for human review):")
    for r in metrics.disagreements(rows):
        print(f"  {r['item_id']} truth={r['truth']} legacy={r['legacy']} candidate={r['candidate']} | {r['text'][:50]}")
    print("\nBoth models wrong (needs new rules or labels):")
    for r in metrics.shared_errors(rows):
        print(f"  truth={r['truth']} both={r['candidate']} | {r['text'][:60]}")


if __name__ == "__main__":
    main()
