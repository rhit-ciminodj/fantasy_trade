from .core.player import Player
from .core.market import Market
from .core.event_manager import EventManager
from .ui.main_window import run_app


def main():
    player = Player(name="Hero", gold=10000)
    market = Market()
    event_manager = EventManager(market=market)
    run_app(player, market, event_manager=event_manager)


if __name__ == "__main__":
    main()