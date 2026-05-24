#!/usr/bin/env python3
"""Insert parsed Sims 2 base game items into the database."""
import sqlite3
import json

DB = '/Users/bruno/Life/sims2.db'
PACK_ID = 1

# Load items from parser output
with open('/tmp/sims2_items.json', 'r') as f:
    items = json.load(f)

conn = sqlite3.connect(DB, timeout=30)
conn.execute("PRAGMA busy_timeout = 30000")
cur = conn.cursor()

# Verify we're not duplicating - check existing count first
existing = cur.execute("SELECT count(*) FROM items WHERE pack_id = ?", (PACK_ID,)).fetchone()[0]
if existing > 0:
    print(f"WARNING: pack_id={PACK_ID} already has {existing} items. Aborting.")
    conn.close()
    exit(1)

inserted = 0
for item in items:
    cur.execute(
        "INSERT INTO items (pack_id, category, subcategory, name, manufacturer, "
        "description, cost_simoleons, motives, skills_increased, num_colours, source_url) "
        "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
        (
            PACK_ID,
            item['category'],
            item['subcategory'],
            item['name'],
            item['manufacturer'],
            item['description'],
            item['cost_simoleons'],
            json.dumps(item['motives']) if item['motives'] else None,
            item['skills_increased'],
            item['num_colours'],
            item['source_url'],
        )
    )
    inserted += 1

conn.commit()
n = cur.execute("SELECT count(*) FROM items WHERE pack_id = ?", (PACK_ID,)).fetchone()[0]
conn.close()
print(f"Inserted {inserted}, pack {PACK_ID} total: {n}")
