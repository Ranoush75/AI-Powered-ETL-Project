import logging

logger = logging.getLogger(__name__)

FIELDS = ["id", "symbol", "name", "current_price", "market_cap",
          "total_volume", "price_change_percentage_24h", "last_updated"]

def transform(raw_data):
    # Pick only the relevant fields from each coin record
    cleaned = [{field: coin.get(field) for field in FIELDS} for coin in raw_data]
    print(f"[transform] records cleaned: {len(cleaned)}")
    logger.info(f"transform complete: {len(cleaned)} records")
    return cleaned
