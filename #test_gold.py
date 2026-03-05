from gold import extract_silver, transform_gold, load_gold

def test_gold():
    rows = extract_silver()
    assert len(rows) > 0, "No rows from coins_silver"

    summary_records, movers_records = transform_gold(rows)
    assert len(summary_records) > 0, "No summary records produced"
    assert len(movers_records) > 0, "No top movers records produced"

    sample = summary_records[0]
    assert sample[4] is not None, "avg_price is None"
    assert sample[8] > 0, "snapshot_count is 0"

    summary_inserted, movers_inserted = load_gold(summary_records, movers_records)
    assert summary_inserted >= 0
    assert movers_inserted >= 0

    print(f"[test_gold] PASSED — summary={summary_inserted}, movers={movers_inserted}")

test_gold()
