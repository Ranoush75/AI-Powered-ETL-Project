# ETL Project — CoinGecko → PostgreSQL

A multi-layer data pipeline (Bronze → Silver) that fetches live crypto data from CoinGecko and stores it in PostgreSQL.

---

 This Project covers:
- Full project structure with all test files
- Medallion architecture diagram (Bronze → Silver)
- Both table schemas with column descriptions
- What each function in `silver.py` does
- How to run each layer
- Build order table with verification steps

---

## Project Structure

```
AI Powered ETL Project/
├── pipeline.py         # Orchestrates full Bronze → Silver run (used by cron)
├── extract.py          # Fetch top N coins from CoinGecko API
├── transform.py        # Select and clean fields (Bronze)
├── load.py             # Insert into Bronze coins table
├── silver.py           # Extract from Bronze, enrich, load into Silver
├── config.py           # DB connection via .env credentials
├── db_setup.sql        # SQL to create coins and coins_silver tables
├── etl.log             # Auto-generated pipeline log
│
├── #test_extract.py    # Unit test for extract
├── # test_transform.py # Unit test for transform
├── #test_load.py       # End-to-end Bronze pipeline test
└── test_silver.py      # End-to-end Silver pipeline test
```

---

## Architecture — Medallion Layers

```
CoinGecko API
     │
     ▼
[ Bronze Layer ]  →  coins table
     │
     ▼
[ Silver Layer ]  →  coins_silver table
```

---

## Bronze Layer

### Database Table — `coins`

| Column | Type | Description |
|---|---|---|
| id | TEXT | Coin identifier (e.g. `bitcoin`) |
| symbol | TEXT | Ticker (e.g. `btc`) |
| name | TEXT | Full name |
| current_price | NUMERIC | Price in USD |
| market_cap | NUMERIC | Market capitalisation |
| total_volume | NUMERIC | 24h trading volume |
| price_change_percentage_24h | NUMERIC | 24h price change % |
| last_updated | TIMESTAMP | Timestamp from CoinGecko API |

Primary key: `(id, last_updated)`

### Files

**`extract.py`** — calls CoinGecko `/coins/markets`, returns top N coins as raw JSON list

**`transform.py`** — picks only the 8 required fields from raw JSON, returns list of dicts

**`load.py`** — inserts transformed rows into `coins` via `psycopg2`, skips duplicates on `(id, last_updated)`

---

## Silver Layer

### Database Table — `coins_silver`

Inherits all Bronze columns plus:

| Column | Type | Description |
|---|---|---|
| market_cap_tier | TEXT | `large` (>$10B), `mid` ($1B–$10B), `small` (<$1B) |
| price_direction | TEXT | `up` (>0.5%), `down` (<-0.5%), `flat` |
| processed_at | TIMESTAMP | When Silver processing ran |

Primary key: `(id, last_updated)`

### File — `silver.py`

Contains three functions in one file:

- `extract_bronze()` — reads all rows from the `coins` table
- `transform_silver(rows)` — rounds numeric fields, classifies tier and direction, adds `processed_at`
- `load_silver(records)` — inserts enriched records into `coins_silver`, skips duplicates

---

## Running the Pipeline

### Full pipeline (Bronze + Silver)
```bash
~/opt/anaconda3/bin/python pipeline.py
```

### Bronze only
```bash
~/opt/anaconda3/bin/python "#test_load.py"
```

### Silver only
```bash
~/opt/anaconda3/bin/python test_silver.py
```

### Automated — Hourly Cron Job

Add to crontab (`crontab -e`):
```
0 * * * * /Users/rana/opt/anaconda3/bin/python "/Users/rana/AI Powered ETL Project/pipeline.py" >> "/Users/rana/AI Powered ETL Project/etl.log" 2>&1
```

Runs at the top of every hour. All output is appended to `etl.log`.

---

## Build Order

| Step | File | Verified by |
|------|------|-------------|
| 1 | `db_setup.sql` | Run in psql, confirm tables exist |
| 2 | `config.py` | DB connection opens without error |
| 3 | `extract.py` | `#test_extract.py` — 5 rows fetched |
| 4 | `transform.py` | `# test_transform.py` — correct fields |
| 5 | `load.py` | `#test_load.py` — rows appear in `coins` |
| 6 | `silver.py` | `test_silver.py` — rows appear in `coins_silver` |

---

## Environment

- Python 3.8 (Anaconda) — `~/opt/anaconda3/bin/python`
- PostgreSQL with `psycopg2`
- Credentials stored in `.env` (not committed to git)
- Logs written to `etl.log`

---

## Project Status

The project is complete as-is:

- **Bronze**: `extract.py` → `transform.py` → `load.py` → `coins` table
- **Silver**: `silver.py` → `coins_silver` table
- **Gold**: `gold.py` → `gold_daily_summary` + `gold_top_movers` tables
- **Orchestration**: `pipeline.py` runs all three layers end-to-end
- **Automation**: cron job runs `pipeline.py` every hour (add manually via `crontab -e`)

### Gold Layer is live:

- **`gold_daily_summary`** — one row per coin per day: avg/min/max price, avg volume, snapshot count, dominant direction
- **`gold_top_movers`** — top 5 coins per day by absolute 24h price change
