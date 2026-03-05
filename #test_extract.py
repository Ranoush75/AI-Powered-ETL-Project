# test_extract.py
from extract import extract

def test_extract():
    data = extract(n=5)
    assert isinstance(data, list), "Expected a list"
    assert len(data) == 5, f"Expected 5 rows, got {len(data)}"
    assert "id" in data[0], "Missing 'id' field"
    assert "current_price" in data[0], "Missing 'current_price' field"
    print("[test_extract] PASSED")

test_extract();



# test_transform.py
from extract import extract
from transform import transform

def test_transform():
    raw = extract(n=5)
    cleaned = transform(raw)
    assert len(cleaned) == 5, f"Expected 5 records, got {len(cleaned)}"
    assert "current_price" in cleaned[0], "Missing 'current_price'"
    assert "market_cap" in cleaned[0], "Missing 'market_cap'"
    # ensure no extra fields
    assert set(cleaned[0].keys()) == {"id", "symbol", "name", "current_price",
                                       "market_cap", "total_volume",
                                       "price_change_percentage_24h", "last_updated"}
    print("[test_transform] PASSED")

test_transform()