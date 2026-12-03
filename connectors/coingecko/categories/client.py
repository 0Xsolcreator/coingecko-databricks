from typing import List
from connectors.coingecko.base import CoinGeckoBase


class CategoriesClient(CoinGeckoBase):

    def get_categories(self) -> List[dict]:
        """All categories with market cap and 24h volume, ordered by market cap."""
        return self._get("coins/categories", {"order": "market_cap_desc"})
