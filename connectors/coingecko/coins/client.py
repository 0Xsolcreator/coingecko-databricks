import time
from typing import List
from connectors.coingecko.base import CoinGeckoBase
from connectors.coingecko.coins.models import CoinMarket


class CoinsClient(CoinGeckoBase):

    def get_coins_markets(self, page: int = 1, per_page: int = 250,
                          category: str = None) -> List[CoinMarket]:
        """Coins with full market data. Optionally filter by category slug."""
        params = {
            "vs_currency": "usd",
            "order": "market_cap_desc",
            "per_page": per_page,
            "page": page,
            "price_change_percentage": "1h,24h,7d,30d",
            "sparkline": "false"
        }
        if category:
            params["category"] = category
        raw = self._get("coins/markets", params)
        return [CoinMarket.model_validate(item) for item in raw]

    def get_top_coins(self, n: int = 500) -> List[CoinMarket]:
        """Fetch top N coins by market cap, handling pagination and rate limits."""
        coins, page, per_page = [], 1, 250
        while len(coins) < n:
            batch = self.get_coins_markets(page=page, per_page=min(per_page, n - len(coins)))
            if not batch:
                break
            coins.extend(batch)
            if len(batch) < per_page:
                break
            page += 1
            time.sleep(self._RATE_LIMIT_SLEEP)
        return coins[:n]
