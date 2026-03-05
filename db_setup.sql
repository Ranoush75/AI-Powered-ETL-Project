CREATE TABLE IF NOT EXISTS coins (
    id            TEXT       NOT NULL,
    name          TEXT       NOT NULL,
    symbol        TEXT       NOT NULL,
    current_price NUMERIC,
    market_cap    BIGINT,
    volume        NUMERIC,
    fetched_at    TIMESTAMP  NOT NULL,
    PRIMARY KEY (id, fetched_at)
);

CREATE TABLE IF NOT EXISTS coins_silver (
    id                          TEXT      NOT NULL,
    symbol                      TEXT      NOT NULL,
    name                        TEXT      NOT NULL,
    current_price               NUMERIC,
    market_cap                  NUMERIC,
    total_volume                NUMERIC,
    price_change_percentage_24h NUMERIC,
    last_updated                TIMESTAMP NOT NULL,
    market_cap_tier             TEXT,
    price_direction             TEXT,
    processed_at                TIMESTAMP NOT NULL,
    PRIMARY KEY (id, last_updated)
);

CREATE TABLE IF NOT EXISTS gold_daily_summary (
    id                   TEXT    NOT NULL,
    symbol               TEXT    NOT NULL,
    name                 TEXT    NOT NULL,
    day                  DATE    NOT NULL,
    avg_price            NUMERIC,
    min_price            NUMERIC,
    max_price            NUMERIC,
    avg_volume           NUMERIC,
    snapshot_count       INTEGER,
    dominant_direction   TEXT,
    PRIMARY KEY (id, day)
);

CREATE TABLE IF NOT EXISTS gold_top_movers (
    day                         DATE    NOT NULL,
    rank                        INTEGER NOT NULL,
    id                          TEXT    NOT NULL,
    name                        TEXT    NOT NULL,
    price_change_percentage_24h NUMERIC,
    price_direction             TEXT,
    PRIMARY KEY (day, rank)
);
