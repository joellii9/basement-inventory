from datetime import date, timedelta
import json

class Article:
    def __init__(self, name, quantity, unit, barcode=None):
        self.name = name
        self.quantity = quantity
        self.unit = unit
        self.barcode = barcode

    def __str__(self):
        return f"{self.name}: {self.quantity} {self.unit}"

    def add_quantity(self, amount):
        if amount <= 0:
            raise ValueError("Amount must be positive.")
        self.quantity += amount

    def remove_quantity(self, amount):
        if amount <= 0:
            raise ValueError("Amount must be positive.")
        if amount > self.quantity:
            raise ValueError(f"Nicht genug {self.name} vorhanden (nur {self.quantity} {self.unit}).")
        
        self.quantity -= amount
        return True

    def to_dict(self):
        return {
            "type": "article",
            "name": self.name,
            "quantity": self.quantity,
            "unit": self.unit,
            "barcode": str(self.barcode) if self.barcode is not None else None
        }

class Food(Article):
    def __init__(self, name, quantity, unit, expiration_date, barcode=None):
        super().__init__(name, quantity, unit, barcode)
        self.expiration_date = date.fromisoformat(expiration_date)

    def is_expired(self):
        return self.days_until_expiry() < 0

    def days_until_expiry(self):
        delta = self.expiration_date - date.today()
        return delta.days

    def to_dict(self):
        return super().to_dict() | {"type": "food", "expiration_date": self.expiration_date.isoformat()}

    def __str__(self):
        text = super().__str__()
        return f"{text}, expires on {self.expiration_date.strftime('%d.%m.%Y')}"

class Basement:
    def __init__(self):
        self.articles = {}

    def add_article(self, article):
        key = article.name.lower()
        if key in self.articles:
            self.articles[key].add_quantity(article.quantity)
        else:
            self.articles[key] = article

    def find_article(self, name):
        key = name.lower()
        if key not in self.articles:
            raise ValueError(f"Article {name} is not in the basement")
        return self.articles.get(name.lower())

    def remove_article(self, name):
        key  = name.lower()
        if key in self.articles:
            del self.articles[key]
            return True
        raise ValueError(f"Article {name} is not in the basement")

    def get_expiring_soon(self, days):
        expiring = {}
        for article in self.articles.values():
            if isinstance(article, Food) and article.days_until_expiry() <= days:
                expiring[article.name] = article
        return expiring

    def __str__(self):
        if not self.articles:
            return "Keller ist leer."
        
        lines = []
        for article in self.articles.values():
            lines.append(str(article))
        return "\n".join(lines)

    def save(self, filename):
        data = []
        for article in self.articles.values():
            data.append(article.to_dict())

        with open(filename, "w", encoding="utf-8") as file:
            json.dump(data, file, indent=2, ensure_ascii=False)

    def load(self, filename):
        try:
            with open(filename, "r", encoding="utf-8") as file:
                data = json.load(file)
        except FileNotFoundError:
            return False

        for item in data:
            if item["type"] == "food":
                article = Food(item["name"], item["quantity"], item["unit"], item["expiration_date"], item.get("barcode"))
            else:
                article = Article(item["name"], item["quantity"], item["unit"], item.get("barcode"))
            self.add_article(article)
        return True

    def find_by_barcode(self, code):
        if not code:
            raise ValueError("No barcode given")
        for article in self.articles.values():
            if article.barcode == code:
                return article
        raise ValueError(f"Article {code} is not in the basement")
        
        






# def main():
#     basement = Basement()
#     if not basement.load("data/basement.json"):
#         print("No data found")

#     while True:
#         print("\n=== Keller ===")
#         print("1. Alles anzeigen")
#         print("2. Artikel hinzufügen")
#         print("3. Artikel entnehmen")
#         print("4. Bald ablaufend")
#         print("5. Speichern und beenden")

#         choice = input("Auswahl: ")    

#         if choice == "1":
#             print(basement)
#         elif choice == "2":
#             name = input("Name of the article: ")
#             atricle_type = input("Article or food: ")
#             while atricle_type.lower() != "article" and atricle_type.lower() != "food":
#                 print(f"The avialable types are 'article' or 'food' and you entered {atricle_type}")
#                 atricle_type = input("Article or food: ")
#             quantity = input("Quantity of the product: ")
#             unit = input("Unit of the product: ")
#             if atricle_type.lower() == "article":
#                 basement.add_article(Article(name, int(quantity), unit))
#             else:
#                 expiration_date = input("Expiration date of the food product: ")
#                 basement.add_article(Food(name, int(quantity), unit, expiration_date))

#         elif choice == "5":
#             basement.save("basement.json")
#             print("Gespeichert. Tschüss!")
#             break
#         else:
#             print("Ungültige Auswahl.")


# if __name__ == "__main__":
#     main()               




