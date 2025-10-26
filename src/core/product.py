import json
from pathlib import Path

def _products_path():
    """
    Prefer a data/ directory at the package root (src/data/products.json).
    Fallback to the legacy location next to this module for compatibility.
    """
    pkg_root = Path(__file__).resolve().parents[1]  # points to src/
    candidate = pkg_root / "data" / "products.json"
    if candidate.exists():
        return candidate

    # legacy location (next to this module)
    legacy = Path(__file__).resolve().parent / "products.json"
    if legacy.exists():
        return legacy

    # return preferred candidate so callers get a FileNotFoundError with the expected path
    return candidate

file_path = _products_path()

class Product:
    def __init__ (self, name, base_price, volatility, rarity, description=None):
        self.name = name
        self.base_price = base_price
        self.volatility = volatility
        self.rarity = rarity
        self.description = description
        self.past_prices = [base_price]
        self.stock = 0
    
    def __repr__ (self):
        return f"Product(name={self.name}, base_price={self.base_price}, volatility={self.volatility}, rarity={self.rarity}, description={self.description})"

    def update_price(self, new_price):
        self.past_prices.append(new_price)
        self.base_price = round(new_price, 2)

    def update_stock(self, amount):
        self.stock = amount

def load_product_from_json(product):
    with open(file_path, 'r') as file:
        products_data = json.load(file)
        for item in products_data:
            if item['name'] == product:
                product_instance = Product(
                    name=item['name'],
                    base_price=item['base_price'],
                    volatility=item['volatility'],
                    rarity=item['rarity']
                )
                return product_instance
    print(f"Product '{product}' not found in the product list.")
    return None

def load_multiple_products_from_json(products):
    loaded_products = []
    for product in products:
        product_instance = load_product_from_json(product)
        if product_instance:
            loaded_products.append(product_instance)
    return loaded_products

def load_all_products_from_json():
    loaded_products = []
    with open(file_path, 'r') as file:
        products_data = json.load(file)
        for item in products_data:
            product_instance = Product(
                name=item['name'],
                base_price=item['base_price'],
                volatility=item['volatility'],
                rarity=item['rarity'],
                description=item['description']
            )
            loaded_products.append(product_instance)
    return loaded_products
