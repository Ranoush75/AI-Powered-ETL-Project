import logging
from extract import extract
from transform import transform
from load import load
from silver import extract_bronze, transform_silver, load_silver
from gold import extract_silver, transform_gold, load_gold

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(message)s",
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler("/Users/rana/AI Powered ETL Project/etl.log", mode="a"),
    ],
)

logger = logging.getLogger(__name__)

def run():
    # Run Bronze then Silver pipeline end-to-end
    logger.info("=== Pipeline started ===")

    # Bronze
    raw = extract(30)
    records = transform(raw)
    bronze_inserted = load(records)

    # Silver
    rows = extract_bronze()
    enriched = transform_silver(rows)
    silver_inserted = load_silver(enriched)

    # Gold
    silver_rows = extract_silver()
    summary, movers = transform_gold(silver_rows)
    summary_inserted, movers_inserted = load_gold(summary, movers)

    logger.info(f"=== Pipeline complete | bronze={bronze_inserted} silver={silver_inserted} gold_summary={summary_inserted} gold_movers={movers_inserted} ===")
    print(f"[pipeline] done — bronze={bronze_inserted} | silver={silver_inserted} | gold summary={summary_inserted} movers={movers_inserted}")

if __name__ == "__main__":
    run()
