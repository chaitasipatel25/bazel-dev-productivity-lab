import unittest

from services.inventory.service import check_inventory


class InventoryTest(unittest.TestCase):

    def test_available_inventory(self):
        result = check_inventory("abc-123", 25)

        self.assertEqual(result["sku"], "ABC-123")
        self.assertEqual(result["available"], 25)
        self.assertEqual(result["status"], "IN_STOCK")

    def test_out_of_stock(self):
        result = check_inventory("abc-123", 0)

        self.assertEqual(result["status"], "OUT_OF_STOCK")

    def test_negative_inventory(self):
        with self.assertRaises(ValueError):
            check_inventory("abc-123", -1)


if __name__ == "__main__":
    unittest.main()
