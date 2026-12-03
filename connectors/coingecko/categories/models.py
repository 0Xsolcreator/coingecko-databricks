from pydantic import BaseModel
from typing import Optional, List


class Category(BaseModel):
    id: str
    name: str
    market_cap: Optional[float] = None
    market_cap_change_24h: Optional[float] = None
    content: Optional[str] = None
    top_3_coins_id: Optional[List[str]] = None
    top_3_coins: Optional[List[str]] = None
    volume_24h: Optional[float] = None
    updated_at: Optional[str] = None

    def to_record(self) -> dict:
        """Flat dict ready for spark.createDataFrame(). Drops image arrays."""
        return {
            "id":                     self.id,
            "name":                   self.name,
            "market_cap":             self.market_cap,
            "market_cap_change_24h":  self.market_cap_change_24h,
            "content":                self.content,
            "volume_24h":             self.volume_24h,
            "updated_at":             self.updated_at,
        }
