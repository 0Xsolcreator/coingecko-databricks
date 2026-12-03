from connectors.coingecko.categories.client import CategoriesClient
from connectors.coingecko.coins.client import CoinsClient


class CoinGeckoClient(CategoriesClient, CoinsClient):
    """
    Full CoinGecko client. Composes all entity clients via multiple inheritance.

    To add a new entity (e.g. trending):
      1. Create connectors/coingecko/trending/client.py with TrendingClient(CoinGeckoBase)
      2. Add TrendingClient to the inheritance chain below
    """
    pass
