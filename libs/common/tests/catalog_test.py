import unittest

from common.catalog import calculate_total, normalize_sku


class CatalogTest(unittest.TestCase):

    def test_normalize_sku(self):
        self.assertEqual(normalize_sku(" abc-123 "), "ABC-123")

    def test_empty_sku(self):
        with self.assertRaises(ValueError):
            normalize_sku(" ")

    def test_calculate_total(self):
        self.assertEqual(calculate_total(10.50, 3), 31.50)

    def test_negative_price(self):
        with self.assertRaises(ValueError):
            calculate_total(-10, 2)


if __name__ == "__main__":
    unittest.main()
