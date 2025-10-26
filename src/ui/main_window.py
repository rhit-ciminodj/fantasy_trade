import tkinter as tk
from tkinter import ttk, messagebox

from ..core.market import Market
from ..core.player import Player
from ..core.trader_logic import day_passes, calculate_player_net_worth, trigger_random_event


class MainWindow:
    def __init__(self, root, player: Player, market: Market, event_manager=None):
        self.root = root
        self.root.title("Fantasy Trader")
        self.player = player
        self.market = market
        self.event_manager = event_manager

        # layout root
        self.root.columnconfigure(0, weight=1)
        self.root.columnconfigure(1, weight=0)  # inventory column
        self.root.rowconfigure(1, weight=1)

        self.main_frame = ttk.Frame(self.root, padding="10")
        self.main_frame.grid(row=0, column=0, columnspan=2, sticky=(tk.N, tk.S, tk.E, tk.W))

        self.label = ttk.Label(self.main_frame, text="Welcome to Fantasy Trader!")
        self.label.grid(row=0, column=0, columnspan=2)

        self.start_button = ttk.Button(self.main_frame, text="Start Game", command=self.start_game)
        self.start_button.grid(row=1, column=0, sticky=(tk.W, tk.E))

        self.quit_button = ttk.Button(self.main_frame, text="Quit", command=self.root.quit)
        self.quit_button.grid(row=1, column=1, sticky=(tk.W, tk.E))

        # placeholders
        self.player_label = None
        self.market_tree = None
        self.events_tree = None
        self.description_var = None
        self.event_flavor_var = None
        self.products = []
        self.current_day = 1
        self.triggered_events = []  # Store events with their data

    def start_game(self):
        # remove welcome UI
        self.main_frame.destroy()

        # Top: player info
        top_frame = ttk.Frame(self.root, padding="5")
        top_frame.grid(row=0, column=0, columnspan=2, sticky=(tk.N, tk.E, tk.W))
        self.player_label = ttk.Label(top_frame, text=self._player_text(), anchor="w")
        self.player_label.pack(fill="x")

        # Middle area: left = events log, center = market view, right = inventory
        middle_frame = ttk.Frame(self.root, padding="5")
        middle_frame.grid(row=1, column=0, sticky=(tk.N, tk.S, tk.E, tk.W))
        middle_frame.columnconfigure(0, weight=0)  # events
        middle_frame.columnconfigure(1, weight=1)  # market
        middle_frame.rowconfigure(0, weight=1)

        # Events log on the left
        events_outer = ttk.Frame(middle_frame, padding="5")
        events_outer.grid(row=0, column=0, sticky=(tk.N, tk.S, tk.E, tk.W))
        events_outer.rowconfigure(1, weight=1)
        ttk.Label(events_outer, text="Recent Events", font=("TkDefaultFont", 10, "bold")).grid(row=0, column=0, sticky=tk.W, pady=(0, 5))
        ev_cols = ("event", "effect")
        self.events_tree = ttk.Treeview(events_outer, columns=ev_cols, show="headings", height=12)
        for c in ev_cols:
            self.events_tree.heading(c, text=c.capitalize())
            self.events_tree.column(c, anchor="w", width=(120 if c == "event" else 150))
        self.events_tree.grid(row=1, column=0, sticky=(tk.N, tk.S, tk.E, tk.W))
        # Bind selection to show flavor text
        self.events_tree.bind("<<TreeviewSelect>>", self.on_event_select)
        
        # Event flavor text display
        self.event_flavor_var = tk.StringVar(value="Select an event to see details")
        event_flavor_label = ttk.Label(events_outer, textvariable=self.event_flavor_var, wraplength=250, justify=tk.LEFT, relief=tk.SUNKEN, padding=5)
        event_flavor_label.grid(row=2, column=0, sticky=(tk.W, tk.E), pady=(6, 0))

        # Market panel (center)
        market_frame = ttk.Frame(middle_frame, padding="5")
        market_frame.grid(row=0, column=1, sticky=(tk.N, tk.S, tk.E, tk.W))
        market_frame.columnconfigure(0, weight=1)
        market_frame.rowconfigure(0, weight=1)

        ttk.Label(market_frame, text="Market", font=("TkDefaultFont", 10, "bold")).grid(row=0, column=0, columnspan=2, sticky=tk.W, pady=(0, 5))

        cols = ("name", "price", "stock", "rarity")
        self.market_tree = ttk.Treeview(market_frame, columns=cols, show="headings", selectmode="browse", height=12)
        for c in cols:
            self.market_tree.heading(c, text=c.capitalize())
            self.market_tree.column(c, anchor="w", width=(200 if c == "name" else 80))
        self.market_tree.grid(row=1, column=0, sticky=(tk.N, tk.S, tk.E, tk.W))

        vsb = ttk.Scrollbar(market_frame, orient="vertical", command=self.market_tree.yview)
        self.market_tree.configure(yscrollcommand=vsb.set)
        vsb.grid(row=1, column=1, sticky=(tk.N, tk.S))
        
        # Bind selection to update description
        self.market_tree.bind("<<TreeviewSelect>>", self.on_market_select)

        # Buy controls under market
        buy_frame = ttk.Frame(market_frame, padding="5")
        buy_frame.grid(row=2, column=0, columnspan=2, sticky=(tk.W, tk.E))
        ttk.Label(buy_frame, text="Buy amount:").grid(row=0, column=0, sticky=tk.W)
        self.buy_amount_var = tk.StringVar(value="1")
        self.buy_amount_entry = ttk.Entry(buy_frame, width=6, textvariable=self.buy_amount_var)
        self.buy_amount_entry.grid(row=0, column=1, sticky=tk.W, padx=(4, 8))
        buy_btn = ttk.Button(buy_frame, text="Buy Selected", command=self.on_buy)
        buy_btn.grid(row=0, column=2, sticky=tk.W)

        # Product description under buy controls
        self.description_var = tk.StringVar(value="Select a product to see its description")
        self.description_label = ttk.Label(market_frame, textvariable=self.description_var, wraplength=400, justify=tk.LEFT, relief=tk.SUNKEN, padding=5)
        self.description_label.grid(row=3, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(6, 0))

        # Right: inventory panel
        right_frame = ttk.Frame(self.root, padding="5")
        right_frame.grid(row=1, column=1, sticky=(tk.N, tk.S, tk.E, tk.W))
        right_frame.columnconfigure(0, weight=1)
        right_frame.rowconfigure(1, weight=1)
        ttk.Label(right_frame, text="Inventory", font=("TkDefaultFont", 10, "bold")).grid(row=0, column=0, sticky=tk.W, pady=(0, 5))

        inv_cols = ("item", "qty")
        self.inv_tree = ttk.Treeview(right_frame, columns=inv_cols, show="headings", height=12, selectmode="browse")
        for c in inv_cols:
            self.inv_tree.heading(c, text=c.capitalize())
            self.inv_tree.column(c, anchor="w", width=(140 if c == "item" else 60))
        self.inv_tree.grid(row=1, column=0, sticky=(tk.N, tk.S, tk.E, tk.W))

        # Sell controls under inventory
        sell_frame = ttk.Frame(right_frame, padding="5")
        sell_frame.grid(row=2, column=0, sticky=(tk.W, tk.E))
        ttk.Label(sell_frame, text="Sell amount:").grid(row=0, column=0, sticky=tk.W)
        self.sell_amount_var = tk.StringVar(value="1")
        self.sell_amount_entry = ttk.Entry(sell_frame, width=6, textvariable=self.sell_amount_var)
        self.sell_amount_entry.grid(row=0, column=1, sticky=tk.W, padx=(4, 8))
        sell_btn = ttk.Button(sell_frame, text="Sell Selected", command=self.on_sell)
        sell_btn.grid(row=0, column=2, sticky=tk.W)

        # Bottom: Next Day and Quit
        bottom_frame = ttk.Frame(self.root, padding="5")
        bottom_frame.grid(row=2, column=0, columnspan=2, sticky=(tk.E, tk.W))
        bottom_frame.columnconfigure(0, weight=1)
        bottom_frame.columnconfigure(1, weight=1)
        next_btn = ttk.Button(bottom_frame, text="Next Day", command=self.on_next_day)
        next_btn.grid(row=0, column=0, sticky=(tk.W, tk.E), padx=(0, 5))
        quit_btn = ttk.Button(bottom_frame, text="Quit", command=self.root.quit)
        quit_btn.grid(row=0, column=1, sticky=(tk.W, tk.E), padx=(5, 0))

        self.refresh_market_view()
        self.refresh_inventory_view()

    def _player_text(self):
        try:
            net = round(calculate_player_net_worth(self.player, self.market), 2)
        except Exception:
            net = "N/A"
        return f"Day {self.current_day}  |  Player: {self.player.name}  |  Gold: {round(self.player.gold, 2)}  |  Net Worth: {net}"

    def refresh_market_view(self):
        if self.market_tree is None:
            return
        for row in self.market_tree.get_children():
            self.market_tree.delete(row)

        # keep product objects to map selection -> object
        if hasattr(self.market, "list_products"):
            products = self.market.list_products()
        elif hasattr(self.market, "products"):
            products = self.market.products
        else:
            try:
                products = list(self.market)
            except Exception:
                products = []

        self.products = products
        for idx, p in enumerate(products):
            name = getattr(p, "name", str(p))
            price = getattr(p, "price", None)
            if price is None:
                price = getattr(p, "base_price", "N/A")
            stock = getattr(p, "stock", getattr(p, "quantity", "N/A"))
            rarity = getattr(p, "rarity", "")
            self.market_tree.insert("", "end", iid=str(idx), values=(name, price, stock, rarity))

    def refresh_inventory_view(self):
        if self.inv_tree is None:
            return
        for row in self.inv_tree.get_children():
            self.inv_tree.delete(row)

        inv_items = {}
        # try to read inventory dict flexibly
        inv = getattr(self.player, "inventory", None)
        if inv is not None:
            items = getattr(inv, "items", None)
            if isinstance(items, dict):
                # items may be keyed by product name or by Product objects
                for k, v in items.items():
                    if hasattr(k, "name"):
                        item_name = k.name
                    else:
                        item_name = str(k)
                    # if value is dict with qty, handle that shape
                    if isinstance(v, dict) and "qty" in v:
                        qty = v["qty"]
                    else:
                        qty = int(v)
                    inv_items[item_name] = qty

        for name, qty in inv_items.items():
            self.inv_tree.insert("", "end", values=(name, qty))

    def _get_selected_product(self):
        sel = self.market_tree.selection()
        if not sel:
            return None
        try:
            idx = int(sel[0])
            return self.products[idx]
        except Exception:
            return None

    def on_market_select(self, _evt=None):
        """Update product description when market selection changes."""
        p = self._get_selected_product()
        if p is None or self.description_var is None:
            if self.description_var:
                self.description_var.set("Select a product to see its description")
            return
        desc = getattr(p, "description", None)
        if not desc:
            desc = "(no description available)"
        self.description_var.set(f"{p.name}: {desc}")

    def on_event_select(self, _evt=None):
        """Update event flavor text when event selection changes."""
        if not self.events_tree or not self.event_flavor_var:
            return
        sel = self.events_tree.selection()
        if not sel:
            self.event_flavor_var.set("Select an event to see details")
            return
        try:
            idx = int(sel[0])
            if idx < len(self.triggered_events):
                evt = self.triggered_events[idx]
                flavor = getattr(evt, "description", None) or getattr(evt, "flavor_text", None) or "(no details)"
                self.event_flavor_var.set(f"{evt.name}: {flavor}")
            else:
                self.event_flavor_var.set("Select an event to see details")
        except Exception:
            self.event_flavor_var.set("Select an event to see details")

    def find_market_product_by_name(self, name: str):
        for p in self.products:
            if getattr(p, "name", "") == name:
                return p
        return None

    def on_buy(self):
        p = self._get_selected_product()
        if p is None:
            messagebox.showinfo("Buy", "Select a product to buy.")
            return
        try:
            amount = int(self.buy_amount_var.get())
            if amount <= 0:
                raise ValueError
        except Exception:
            messagebox.showerror("Buy", "Enter a valid positive integer amount.")
            return

        price = getattr(p, "price", getattr(p, "base_price", None))
        stock = getattr(p, "stock", None)
        # check stock if available
        if stock is not None and stock < amount:
            messagebox.showerror("Buy", "Not enough stock available.")
            return

        try:
            # prefer Player.buy_items if available
            if hasattr(self.player, "buy_items"):
                self.player.buy_items(p, amount)
            else:
                # fallback: manual gold/stock update
                total = price * amount
                if total > self.player.gold:
                    raise ValueError("Not enough gold")
                self.player.gold -= total
                if hasattr(p, "update_stock"):
                    p.update_stock(max(0, p.stock - amount))
                else:
                    p.stock = max(0, (getattr(p, "stock", 0) - amount))
            self.refresh_market_view()
            self.refresh_inventory_view()
            self.player_label.config(text=self._player_text())
        except Exception as e:
            messagebox.showerror("Buy", str(e))

    def on_sell(self):
        sel = self.inv_tree.selection()
        if not sel:
            messagebox.showinfo("Sell", "Select an inventory item to sell.")
            return
        try:
            amount = int(self.sell_amount_var.get())
            if amount <= 0:
                raise ValueError
        except Exception:
            messagebox.showerror("Sell", "Enter a valid positive integer amount.")
            return

        item_vals = self.inv_tree.item(sel[0])["values"]
        item_name = item_vals[0]
        market_p = self.find_market_product_by_name(item_name)
        if market_p is None:
            # create a minimal product-like object for selling price lookup
            price = getattr(market_p, "price", getattr(market_p, "base_price", 0)) if market_p else 0
            market_p = None
        try:
            # prefer Player.sell_items if available
            if hasattr(self.player, "sell_items") and market_p is not None:
                self.player.sell_items(market_p, amount)
            else:
                # fallback: adjust inventory and gold manually
                inv = getattr(self.player, "inventory", None)
                if inv is None:
                    raise ValueError("Player has no inventory")
                items = getattr(inv, "items", {})
                if item_name not in items:
                    raise ValueError("You do not own that item")
                held = items[item_name] if not isinstance(items[item_name], dict) else items[item_name].get("qty", 0)
                if amount > held:
                    raise ValueError("Don't have enough to sell")
                # determine sell price (use market if present)
                if market_p is not None:
                    sell_price = getattr(market_p, "price", getattr(market_p, "base_price", 0))
                else:
                    sell_price = 0
                # decrement inventory
                if isinstance(items[item_name], dict) and "qty" in items[item_name]:
                    items[item_name]["qty"] -= amount
                    if items[item_name]["qty"] <= 0:
                        del items[item_name]
                else:
                    items[item_name] -= amount
                    if items[item_name] <= 0:
                        del items[item_name]
                # add gold
                self.player.gold += sell_price * amount

            self.refresh_inventory_view()
            self.refresh_market_view()
            self.player_label.config(text=self._player_text())
        except Exception as e:
            messagebox.showerror("Sell", str(e))

    def on_next_day(self):
        self.current_day += 1
        try:
            day_passes(self.player, self.market)
        except Exception as e:
            print("Error advancing day:", e)
        
        # Check for random event (20% chance per day)
        if self.event_manager is not None and self.events_tree is not None:
            try:
                evt = trigger_random_event(self.event_manager, self.market, chance_percent=20)
                if evt is not None:
                    # Store event for flavor text lookup
                    self.triggered_events.insert(0, evt)
                    # Display event in the events log (insert at top for most recent first)
                    effect_str = f"x{evt.price_mod}"
                    affected = ", ".join(evt.affect_stock) if evt.affect_stock else "none"
                    self.events_tree.insert("", 0, iid=str(len(self.triggered_events) - 1), values=(evt.name, f"{effect_str} on {affected}"))
            except Exception as e:
                print("Error triggering event:", e)
        
        if self.player_label:
            self.player_label.config(text=self._player_text())
        self.refresh_market_view()
        self.refresh_inventory_view()


def run_app(player: Player, market: Market, event_manager=None):
    root = tk.Tk()
    app = MainWindow(root, player, market, event_manager=event_manager)
    root.mainloop()
