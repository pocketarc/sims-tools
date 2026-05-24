"""Insert The Sims 2: Seasons (pack_id=10) buy-mode items into shared SQLite DB."""
import json
import sqlite3

DB = "/Users/bruno/Life/sims2.db"
PACK_ID = 10
ITEMS_JSON = "/tmp/seasons_items.json"

items = json.load(open(ITEMS_JSON))

conn = sqlite3.connect(DB, timeout=30)
conn.execute("PRAGMA busy_timeout = 30000")
cur = conn.cursor()

inserted = 0
for item in items:
    cur.execute(
        "INSERT INTO items (pack_id, category, subcategory, name, manufacturer, "
        "description, cost_simoleons, motives, skills_increased, num_colours, source_url) "
        "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
        (
            PACK_ID,
            item["category"],
            item["subcategory"],
            item["name"],
            item["manufacturer"],
            item["description"],
            item["cost_simoleons"],
            json.dumps(item["motives"]) if item["motives"] else None,
            item["skills_increased"],
            item["num_colours"],
            item["source_url"],
        ),
    )
    inserted += 1

conn.commit()
n = cur.execute("SELECT count(*) FROM items WHERE pack_id = ?", (PACK_ID,)).fetchone()[0]
conn.close()
print(f"Inserted {inserted}, pack {PACK_ID} total: {n}")
