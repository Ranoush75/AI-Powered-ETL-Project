import logging
from config import get_connection

logger = logging.getLogger(__name__)

INSERT_SQL = """
    INSERT INTO coins (id, symbol, name, current_price, market_cap,
                       total_volume, price_change_percentage_24h, last_updated)
    VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
    ON CONFLICT (id, last_updated) DO NOTHING;
"""

def load(records):
    # Insert transformed records into PostgreSQL, skipping duplicates
    conn = get_connection()
    cur = conn.cursor()
    rows = [
        (
            r["id"], r["symbol"], r["name"], r["current_price"],
            r["market_cap"], r["total_volume"],
            r["price_change_percentage_24h"], r["last_updated"],
        )
        for r in records
    ]
    cur.executemany(INSERT_SQL, rows)
    inserted = cur.rowcount
    conn.commit()
    cur.close()
    conn.close()
    print(f"[load] rows inserted: {inserted}")
    logger.info(f"load complete: {inserted} rows inserted")
    return inserted
