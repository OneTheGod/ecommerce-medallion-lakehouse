import unittest
from src.generator import generate_orders
from src.validate import validate_records

class TestValidate(unittest.TestCase):
    def test_validate_splits_valid_and_quarantine(self) -> None:
        rows = generate_orders("2026-12-22", n_orders=200, seed=123)
        valid, quarantine = validate_records(rows)
        self.assertGreater(len(valid), 0)
        self.assertGreater(len(quarantine), 0)
