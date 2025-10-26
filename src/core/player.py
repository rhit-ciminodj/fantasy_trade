from .product import Product
from typing import Optional

class Player:
    def __init__ (self, name: str, gold: int, inventory: Optional['Inventory'] = None):
        self.name = name
        self.gold = gold
        self.inventory = inventory if inventory else Inventory()
        self.past_gold = [gold]
    
    def __repr__ (self):
        return f"Player(name={self.name}, gold={self.gold}, inventory={self.inventory})"
    
    def add_gold(self, amount):
        if amount < 0:
            raise ValueError("Amount to add must be non-negative")
        self.gold += amount
        self.past_gold.append(self.gold)

    def subtract_gold(self, amount):
        if amount < 0:
            raise ValueError("Amount to subtract must be non-negative")
        if amount > self.gold:
            raise ValueError("Not enough gold")
        self.gold -= amount
        self.past_gold.append(self.gold)

    def buy_items(self, product: Product, amount: int):
        if amount <= 0:
            raise ValueError("Amount must be positive")
        if product.stock < amount:
            raise ValueError("Not enough stock available")
        total_cost = product.base_price * amount
        if total_cost > self.gold:
            raise ValueError("Not enough gold to buy items")
        self.subtract_gold(total_cost)
        self.inventory.add_items(product, amount)
        product.update_stock(product.stock - amount)

    def sell_items(self, product: Product, amount: int):
        if amount <= 0:
            raise ValueError("Amount must be positive")
        self.inventory.remove_items(product, amount)
        total_revenue = product.base_price * amount
        self.add_gold(total_revenue)
        product.update_stock(product.stock + amount)

    def get_inventory(self):
        return self.inventory

    def get_item_quantity(self, product: Product):
        return self.inventory.get_quantity(product)


class Inventory:
    def __init__(self):
        self.items: dict[str, int] = {}

    def __repr__(self):
        return f"Inventory(items={self.items})"

    def add_items(self, item: Product, amount: int):
        if amount <= 0:
            raise ValueError("Amount must be positive")
        key = item.name
        if key in self.items:
            self.items[key] += amount
        else:
            self.items[key] = amount

    def remove_items(self, item: Product, amount: int):
        if amount <= 0:
            raise ValueError("Amount must be positive")
        key = item.name
        if key in self.items:
            held = self.items[key]
            if amount > held:
                raise ValueError("Don't have enough")
            else:
                new_qty = held - amount
                if new_qty:
                    self.items[key] = new_qty
                else:
                    del self.items[key]
        else:
            raise ValueError("You do not own that item")
    
    def get_quantity(self, item: Product):
        return self.items.get(item.name, 0)
    
