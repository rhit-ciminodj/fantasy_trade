import json
from pathlib import Path
from ..core.market import Market

def _events_path():
    # Robust path: locate events.json in the data/ directory at the package root
    pkg_root = Path(__file__).resolve().parents[1]  # points to src/
    candidate = pkg_root / "data" / "events.json"
    if candidate.exists():
        return candidate
    
    return candidate

file_path = _events_path()

class EventManager:
    def __init__(self, events: list["Event"] | None = None, market: Market | None = None):
        self.events = events if events is not None else load_all_events_from_json()
        self.market = market

    def list_events(self):
        return self.events
    
    def trigger_event(self, event_name: str):
        for event in self.events:
            if event.name == event_name:
                affected_products = event.affect_stock
                for product_name in affected_products:
                    product = self.market.find_product_by_name(product_name)
                    if product:
                        new_price = product.base_price * event.price_mod
                        product.update_price(new_price)
                return True
        return False
    
    def list_event_names(self):
        return [event.name for event in self.events]
                

                        

class Event:
    def __init__ (self, name, description, price_mod, affect_stock, added_stock=0):
        self.name = name
        self.description = description
        self.price_mod = price_mod
        self.affect_stock = affect_stock
        self.added_stock = added_stock

    def __repr__ (self):
        return f"Event(name={self.name}, description={self.description}, price_mod={self.price_mod}, affect_stock={self.affect_stock}, added_stock={self.added_stock})"
    
def load_all_events_from_json():
    loaded_events = []
    with open(file_path, 'r', encoding='utf-8') as file:
        events_data = json.load(file)
        for item in events_data:
            event_instance = Event(
                name=item['name'],
                description=item.get('flavor_text', item.get('description', '')),
                price_mod=item.get('price_modifier', item.get('price_mod', 1.0)),
                affect_stock=item.get('affected_products', item.get('affect_stock', [])),
                added_stock=item.get('added_stock', 0)
            )
            loaded_events.append(event_instance)
    return loaded_events