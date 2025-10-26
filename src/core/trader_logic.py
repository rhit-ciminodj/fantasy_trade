from .player import Player
from .market import Market
from .product import Product
from .event_manager import EventManager
import random

rarity_key = ['common', 'uncommon', 'rare', 'epic', 'legendary']


#default values
stock_replenish_amounts = {
    "common": 50,
    "uncommon": 30,
    "rare": 10,
    "epic": 7,
    "legendary": 5
}

def adjust_replenish_amounts(rarity, new_amount):
    if rarity not in rarity_key:
        raise KeyError(f"Unknown Rarity: {rarity}")
    stock_replenish_amounts[rarity] = new_amount

stock_replenish_variation_percent = {
    "common": 25,
    "uncommon": 50,
    "rare": 75,
    "epic": 90,
    "legendary": 100
}

def adjust_replenish_percent(rarity, new_percent):
    if rarity not in rarity_key:
        raise KeyError(f"Unknown Rarity: {rarity}")
    stock_replenish_variation_percent[rarity] = new_percent

def get_replenish_amount(rarity):
    if rarity not in rarity_key:
        raise KeyError(f"Unknown Rarity: {rarity}")
    base_amount = stock_replenish_amounts[rarity]
    variation_percent = stock_replenish_variation_percent[rarity]
    
    #Goes from 1 to variation percent, does this because it later calls from negative of this value to positive, so there is no need to randomize from -var percent to positive var percent.
    variation_amount = int(base_amount * random.randint(1, variation_percent) / 100)
    to_replenish = base_amount + random.randint(-variation_amount, variation_amount)

    #If legendary draws -100, make sure it still repleneshes by 1
    return max(1, to_replenish)

def calculate_player_net_worth(player: Player, market: Market):
    net_worth = player.gold
    for item in player.get_inventory().items.keys():
        product = market.find_product_by_name(item)
        if product:
            net_worth += product.base_price * player.get_item_quantity(product)
    return net_worth

def day_passes(player: Player, market: Market):
    for product in market.list_products():
        update_market_prices(product)
        update_stock(product)

def update_stock(product: Product):
        to_add_var = get_replenish_amount(product.rarity)
        stock_to_replenish = random.randint(-to_add_var, to_add_var)
        current_stock = product.stock + stock_to_replenish
        if current_stock < 0:
            product.update_stock(0)
            return
        product.update_stock(current_stock)

def update_market_prices(product: Product):
    # clamp volatility to a sensible range (0.0 .. 1.0) and optionally cap extreme moves
    v = max(0.0, min(product.volatility, 1.0))   # ensure 0 <= v <= 1
    v = min(v, 0.5)  # optional hard cap: at most ±50% daily move

    change_percent = random.uniform(-v, v)
    new_price = round(max(1, product.base_price * (1 + change_percent)), 2)
    product.update_price(new_price)

def determine_event_occurence(chance_percent: float) -> bool:
    roll = random.uniform(0, 100)
    return roll < chance_percent

def trigger_random_event(event_manager: EventManager, market: Market | None = None, chance_percent: float = 0.0, rng=None):
    rng = rng or random
    if chance_percent <= 0 or event_manager is None:
        return None

    # single roll to decide whether any event occurs
    if rng.uniform(0, 100) >= chance_percent:
        return None

    events = event_manager.list_events() or []
    if not events:
        return None

    event = rng.choice(events)
    event_manager.trigger_event(event.name)
    return event