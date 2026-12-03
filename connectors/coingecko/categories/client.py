from typing import List
from connectors.coingecko.base import CoinGeckoBase
from connectors.coingecko.categories.models import Category


class CategoriesClient(CoinGeckoBase):

    def get_categories(self) -> List[Category]:
        """All categories with market cap and 24h volume, ordered by market cap."""
        raw = self._get("coins/categories", {"order": "market_cap_desc"})
        return [Category.model_validate(item) for item in raw]
