import unittest

from services.orders.service import create_order


class OrdersTest(unittest.TestCase):

    def test_create_order(self):
        result = create_order("abc-123", 10.50, 3)

        self.assertEqual(result["sku"], "ABC-123")
        self.assertEqual(result["quantity"], 3)
        self.assertEqual(result["total"], 31.50)
        self.assertEqual(result["status"], "CREATED")

    def test_invalid_order(self):
        with self.assertRaises(ValueError):
            create_order("", 10.50, 3)


if __name__ == "__main__":
    unittest.main()
