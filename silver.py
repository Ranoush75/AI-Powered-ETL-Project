import logging
from datetime import datetime, timezone
from config import get_connection

logger = logging.getLogger(__name__)

SELECT_SQL = """
    SELECT id, symbol, name, current_price, market_cap,
           total_volume, price_change_percentage_24h, last_updated
    FROM coins;
"""

INSERT_SQL = """
    INSERT INTO coins_silver (
        id, symbol, name, current_price, market_cap, total_volume,
        price_change_percentage_24h, last_updated,
        market_cap_tier, price_direction, processed_at
    )
    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
    ON CONFLICT (id, last_updated) DO NOTHING;
"""


def classify_market_cap(market_cap):
    # Tier based on market cap in USD
    if market_cap is None:
        return "unknown"
    if market_cap >= 10_000_000_000:
        return "large"
    if market_cap >= 1_000_000_000:
        return "mid"
    return "small"


def classify_price_direction(change_pct):
    # Direction based on 24h price change percentage
    if change_pct is None:
        return "unknown"
    if change_pct > 0.5:
        return "up"
    if change_pct < -0.5:
        return "down"
    return "flat"


def extract_bronze():
    # Read raw records from the Bronze coins table
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(SELECT_SQL)
    rows = cur.fetchall()
    cur.close()
    conn.close()
    print(f"[silver extract] rows read from coins: {len(rows)}")
    logger.info(f"silver extract complete: {len(rows)} rows")
    return rows


def transform_silver(rows):
    # Enrich each record with tier, direction, rounded values, and processed_at
    processed_at = datetime.now(timezone.utc).replace(tzinfo=None)
    records = []
    for row in rows:
        id_, symbol, name, current_price, market_cap, total_volume, change_pct, last_updated = row
        records.append({
            "id": id_,
            "symbol": symbol,
            "name": name,
            "current_price": round(float(current_price), 2) if current_price else None,
            "market_cap": round(float(market_cap), 2) if market_cap else None,
            "total_volume": round(float(total_volume), 2) if total_volume else None,
            "price_change_percentage_24h": round(float(change_pct), 4) if change_pct else None,
            "last_updated": last_updated,
            "market_cap_tier": classify_market_cap(market_cap),
            "price_direction": classify_price_direction(change_pct),
            "processed_at": processed_at,
        })
    print(f"[silver transform] records enriched: {len(records)}")
    logger.info(f"silver transform complete: {len(records)} records")
    return records


def load_silver(records):
    # Insert enriched records into coins_silver, skipping duplicates
    conn = get_connection()
    cur = conn.cursor()
    rows = [
        (
            r["id"], r["symbol"], r["name"], r["current_price"], r["market_cap"],
            r["total_volume"], r["price_change_percentage_24h"], r["last_updated"],
            r["market_cap_tier"], r["price_direction"], r["processed_at"],
        )
        for r in records
    ]
    cur.executemany(INSERT_SQL, rows)
    inserted = cur.rowcount
    conn.commit()
    cur.close()
    conn.close()
    print(f"[silver load] rows inserted: {inserted}")
    logger.info(f"silver load complete: {inserted} rows inserted")
    return inserted
