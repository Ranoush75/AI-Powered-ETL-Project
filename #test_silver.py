from silver import extract_bronze, transform_silver, load_silver

def test_silver():
    rows = extract_bronze()
    assert len(rows) > 0, "No rows returned from coins table"

    records = transform_silver(rows)
    assert len(records) == len(rows), "Record count mismatch after transform"

    sample = records[0]
    assert "market_cap_tier" in sample, "Missing market_cap_tier"
    assert "price_direction" in sample, "Missing price_direction"
    assert sample["market_cap_tier"] in ("large", "mid", "small", "unknown"), \
        f"Unexpected tier: {sample['market_cap_tier']}"
    assert sample["price_direction"] in ("up", "down", "flat", "unknown"), \
        f"Unexpected direction: {sample['price_direction']}"

    print(f"[test_silver] sample: {sample['name']} | tier={sample['market_cap_tier']} | direction={sample['price_direction']}")

    inserted = load_silver(records)
    assert inserted >= 0, "Load returned negative count"

    print(f"[test_silver] PASSED — {inserted} rows inserted into coins_silver")

test_silver()
