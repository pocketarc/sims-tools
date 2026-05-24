import sqlite3, json
DB = '/Users/bruno/Life/sims2.db'
PACK_ID = 12
SOURCE_URL = 'https://www.neoseeker.com/the-sims-2-hm-fashion-stuff/faqs/157348-sims-2-hms-addition.html'

# (category, subcategory, name, manufacturer, description, cost, motives, skills, colours)
# Excluding doors, windows, columns per instructions.
items = [
    ('Decorative', None,
     '"Psst Over Here" Mannequin',
     'Zecutine',
     'This sculpture has one purpose - getting those customers to shop, shop, shop! And they will do ... because this mannequin will control their minds! (Zecutine does not endorse mind control and cannot guarantee sales.)',
     299, {'Environment': 2}, None, 3),

    ('Decorative', None,
     'Zecutine\'s "Stand Me Up" Mannequin',
     'Zecutine',
     'The "Stand Me Up" Mannequin is designed to highlight premier fashions in sizes that no one can really wear and to show off the best clothing that your store has to offer. Mannequins bring in the shoppers, the shoppers bring in the money and the money buys more mannequins!',
     299, {'Environment': 2}, None, 2),

    ('Decorative', None,
     'Zecutine\'s "Stand Me Up" Mannequin',
     'Zecutine',
     'The "Stand Me Up" Mannequin is designed to highlight premier fashions in sizes that no one can really wear and to show off the best clothing that your store has to offer. Mannequins bring in the shoppers, the shoppers bring in the money and the money buys more mannequins!',
     299, {'Environment': 2}, None, 1),

    ('Decorative', None,
     'Zecutine\'s Stack \'em High Display Table',
     'Zecutine',
     'With this space-saving item from Zecutine you can make a store of any size look "full of possibilities and dreams." Give those slow browsers something to gawk at while still leaving space for the die-hard shoppers to rush right past and head for the sales rack.',
     410, {'Environment': 2}, None, 4),

    ('Decorative', None,
     'Color Me Sold! Banner',
     'Zecutine',
     'The Color Me Sold! Banner uses fresh faces of up and coming models to inspire your patrons to strive for "the look", though without a makeup artist and an airbrush it\'s pretty much impossible for anyone to achieve. However, buying clothes equals beauty and there\'s nothing like a giant banner to make it true.',
     310, {'Environment': 2}, None, 7),

    ('Decorative', None,
     'LogoLight',
     'Zecutine',
     'Logos aren\'t at their best if they aren\'t lit up!',
     360, {'Environment': 3}, None, 1),

    ('Decorative', None,
     'Zecutine\'s "What a Steal" Wall Display',
     'Zecutine',
     'Zecutine\'s "What a Steal" Wall Display is a great way to show off your clothing. Catch the attention of your busy shoppers from across a room while they\'re ready to make that impluse buy.',
     205, {'Environment': 2}, None, 5),

    ('Decorative', None,
     '"Do A Little Turn" Fashion Rug',
     None,
     'Nothing complements an entry way like a dramatic, stylish rug. when customers walk across this rug they\'ll KNOW they\'re in for the shopping experience of their lives. They\'ll KNOW!',
     299, None, None, 5),

    ('Decorative', None,
     'Zecutine\'s "Light Me Up" Catwalk Tile',
     'Zecutine',
     'The "Light Me Up" Catwalk Tile is far more than just ordinary catwalk tile. It actually keeps the runway floor at an even 76 degrees Fahrenheit, allowing models to gilde across it comfortably. Warning: If the temperature begins to cilmb rapidly, cancel the runway show immediately as spontaneous combustion may occur.',
     30, None, None, 2),

    ('Decorative', None,
     '"Shop this Way" Lighting',
     None,
     'Like a beacon in the night for lost and wandering shoppers everywhere, comes a new sign from "Shop this Way". "Shop this Way" - making shops light up the dark since 1257.',
     99, {'Environment': 1}, None, 4),

    ('Decorative', None,
     '"Look this Way" Fashion Curtain',
     None,
     'The "Look this Way" Fashion Curtain is the must-have fixture of the season. Whether using it as a backdrop to display your finest fashions, a centrepiece that adds some mood to your elite boutique or a temporary wall to hide those unsightly items from "last years line" this curtain will always come through for you.',
     499, {'Environment': 3}, None, 4),

    ('Decorative', None,
     'Model This! Banner',
     None,
     'What Sim doesn\'t want to be immortalized on a decorative ceiling banner! Zecutine personally selects the finest models and the hottest fashions to spice up any retail environment.',
     155, {'Environment': 1}, None, 7),

    ('Decorative', None,
     'Zecutine\'s "Hydro Electric Lunar Cube" Luminescent Cube',
     'Zecutine',
     'Cutting edge lighting that is off the grid! Add a special splash of color to any gathering or event with these stackable cubes.',
     65, {'Environment': 3}, None, 1),

    ('Electronics', None,
     'Register Bisquit Number Cruncher',
     'Typax Co.',
     'The Register Bisquit is the perfect way to allow you to keep all the simoleons you\'ll be pulling in safe and protected. The cash drawer even includes a top-of-the-line WashMiMoney system so money goes in grimy and comes out shiny! Perfect for giving change on the rare occasion you ever have to.',
     249, None, None, 2),

    ('Lighting', None,
     'Zecutine Quad Lamp',
     'Zecutine',
     'The Zecutine Quad Lamp is the perfect fixture for every fine retail establishment. So sleek and stylish, it perfectly embodies the companies\' philosophy that "It\'s hip to be Zecutine."',
     399, {'Environment': 2}, None, 2),
]

conn = sqlite3.connect(DB, timeout=30)
conn.execute("PRAGMA busy_timeout = 30000")
cur = conn.cursor()
for cat, subcat, name, mfr, desc, cost, motives, skills, colours in items:
    cur.execute(
      "INSERT INTO items (pack_id, category, subcategory, name, manufacturer, "
      "description, cost_simoleons, motives, skills_increased, num_colours, source_url) "
      "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
      (PACK_ID, cat, subcat, name, mfr, desc, cost,
       json.dumps(motives) if motives else None, skills, colours, SOURCE_URL))
conn.commit()
n = cur.execute("SELECT count(*) FROM items WHERE pack_id = ?", (PACK_ID,)).fetchone()[0]
conn.close()
print(f"Inserted {len(items)}, pack {PACK_ID} total: {n}")
