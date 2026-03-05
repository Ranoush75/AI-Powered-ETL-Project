from extract import extract
from transform import transform
from load import load

raw = extract(5)
records = transform(raw)
load(records)

# Then verify in psql:
# SELECT * FROM coins LIMIT 5;
