import unittest
from qc_eval import data, classifiers, store, metrics


class Tests(unittest.TestCase):
    def setUp(self):
        self.items = data.generate()
        self.con = store.connect()
        store.load_labels(self.con, self.items)
        store.record(self.con, "legacy", classifiers.legacy, self.items)
        store.record(self.con, "candidate", classifiers.candidate, self.items)

    def test_data_is_repeatable(self):
        self.assertEqual(data.generate(50, seed=1), data.generate(50, seed=1))

    def test_legacy_misses_obfuscated_email(self):
        self.assertNotEqual(classifiers.legacy("Contact rahul dot k at example dot com for a deal."), "pii")

    def test_candidate_catches_obfuscated_email(self):
        self.assertEqual(classifiers.candidate("Contact rahul dot k at example dot com for a deal."), "pii")

    def test_dedup_keeps_latest_verdict(self):
        con = store.connect()
        store.load_labels(con, [{"item_id": "X", "text": "t", "label": "clean"}])
        con.execute("INSERT INTO verdicts VALUES ('X','legacy','pii',1)")
        con.execute("INSERT INTO verdicts VALUES ('X','legacy','clean',2)")
        con.execute("INSERT INTO verdicts VALUES ('X','candidate','clean',1)")
        rows = store.compare(con)
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["legacy"], "clean")

    def test_outer_join_keeps_item_scored_by_one_model(self):
        con = store.connect()
        store.load_labels(con, [{"item_id": "Y", "text": "t", "label": "clean"}])
        con.execute("INSERT INTO verdicts VALUES ('Y','candidate','clean',1)")
        rows = store.compare(con)
        self.assertEqual((rows[0]["legacy"], rows[0]["candidate"]), (None, "clean"))

    def test_precision_recall_simple(self):
        rows = [
            {"truth": "pii", "m": "pii"},
            {"truth": "clean", "m": "pii"},
            {"truth": "pii", "m": "clean"},
        ]
        self.assertEqual(metrics.precision_recall(rows, "m"), (0.5, 0.5))

    def test_human_routed_item_is_not_a_flag(self):
        rows = [{"truth": "pii", "m": None}]
        self.assertEqual(metrics.precision_recall(rows, "m"), (0.0, 0.0))

    def test_gate_fails_when_precision_drops(self):
        rows = ([{"truth": "pii", "legacy": "pii", "candidate": "clean"}] * 5 +
                [{"truth": "clean", "legacy": "clean", "candidate": "pii"}] * 5)
        self.assertFalse(metrics.qc_gate(rows)["pass"])

    def test_gate_passes_on_sample_data(self):
        rows = store.compare(self.con)
        self.assertTrue(metrics.qc_gate(rows)["pass"])

    def test_candidate_still_catches_plain_phone_number(self):
        self.assertEqual(classifiers.candidate("Call the owner on 98765 43210 for a discount."), "pii")

    def test_gate_fails_if_one_class_regresses(self):
        rows = ([{"truth": "pii", "legacy": "pii", "candidate": "clean"}] * 2 +
                [{"truth": "vandalism", "legacy": "clean", "candidate": "vandalism"}] * 6)
        res = metrics.qc_gate(rows)
        self.assertFalse(res["checks"]["no class regressed"])
        self.assertFalse(res["pass"])

    def test_drift_flag(self):
        self.assertTrue(metrics.drift(0.30, 0.40))
        self.assertFalse(metrics.drift(0.30, 0.32))


if __name__ == "__main__":
    unittest.main()
