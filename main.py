import json
import os
import uuid

DATA_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data.json")

class Product:
    def __init__(self, name, category, price, quantity, product_id=None):
        self.id = product_id if product_id else str(uuid.uuid4())
        self.name = name
        self.category = category
        self.price = float(price)
        self.quantity = int(quantity)

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "category": self.category,
            "price": self.price,
            "quantity": self.quantity
        }

    @classmethod
    def from_dict(cls, data):
        return cls(
            name=data["name"],
            category=data["category"],
            price=data["price"],
            quantity=data["quantity"],
            product_id=data["id"]
        )
    
    def __str__(self):
        return f"ID: {self.id[:8]} | Назва: {self.name} | Категорія: {self.category} | Ціна: {self.price} грн | Кількість: {self.quantity} шт."


class Inventory:
    def __init__(self, data_file=DATA_FILE):
        self.data_file = data_file
        self.products = []
        self.load_data()

    def load_data(self):
        if os.path.exists(self.data_file):
            try:
                with open(self.data_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self.products = [Product.from_dict(item) for item in data]
            except Exception as e:
                print(f"Помилка при завантаженні даних: {e}")
                self.products = []
        else:
            self.products = []

    def save_data(self):
        try:
            with open(self.data_file, 'w', encoding='utf-8') as f:
                json.dump([p.to_dict() for p in self.products], f, ensure_ascii=False, indent=4)
        except Exception as e:
            print(f"Помилка при збереженні даних: {e}")

    def add_product(self, name, category, price, quantity):
        product = Product(name, category, price, quantity)
        self.products.append(product)
        self.save_data()
        return product

    def get_all_products(self):
        return self.products

    def search_products(self, query):
        query = query.lower()
        results = [p for p in self.products if query in p.name.lower() or query in p.category.lower()]
        return results

    def delete_product(self, product_id_prefix):
        for p in self.products:
            if p.id.startswith(product_id_prefix):
                self.products.remove(p)
                self.save_data()
                return True
        return False

    def update_product(self, product_id_prefix, name=None, category=None, price=None, quantity=None):
        for p in self.products:
            if p.id.startswith(product_id_prefix):
                if name: p.name = name
                if category: p.category = category
                if price is not None: p.price = float(price)
                if quantity is not None: p.quantity = int(quantity)
                self.save_data()
                return True
        return False


def get_float_input(prompt):
    while True:
        try:
            value = float(input(prompt))
            if value < 0:
                print("Значення не може бути від'ємним. Спробуйте ще раз.")
                continue
            return value
        except ValueError:
            print("Помилка: введіть коректне число.")

def get_int_input(prompt):
    while True:
        try:
            value = int(input(prompt))
            if value < 0:
                print("Значення не може бути від'ємним. Спробуйте ще раз.")
                continue
            return value
        except ValueError:
            print("Помилка: введіть коректне ціле число.")

def main_menu():
    inventory = Inventory()
    
    while True:
        print("\n--- Облік продуктів ---")
        print("1. Переглянути всі продукти")
        print("2. Додати продукт")
        print("3. Знайти продукт")
        print("4. Редагувати продукт")
        print("5. Видалити продукт")
        print("0. Вийти")
        
        choice = input("Оберіть дію: ")
        
        if choice == '1':
            products = inventory.get_all_products()
            if not products:
                print("Список продуктів порожній.")
            else:
                for p in products:
                    print(p)
                    
        elif choice == '2':
            name = input("Введіть назву продукту: ").strip()
            category = input("Введіть категорію: ").strip()
            if not name or not category:
                print("Назва та категорія не можуть бути порожніми.")
                continue
                
            price = get_float_input("Введіть ціну: ")
            quantity = get_int_input("Введіть кількість: ")
            
            inventory.add_product(name, category, price, quantity)
            print("Продукт успішно додано!")
            
        elif choice == '3':
            query = input("Введіть назву або категорію для пошуку: ").strip()
            if not query:
                continue
            results = inventory.search_products(query)
            if results:
                print(f"Знайдено {len(results)} продуктів:")
                for p in results:
                    print(p)
            else:
                print("Продуктів не знайдено.")
                
        elif choice == '4':
            product_id = input("Введіть ID продукту для редагування (можна перші 8 символів): ").strip()
            
            # Шукаємо чи є такий
            found = [p for p in inventory.products if p.id.startswith(product_id)]
            if not found:
                print("Продукт з таким ID не знайдено.")
                continue
                
            p = found[0]
            print(f"Редагування продукту: {p.name}")
            
            name = input(f"Нова назва (залиште порожнім, щоб не змінювати - поточна '{p.name}'): ").strip()
            category = input(f"Нова категорія (залиште порожнім, щоб не змінювати - поточна '{p.category}'): ").strip()
            
            price_str = input(f"Нова ціна (залиште порожнім, щоб не змінювати - поточна '{p.price}'): ").strip()
            price = None
            if price_str:
                try:
                    price = float(price_str)
                except ValueError:
                    print("Помилка: некоректна ціна, зміна ціни проігнорована.")
                    
            quantity_str = input(f"Нова кількість (залиште порожнім, щоб не змінювати - поточна '{p.quantity}'): ").strip()
            quantity = None
            if quantity_str:
                try:
                    quantity = int(quantity_str)
                except ValueError:
                    print("Помилка: некоректна кількість, зміна кількості проігнорована.")
            
            # Якщо користувач ввів пробіли замість порожнього рядка
            name = name if name else None
            category = category if category else None
            
            if inventory.update_product(product_id, name, category, price, quantity):
                print("Продукт успішно оновлено!")
            else:
                print("Помилка при оновленні.")
                
        elif choice == '5':
            product_id = input("Введіть ID продукту для видалення (можна перші 8 символів): ").strip()
            if inventory.delete_product(product_id):
                print("Продукт видалено!")
            else:
                print("Продукт з таким ID не знайдено.")
                
        elif choice == '0':
            print("Вихід з програми. Дані збережено.")
            break
        else:
            print("Невідома команда. Будь ласка, оберіть дію з меню.")

if __name__ == "__main__":
    main_menu()
