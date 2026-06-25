import unittest
import os
import json
from main import Product, Inventory

TEST_DATA_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "test_data.json")

class TestInventory(unittest.TestCase):
    def setUp(self):
        # Очищуємо тестовий файл перед кожним тестом, якщо він існує
        if os.path.exists(TEST_DATA_FILE):
            os.remove(TEST_DATA_FILE)
        self.inventory = Inventory(data_file=TEST_DATA_FILE)

    def tearDown(self):
        # Очищуємо після тесту
        if os.path.exists(TEST_DATA_FILE):
            os.remove(TEST_DATA_FILE)

    def test_add_product(self):
        self.inventory.add_product("Молоко", "Молочні", 35.5, 10)
        self.assertEqual(len(self.inventory.products), 1)
        self.assertEqual(self.inventory.products[0].name, "Молоко")
        self.assertEqual(self.inventory.products[0].price, 35.5)

        # Перевірка збереження у файл
        self.assertTrue(os.path.exists(TEST_DATA_FILE))
        with open(TEST_DATA_FILE, 'r', encoding='utf-8') as f:
            data = json.load(f)
            self.assertEqual(len(data), 1)
            self.assertEqual(data[0]["name"], "Молоко")

    def test_search_product(self):
        self.inventory.add_product("Хліб", "Випічка", 20.0, 50)
        self.inventory.add_product("Молоко", "Молочні", 35.5, 10)
        
        results = self.inventory.search_products("хліб")
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0].name, "Хліб")

        results = self.inventory.search_products("молочні")
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0].name, "Молоко")

    def test_update_product(self):
        product = self.inventory.add_product("Яблуко", "Фрукти", 15.0, 100)
        self.inventory.update_product(product.id, name="Яблуко Голден", price=18.0)
        
        updated_product = self.inventory.get_all_products()[0]
        self.assertEqual(updated_product.name, "Яблуко Голден")
        self.assertEqual(updated_product.price, 18.0)
        # Категорія та кількість не повинні змінитись
        self.assertEqual(updated_product.category, "Фрукти")
        self.assertEqual(updated_product.quantity, 100)

    def test_delete_product(self):
        product = self.inventory.add_product("Кефір", "Молочні", 30.0, 15)
        self.assertEqual(len(self.inventory.get_all_products()), 1)
        
        result = self.inventory.delete_product(product.id)
        self.assertTrue(result)
        self.assertEqual(len(self.inventory.get_all_products()), 0)

if __name__ == "__main__":
    unittest.main()
