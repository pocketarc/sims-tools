import sqlite3
import json

DB = '/Users/bruno/Life/sims2.db'
PACK_ID = 16

SOURCES = {
    'appliances': 'https://strategywiki.org/wiki/The_Sims_2/Kitchen_%26_Bath_Interior_Design_Stuff/Appliances',
    'surfaces': 'https://strategywiki.org/wiki/The_Sims_2/Kitchen_%26_Bath_Interior_Design_Stuff/Surfaces',
    'plumbing': 'https://strategywiki.org/wiki/The_Sims_2/Kitchen_%26_Bath_Interior_Design_Stuff/Plumbing',
    'decorative': 'https://strategywiki.org/wiki/The_Sims_2/Kitchen_%26_Bath_Interior_Design_Stuff/Decorative',
    'lighting': 'https://strategywiki.org/wiki/The_Sims_2/Kitchen_%26_Bath_Interior_Design_Stuff/Lighting',
    'miscellaneous': 'https://strategywiki.org/wiki/The_Sims_2/Kitchen_%26_Bath_Interior_Design_Stuff/Miscellaneous',
}

# Tuples: (category, subcategory, name, manufacturer, description, cost, motives, skills, colours, source_key)
items = [
    # Appliances - Large Appliances
    ('Appliances', None, 'Garbage Ninja', 'Kitchensations', None, 600, None, None, None, 'appliances'),
    ('Appliances', None, 'You Got Feets Stove', None, None, 1000, {'Hunger': 10}, None, None, 'appliances'),
    ('Appliances', None, 'Big and Brown Dishwasher', 'Romantic Notions', None, 1100, None, None, None, 'appliances'),
    ('Appliances', None, "Fire 'Em Up", 'Sleek Sensations', None, 1200, {'Hunger': 10}, None, None, 'appliances'),
    # Appliances - Small Appliances
    ('Appliances', None, 'Drip Drip Drip Little Coffeemaker', 'Kitchensations', None, 105,
     {'Bladder': -1, 'Energy': 3, 'Fun': 1}, None, None, 'appliances'),
    ('Appliances', None, 'Toaster to Toaster Oven', 'Kitchensations', None, 140, {'Hunger': 1}, None, None, 'appliances'),
    ('Appliances', None, 'Carrot Chopper Deluxe', 'Kitchensations', None, 260, {'Hunger': 2}, None, None, 'appliances'),
    ('Appliances', None, 'Flashwave Microwave', 'Kitchensations', None, 350, {'Hunger': 2}, None, None, 'appliances'),
    # Appliances - Refrigerators
    ('Appliances', None, 'Solid Sense Fridge', 'Romantic Notions', None, 1600,
     {'Hunger': 10, 'Environment': 2}, None, None, 'appliances'),
    ('Appliances', None, 'The Coldinator', 'Kitchensations', None, 1800,
     {'Hunger': 10, 'Environment': 2}, None, None, 'appliances'),

    # Surfaces - Counters
    ('Surfaces', None, 'Surfaco Counter', 'Kitchensations', None, 755, {'Environment': 2}, 'Cleaning', None, 'surfaces'),
    ('Surfaces', None, 'Surfaco Island Counter', 'Kitchensations', None, 765, {'Environment': 2}, 'Cleaning', None, 'surfaces'),
    ('Surfaces', None, 'Double Wood Counter', 'Romantic Notions', None, 795, {'Environment': 2}, 'Cleaning', None, 'surfaces'),
    ('Surfaces', None, 'Double Wood Island Counter', 'Romantic Notions', None, 795, {'Environment': 2}, 'Cleaning', None, 'surfaces'),

    # Plumbing - Showers and Tubs
    ('Plumbing', None, 'You Got Feets Bathtub', None, None, 1750,
     {'Comfort': 8, 'Hygiene': 8, 'Environment': 3}, 'Mechanical', None, 'plumbing'),
    ('Plumbing', None, 'SuperJet Corner Shower', 'Sleek Sensations', None, 2000,
     {'Hygiene': 10, 'Environment': 4}, 'Mechanical', None, 'plumbing'),
    # Plumbing - Toilets
    ('Plumbing', None, 'Olde Tyme Toilette', None, None, 800,
     {'Bladder': 10, 'Comfort': 10}, 'Cleaning, Mechanical', None, 'plumbing'),
    ('Plumbing', None, 'Little Footprint Toilet', 'Sleek Sensations', None, 1100,
     {'Bladder': 10, 'Comfort': 10}, 'Cleaning, Mechanical', None, 'plumbing'),
    # Plumbing - Sinks
    ('Plumbing', None, 'Sinkopation', 'Kitchensations', None, 450,
     {'Hygiene': 6}, 'Cleaning, Mechanical', None, 'plumbing'),
    ('Plumbing', None, 'Sink on High', None, None, 600,
     {'Hygiene': 6}, 'Cleaning, Mechanical', None, 'plumbing'),
    ('Plumbing', None, 'FaceBowl', 'Sleek Sensations', None, 670,
     {'Hygiene': 6, 'Environment': 2}, 'Cleaning, Mechanical', None, 'plumbing'),

    # Decorative - Wall Hangings
    ('Decorative', None, 'Corky Reminder Board', None, None, 82, {'Environment': 1}, None, None, 'decorative'),
    ('Decorative', None, 'Duck in Three Parts', 'Brain Ting', None, 139, {'Environment': 1}, None, None, 'decorative'),
    ('Decorative', None, 'Towel Caddy Plus', None, None, 250, {'Environment': 3}, None, None, 'decorative'),
    ('Decorative', None, 'View from a Veranda', 'Bert Biscotti', None, 710, {'Environment': 5}, None, None, 'decorative'),
    ('Decorative', None, 'Stiller Life', 'Antonio Slome', None, 1250, {'Environment': 8}, None, None, 'decorative'),
    ('Decorative', None, 'Rue de Fleur', 'Claude Magnus', None, 2250, {'Environment': 10}, None, None, 'decorative'),
    # Decorative - Mirrors
    ('Decorative', None, '01010 Mirror', 'Sleek Sensations', None, 525, {'Environment': 3}, 'Charisma', None, 'decorative'),
    ('Decorative', None, 'Wall Mirror', 'Romantic Notions', None, 615, {'Environment': 4}, 'Charisma', None, 'decorative'),
    # Decorative - Rugs
    ('Decorative', None, 'Tree Rugs', 'Sleek Sensations', None, 430, None, None, None, 'decorative'),
    # Decorative - Miscellaneous
    ('Decorative', None, 'Super Sucker Vent', None, None, 115, {'Environment': 1}, None, None, 'decorative'),
    ('Decorative', None, 'Pots Descending from Ceiling', None, None, 160, {'Environment': 1}, None, None, 'decorative'),
    ('Decorative', None, 'Flavorful Neccessities', None, None, 190, {'Environment': 1}, None, None, 'decorative'),
    ('Decorative', None, 'Sugar-Peppercorn-Flour Collection', None, None, 210, {'Environment': 2}, None, None, 'decorative'),
    ('Decorative', None, 'Towel Hanger Plus Plus', None, None, 275, {'Environment': 3}, None, None, 'decorative'),

    # Lighting - Wall Lamps
    ('Lighting', None, 'Oh Mighty Prism', 'Sleek Sensations', None, 215, {'Environment': 1}, None, None, 'lighting'),
    ('Lighting', None, 'Belle Lamp', 'Romantic Notions', None, 260, {'Environment': 1}, None, None, 'lighting'),
    # Lighting - Ceiling Lamps
    ('Lighting', None, 'Four Square Lights', 'Sleek Sensations', None, 315, {'Environment': 2}, None, None, 'lighting'),

    # Miscellaneous - Party
    ('Miscellaneous', None, 'Surfaco Bar', 'Kitchensations', None, 1950, {'Fun': 3}, None, None, 'miscellaneous'),
    ('Miscellaneous', None, 'Double Wood Bar', 'Romantic Notions', None, 2250, {'Fun': 3}, None, None, 'miscellaneous'),
]

conn = sqlite3.connect(DB, timeout=30)
conn.execute("PRAGMA busy_timeout = 30000")
cur = conn.cursor()

for cat, subcat, name, mfr, desc, cost, motives, skills, colours, src_key in items:
    cur.execute(
        "INSERT INTO items (pack_id, category, subcategory, name, manufacturer, "
        "description, cost_simoleons, motives, skills_increased, num_colours, source_url) "
        "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
        (PACK_ID, cat, subcat, name, mfr, desc, cost,
         json.dumps(motives) if motives else None, skills, colours, SOURCES[src_key]),
    )

conn.commit()
n = cur.execute("SELECT count(*) FROM items WHERE pack_id = ?", (PACK_ID,)).fetchone()[0]
conn.close()
print(f"Inserted {len(items)}, pack {PACK_ID} total: {n}")
