# Fantasy Trader 🐉⚔️

A fantasy-themed stock market trading simulation game built with Python and Tkinter.

## 🎮 About

Fantasy Trader is a turn-based trading game where you buy and sell magical items in a dynamic market. Watch prices fluctuate based on volatility, manage your inventory, and react to random events that affect the market!

## ✨ Features

- **Dynamic Market System**: Prices change daily based on each product's volatility
- **Inventory Management**: Buy low, sell high, and track your net worth
- **Random Events**: Market events like "Dragon Sighting" or "Elven Festival" affect specific product prices
- **Product Variety**: Trade rare items like Dragon Scales, Phoenix Feathers, Wizard's Tomes, and more
- **Rarity System**: Items range from Common to Legendary with different stock replenishment rates
- **Day Tracker**: Monitor game progression and plan your trading strategy

## 🚀 Getting Started

### Prerequisites

- Python 3.12+
- tkinter (usually comes with Python, but on Linux you may need to install it separately)

### Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd fantasy_trader
   ```

2. **Set up virtual environment**
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate  # On Linux/macOS
   # .venv\Scripts\activate   # On Windows
   ```

3. **Install dependencies** (if any are added later)
   ```bash
   pip install -r requirements.txt
   ```

4. **Install tkinter** (Linux only, if needed)
   ```bash
   # Debian/Ubuntu
   sudo apt update
   sudo apt install python3-tk

   # Fedora/RHEL
   sudo dnf install python3-tkinter
   ```

### Running the Game

From the project root directory:

```bash
python3 -m src.main
```

## 🎯 How to Play

1. **Start the Game**: Click "Start Game" on the welcome screen
2. **Browse the Market**: View available products with their current prices, stock, and rarity
3. **Buy Items**: Select a product, enter an amount, and click "Buy Selected"
4. **Sell Items**: Select items from your inventory and click "Sell Selected"
5. **Advance Time**: Click "Next Day" to:
   - Update market prices based on volatility
   - Replenish stock
   - Trigger random events (20% chance)
6. **Check Events**: Click on events in the left panel to see their flavor text and effects

## 📁 Project Structure

```
fantasy_trader/
├── src/
│   ├── core/              # Core game logic
│   │   ├── event_manager.py    # Event system
│   │   ├── market.py           # Market management
│   │   ├── player.py           # Player & Inventory classes
│   │   ├── product.py          # Product class & loader
│   │   └── trader_logic.py     # Game simulation logic
│   ├── ui/                # User interface
│   │   └── main_window.py      # Tkinter GUI
│   ├── data/              # Game data (JSON)
│   │   ├── events.json         # Random events
│   │   └── products.json       # Product catalog
│   ├── __init__.py        # Package marker
│   └── main.py            # Entry point
├── .venv/                 # Virtual environment (not tracked)
├── .gitignore
├── README.md
└── requirements.txt
```

## 🛠️ Development Status

**Work in Progress** - This project is actively being developed. Planned features include:

- [ ] Save/load game functionality
- [ ] More event types with complex effects
- [ ] Trading goals/achievements
- [ ] Market trends and historical price charts
- [ ] Tutorial/help system
- [ ] Sound effects and enhanced UI

## 🎲 Game Mechanics

### Price Volatility
Each product has a volatility factor (0.0 to 1.0) that determines how much its price can fluctuate daily:
- Low volatility (~0.1): Stable prices
- High volatility (~0.5): Wild price swings

### Stock Replenishment
Items restock each day based on rarity:
- **Common**: 50 ± 25%
- **Uncommon**: 30 ± 50%
- **Rare**: 10 ± 75%
- **Epic**: 7 ± 90%
- **Legendary**: 5 ± 100%

### Events
Random events have a 20% chance to trigger each day and can:
- Modify prices (e.g., x1.5 multiplier)
- Affect specific products
- Add bonus stock

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

**Note**: While this prototype is open-source under MIT, any commercial Steam release may use a different license and include proprietary assets.


## 🤝 Contributing

This is a learning/personal project. Suggestions and feedback are welcome!

## 👤 Author

**ciminodj**

---

*Note: This is a work-in-progress project and features are subject to change.*