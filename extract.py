import logging
import requests

logger = logging.getLogger(__name__)

URL = "https://api.coingecko.com/api/v3/coins/markets"

def extract(n=30):
    # Fetch top n coins by market cap from CoinGecko
    params = {
        "vs_currency": "usd",
        "order": "market_cap_desc",
        "per_page": n,
        "page": 1,
    }
    response = requests.get(URL, params=params)
    data = response.json()
    print(f"[extract] rows fetched: {len(data)}")
    logger.info(f"extract complete: {len(data)} rows")
    return data
