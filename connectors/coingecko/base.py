import requests


class CoinGeckoBase:
    _BASE_URL = "https://pro-api.coingecko.com/api/v3"
    _RATE_LIMIT_SLEEP = 2.0  # Demo API: 30 req/min

    def __init__(self, api_key: str):
        self.session = requests.Session()
        self.session.headers.update({
            "accept": "application/json",
            "x-cg-demo-api-key": api_key
        })

    def _get(self, endpoint: str, params: dict = None):
        url = f"{self._BASE_URL}/{endpoint}"
        resp = self.session.get(url, params=params or {})
        resp.raise_for_status()
        return resp.json()
