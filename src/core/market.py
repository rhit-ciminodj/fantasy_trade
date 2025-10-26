from .product import Product, load_all_products_from_json

starting_stocks = {
    'common': 100,
    'uncommon': 50,
    'rare': 20,
    'epic': 10,
    'legendary': 5
}

def adjust_starting_stock(rarity, new_stock):
    if rarity not in starting_stocks:
        raise KeyError(f"Unknown Rarity: {rarity}")
    starting_stocks[rarity] = new_stock

class Market:
    def __init__(self, products: list[Product] | None = None):
        self.products = products if products is not None else load_all_products_from_json()
        for product in self.products:
            # Use starting stock for this rarity, default to 50 if rarity not found
            product.stock = starting_stocks.get(product.rarity, 50)

    def list_products(self):
        return self.products
    
    def find_product_by_name(self, name: str):
        for product in self.products:
            if product.name == name:
                return product
        return None
    
    def change_product_price(self, name: str, new_price: float):
        product = self.find_product_by_name(name)
        if product:
            product.update_price(new_price)
            return True
        return False
    
    def display_market(self):
        for product in self.products:
            print(f"{product.name}: {product.base_price} gold (Volatility: {product.volatility}, Rarity: {product.rarity}, Stock: {product.stock})")
