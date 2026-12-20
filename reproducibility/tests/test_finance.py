"""Synthetic unit tests: no published research records or external downloads."""
import tempfile
import unittest
from decimal import Decimal
from pathlib import Path
import pandas as pd
from finance import FEATURES, prepare_matrix, ward


class FinanceTests(unittest.TestCase):
    def test_accounting_and_missing_declaration(self):
        population = {"3100001": ("Synthetic A", 100), "3100002": ("Synthetic B", 200)}
        data = {"3100001": [("Despesas Exceto Intraorçamentárias", Decimal("1000")),
                             ("02 - Synthetic function", Decimal("1000"))]}
        matrix, audit, _ = prepare_matrix(data, population)
        self.assertEqual(matrix.total_pc.tolist(), [10])
        self.assertEqual(matrix["02"].tolist(), [10])
        self.assertEqual(audit.status.tolist(), ["included", "missing_declaration"])

    def test_ward(self):
        matrix = pd.DataFrame({"codigo_ibge": [f"synthetic-{i}" for i in range(6)],
                               **{feature: [1, 2, 3, 20, 21, 22] for feature in FEATURES}})
        with tempfile.TemporaryDirectory() as path:
            result = ward(matrix, path)
            self.assertEqual(result["k"], 2)
            self.assertEqual(result["n"], 6)
            self.assertGreater(result["silhouette"], 0.5)
            self.assertTrue((Path(path) / "dendrogram.png").is_file())

    def test_rejects_invalid_matrix(self):
        matrix = pd.DataFrame({"codigo_ibge": ["a", "b", "c"],
                               **{feature: [1, -2, 3] for feature in FEATURES}})
        with tempfile.TemporaryDirectory() as path:
            with self.assertRaises(ValueError):
                ward(matrix, path)


if __name__ == "__main__":
    unittest.main()
