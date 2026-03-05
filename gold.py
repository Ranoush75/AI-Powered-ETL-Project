import logging
from collections import Counter
from config import get_connection

logger = logging.getLogger(__name__)

SELECT_SQL = """
    SELECT id, symbol, name, current_price, total_volume,
           price_change_percentage_24h, price_direction,
           last_updated::date AS day
    FROM coins_silver;
"""

INSERT_SUMMARY_SQL = """
    INSERT INTO gold_daily_summary
        (id, symbol, name, day, avg_price, min_price, max_price,
         avg_volume, snapshot_count, dominant_direction)
    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
    ON CONFLICT (id, day) DO UPDATE SET
        avg_price          = EXCLUDED.avg_price,
        min_price          = EXCLUDED.min_price,
        max_price          = EXCLUDED.max_price,
        avg_volume         = EXCLUDED.avg_volume,
        snapshot_count     = EXCLUDED.snapshot_count,
        dominant_direction = EXCLUDED.dominant_direction;
"""

INSERT_MOVERS_SQL = """
    INSERT INTO gold_top_movers (day, rank, id, name, price_change_percentage_24h, price_direction)
    VALUES (%s, %s, %s, %s, %s, %s)
    ON CONFLICT (day, rank) DO UPDATE SET
        id                          = EXCLUDED.id,
        name                        = EXCLUDED.name,
        price_change_percentage_24h = EXCLUDED.price_change_percentage_24h,
        price_direction             = EXCLUDED.price_direction;
"""


def extract_silver():
    # Read all enriched records from coins_silver
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(SELECT_SQL)
    rows = cur.fetchall()
    cur.close()
    conn.close()
    print(f"[gold extract] rows read from coins_silver: {len(rows)}")
    logger.info(f"gold extract complete: {len(rows)} rows")
    return rows


def transform_gold(rows):
    # Group by (id, day) for daily summary and compute top movers per day
    daily = {}
    for id_, symbol, name, price, volume, change_pct, direction, day in rows:
        key = (id_, day)
        if key not in daily:
            daily[key] = {
                "id": id_, "symbol": symbol, "name": name, "day": day,
                "prices": [], "volumes": [], "directions": [],
            }
        if price is not None:
            daily[key]["prices"].append(float(price))
        if volume is not None:
            daily[key]["volumes"].append(float(volume))
        if direction:
            daily[key]["directions"].append(direction)

    summary_records = []
    for key, d in daily.items():
        prices = d["prices"]
        volumes = d["volumes"]
        dominant = Counter(d["directions"]).most_common(1)[0][0] if d["directions"] else None
        summary_records.append((
            d["id"], d["symbol"], d["name"], d["day"],
            round(sum(prices) / len(prices), 2) if prices else None,
            round(min(prices), 2) if prices else None,
            round(max(prices), 2) if prices else None,
            round(sum(volumes) / len(volumes), 2) if volumes else None,
            len(prices),
            dominant,
        ))

    # Top 5 movers per day by absolute price change
    day_rows = {}
    for id_, symbol, name, price, volume, change_pct, direction, day in rows:
        if change_pct is None:
            continue
        day_rows.setdefault(day, []).append((id_, name, float(change_pct), direction))

    movers_records = []
    for day, coins in day_rows.items():
        top5 = sorted(coins, key=lambda x: abs(x[2]), reverse=True)[:5]
        for rank, (id_, name, change_pct, direction) in enumerate(top5, start=1):
            movers_records.append((day, rank, id_, name, round(change_pct, 4), direction))

    print(f"[gold transform] summary rows: {len(summary_records)} | top movers rows: {len(movers_records)}")
    logger.info(f"gold transform complete: {len(summary_records)} summary, {len(movers_records)} movers")
    return summary_records, movers_records


def load_gold(summary_records, movers_records):
    # Insert aggregated records into gold tables, upsert on conflict
    conn = get_connection()
    cur = conn.cursor()
    cur.executemany(INSERT_SUMMARY_SQL, summary_records)
    summary_inserted = cur.rowcount
    cur.executemany(INSERT_MOVERS_SQL, movers_records)
    movers_inserted = cur.rowcount
    conn.commit()
    cur.close()
    conn.close()
    print(f"[gold load] summary inserted/updated: {summary_inserted} | movers inserted/updated: {movers_inserted}")
    logger.info(f"gold load complete: summary={summary_inserted}, movers={movers_inserted}")
    return summary_inserted, movers_inserted
