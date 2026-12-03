from pydantic import BaseModel
from typing import Optional


class ROI(BaseModel):
    times: Optional[float] = None
    currency: Optional[str] = None
    percentage: Optional[float] = None


class CoinMarket(BaseModel):
    id: str
    symbol: str
    name: str
    image: Optional[str] = None
    current_price: Optional[float] = None
    market_cap: Optional[float] = None
    market_cap_rank: Optional[int] = None
    fully_diluted_valuation: Optional[float] = None
    total_volume: Optional[float] = None
    high_24h: Optional[float] = None
    low_24h: Optional[float] = None
    price_change_24h: Optional[float] = None
    price_change_percentage_24h: Optional[float] = None
    price_change_percentage_1h_in_currency: Optional[float] = None
    price_change_percentage_7d_in_currency: Optional[float] = None
    price_change_percentage_14d_in_currency: Optional[float] = None
    price_change_percentage_30d_in_currency: Optional[float] = None
    market_cap_change_24h: Optional[float] = None
    market_cap_change_percentage_24h: Optional[float] = None
    circulating_supply: Optional[float] = None
    total_supply: Optional[float] = None
    max_supply: Optional[float] = None
    ath: Optional[float] = None
    ath_change_percentage: Optional[float] = None
    ath_date: Optional[str] = None
    atl: Optional[float] = None
    atl_change_percentage: Optional[float] = None
    atl_date: Optional[str] = None
    roi: Optional[ROI] = None
    last_updated: Optional[str] = None
    sparkline_in_7d: Optional[dict] = None

    def to_record(self) -> dict:
        """Flat dict ready for spark.createDataFrame(). Flattens roi, drops image/sparkline."""
        return {
            "id":                                       self.id,
            "symbol":                                   self.symbol,
            "name":                                     self.name,
            "current_price":                            self.current_price,
            "market_cap":                               self.market_cap,
            "market_cap_rank":                          self.market_cap_rank,
            "fully_diluted_valuation":                  self.fully_diluted_valuation,
            "total_volume":                             self.total_volume,
            "high_24h":                                 self.high_24h,
            "low_24h":                                  self.low_24h,
            "price_change_24h":                         self.price_change_24h,
            "price_change_percentage_24h":              self.price_change_percentage_24h,
            "price_change_percentage_1h_in_currency":   self.price_change_percentage_1h_in_currency,
            "price_change_percentage_7d_in_currency":   self.price_change_percentage_7d_in_currency,
            "price_change_percentage_14d_in_currency":  self.price_change_percentage_14d_in_currency,
            "price_change_percentage_30d_in_currency":  self.price_change_percentage_30d_in_currency,
            "market_cap_change_24h":                    self.market_cap_change_24h,
            "market_cap_change_percentage_24h":         self.market_cap_change_percentage_24h,
            "circulating_supply":                       self.circulating_supply,
            "total_supply":                             self.total_supply,
            "max_supply":                               self.max_supply,
            "ath":                                      self.ath,
            "ath_change_percentage":                    self.ath_change_percentage,
            "ath_date":                                 self.ath_date,
            "atl":                                      self.atl,
            "atl_change_percentage":                    self.atl_change_percentage,
            "atl_date":                                 self.atl_date,
            "roi_times":                                self.roi.times      if self.roi else None,
            "roi_currency":                             self.roi.currency   if self.roi else None,
            "roi_percentage":                           self.roi.percentage if self.roi else None,
            "last_updated":                             self.last_updated,
        }
