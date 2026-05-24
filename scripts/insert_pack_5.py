import sqlite3
import json

DB = '/Users/bruno/Life/sims2.db'
PACK_ID = 5

# Source URLs from StrategyWiki (primary source)
URL_COMFORT = 'https://strategywiki.org/wiki/The_Sims_2:_Open_for_Business/Comfort'
URL_SURFACES = 'https://strategywiki.org/wiki/The_Sims_2:_Open_for_Business/Surfaces'
URL_DECORATION = 'https://strategywiki.org/wiki/The_Sims_2:_Open_for_Business/Decoration'
URL_ELECTRONICS = 'https://strategywiki.org/wiki/The_Sims_2:_Open_for_Business/Electronics'
URL_LIGHTING = 'https://strategywiki.org/wiki/The_Sims_2:_Open_for_Business/Lighting'
URL_HOBBIES = 'https://strategywiki.org/wiki/The_Sims_2:_Open_for_Business/Hobbies'
URL_MISC = 'https://strategywiki.org/wiki/The_Sims_2:_Open_for_Business/Miscellaneous'

# Each row: (category, subcategory, name, manufacturer, description, cost, motives_dict_or_None, skills_or_None, num_colours_or_None, source_url)
items = [
    # ===== COMFORT =====
    # Dining Chairs
    ('Comfort', None, 'Sit-Up-Straight Dining Chair', None, None, 700,
        {"Comfort": 6, "Environment": 2}, None, None, URL_COMFORT),
    # Living Chairs
    ('Comfort', None, 'Passable Mission Chair', None, None, 790,
        {"Comfort": 8, "Environment": 2}, None, None, URL_COMFORT),
    # Recliners
    ('Comfort', None, "Soldier's Quarter Recliner", None, None, 810,
        {"Comfort": 7, "Energy": 2, "Environment": 2}, None, None, URL_COMFORT),
    # Sofas and Loveseats
    ('Comfort', None, 'Lushcroft Antique Loveseat', None, None, 1140,
        {"Comfort": 8, "Energy": 2}, None, None, URL_COMFORT),
    ('Comfort', None, 'El Sol Sofa by Günter', 'Günter', None, 1390,
        {"Comfort": 8, "Energy": 2, "Environment": 2}, None, None, URL_COMFORT),
    # Beds
    ('Comfort', None, 'The Slumber Saddle of Sleepnir by Dulac Industries', 'Dulac Industries',
        'The "little brother" of The Legendary Bedscalibur will ensure that Snore\'s Hammer is no match for the impervious cloak of unconsciousness provided by this mighty bastion of repose. While only half the size of its larger sibling, it is no less valiant in its crusade against insomnia.',
        1080, {"Comfort": 5, "Energy": 5, "Environment": 2}, None, None, URL_COMFORT),
    ('Comfort', None, 'The Legendary Bedscalibur Sleep System by Dulac Industries', 'Dulac Industries',
        'Crafted from the nearly impervious heartwood of the Adamant Tree, the stoic lines and powerful understructure of The Legendary Bedscalibur Sleep System will withstand nocturnal tosses and turns of up to 500 Giganewtons. Feel free to eat any amount of lobster thermadore before snuggling down into this mighty citadel of slumber.',
        2300, {"Comfort": 6, "Energy": 6, "Environment": 4}, None, None, URL_COMFORT),
    # Misc Comfort
    ('Comfort', None, 'The Java de Pwi Barstool', None, None, 630,
        {"Comfort": 5, "Environment": 2}, None, None, URL_COMFORT),
    ('Comfort', None, 'Ug-No-More Makeover Station', None, None, 1200,
        None, 'Cosmotology', None, URL_COMFORT),

    # ===== SURFACES =====
    # Counters
    ('Surfaces', None, 'The Impossible Mission Counter', None, None, 740,
        {"Environment": 1}, 'Cleaning', None, URL_SURFACES),
    ('Surfaces', None, 'The More Impossible Mission Counter', None, None, 740,
        {"Environment": 1}, 'Cleaning', None, URL_SURFACES),
    ('Surfaces', None, 'The Impossible Mission Island Counter', None, None, 750,
        {"Environment": 1}, 'Cleaning', None, URL_SURFACES),
    ('Surfaces', None, 'Terrible Modern Counter', None, None, 650,
        {"Environment": 1}, 'Cleaning', None, URL_SURFACES),
    ('Surfaces', None, 'Good Witch Counters', None, None, 790,
        {"Environment": 2}, 'Cleaning', None, URL_SURFACES),
    # Tables
    ('Surfaces', None, 'Missionaire Dining Table', None, None, 950,
        None, None, None, URL_SURFACES),
    # Coffee Tables
    ('Surfaces', None, 'Mission Coffee Table by Lulu Designs', 'Lulu Designs', None, 230,
        None, None, None, URL_SURFACES),
    ('Surfaces', None, 'The Larger Mission Coffee Table by Lulu Designs', 'Lulu Designs', None, 280,
        None, None, None, URL_SURFACES),
    # End Tables
    ('Surfaces', None, 'The Mighty Mighty by Gustav Stickler', 'Gustav Stickler', None, 295,
        None, None, None, 'https://thesims.neoseeker.com/wiki/The_Sims_2:_Open_for_Business_-_Items'),
    # Shelves (display)
    ('Surfaces', None, 'Magisplay Tray', None, None, 50,
        {"Environment": 1}, None, None, URL_SURFACES),
    ('Surfaces', None, "The Tragic Stock-n-Stack Cube from UpDuggery n'Stuff", "UpDuggery n'Stuff",
        None, 150, {"Environment": 2}, None, None, URL_SURFACES),
    ('Surfaces', None, 'Quick Display by Sims Club Merchandise', 'Sims Club Merchandise',
        None, 200, {"Environment": 2}, None, None, URL_SURFACES),
    ('Surfaces', None, 'Just Corner Shelves', None, None, 200,
        {"Environment": 3}, None, None, URL_SURFACES),
    ('Surfaces', None, 'Just More Corner Shelves', None, None, 200,
        {"Environment": 3}, None, None, URL_SURFACES),
    ('Surfaces', None, 'Squat Pedestal by Selfless Salesman', 'Selfless Salesman',
        None, 220, {"Environment": 2}, None, None, URL_SURFACES),
    ('Surfaces', None, 'Roedisplay Concave Corner by Grant Industries', 'Grant Industries',
        None, 250, {"Environment": 3}, None, None, URL_SURFACES),
    ('Surfaces', None, 'Roedisplay Convex Corner by Grant Industries', 'Grant Industries',
        None, 250, {"Environment": 3}, None, None, URL_SURFACES),
    ('Surfaces', None, 'Just Shelves', None, None, 400,
        {"Environment": 4}, None, None, URL_SURFACES),
    ('Surfaces', None, 'Roedisplay by Grant Industries', 'Grant Industries',
        None, 500, {"Environment": 4}, None, None, URL_SURFACES),
    ('Surfaces', None, 'Decra-Chill Display by Refrigifreeze', 'Refrigifreeze',
        None, 800, {"Environment": 5}, None, None, URL_SURFACES),
    ('Surfaces', None, 'Show My Ride Display by Exotremo Cars', 'Exotremo Cars',
        None, 500, {"Environment": 3}, None, None, URL_SURFACES),

    # ===== DECORATION =====
    # Plants
    ('Decorative', None, "Pretty Pot o' Pansies", None, None, 180,
        {"Environment": 1}, None, None, URL_DECORATION),
    ('Decorative', None, 'Wangoof Wall Planter', None, None, 200,
        {"Environment": 2}, None, None, URL_DECORATION),
    # Sculptures
    ('Decorative', None, '"Collectible" Franky Bear', None, None, 250,
        {"Environment": 4}, None, None,
        'https://thesims.neoseeker.com/wiki/The_Sims_2:_Open_for_Business_-_Items'),
    ('Decorative', None, 'Beary Cute Pedestal', None, None, 600,
        {"Environment": 6}, None, None, URL_DECORATION),
    ('Decorative', None, 'Nuh-Uh Nutcracker', None, None, 650,
        {"Environment": 6}, None, None, URL_DECORATION),
    ('Decorative', None, "The Tray o' Orbs from Orby Designs", 'Orby Designs',
        None, 850, {"Environment": 5}, None, None, URL_DECORATION),
    ('Decorative', None, 'The Lying Fisherman Fountain', None, None, 1200,
        {"Environment": 8}, None, None, URL_DECORATION),
    ('Decorative', None, 'The Big Knight by Big Yard Dudes, Inc.', 'Big Yard Dudes, Inc.',
        None, 4500, {"Environment": 10}, None, None, URL_DECORATION),
    ('Decorative', None, 'The Big Diver by Big Yard Dudes, Inc.', 'Big Yard Dudes, Inc.',
        None, 4750, {"Environment": 10}, None, None, URL_DECORATION),
    ('Decorative', None, 'The Big Gorilla by Big Yard Dudes, Inc.', 'Big Yard Dudes, Inc.',
        None, 5000, {"Environment": 10}, None, None, URL_DECORATION),
    ('Decorative', None, 'The Big Ninja by Big Yard Dudes, Inc.', 'Big Yard Dudes, Inc.',
        None, 5500, {"Environment": 10}, None, None, URL_DECORATION),
    # Wall Hangings (paintings)
    ('Decorative', None, 'In the Park by Awalck', 'Awalck',
        None, 675, {"Environment": 6}, None, None, URL_DECORATION),
    ('Decorative', None, 'Geometry 101 by Mrs. Wieprecht', 'Mrs. Wieprecht',
        None, 2200, {"Environment": 10}, None, None, URL_DECORATION),
    ('Decorative', None, 'Opus by Rose Grace Wise', 'Rose Grace Wise',
        None, 3500, {"Environment": 10}, None, None, URL_DECORATION),
    # Mirrors
    ('Decorative', None, 'Reflection V', None, None, 500,
        {"Environment": 4}, 'Charisma', None, URL_DECORATION),
    ('Decorative', None, 'Functional Eloquence Mirror', None, None, 600,
        {"Environment": 4}, 'Charisma', None, URL_DECORATION),
    ('Decorative', None, 'Infinite Repetition Infinite Repetition Mirror', None, None, 750,
        {"Environment": 3}, 'Charisma', None, URL_DECORATION),
    # Rugs
    ('Decorative', None, 'Gleeful Welcome Mat by GleeCo', 'GleeCo',
        None, 375, None, None, None, URL_DECORATION),
    ('Decorative', None, 'GreetMe Mat by GleeCo', 'GleeCo',
        None, 425, None, None, None, URL_DECORATION),
    # Misc Decoration (signs, towels)
    ('Decorative', None, 'Open/Closed Sign of War and Commerce', None,
        'The Open/Closed sign controls the two elements that are essential to any business, employees and customers.',
        20, None, None, None, URL_DECORATION),
    ('Decorative', None, 'The "Towel on a Wooden Ring" by DecorCorp', 'DecorCorp',
        None, 125, {"Environment": 1}, None, None, URL_DECORATION),
    ('Decorative', None, 'The "Towel on a Metal Ring" by DecorCorp', 'DecorCorp',
        None, 150, {"Environment": 2}, None, None, URL_DECORATION),
    ('Decorative', None, "Mr. Generic's Sign - The Ceiling Model", None,
        'Is hung from the ceiling. Choose from a variety of design mode variations to fit the theme of your business.',
        150, {"Environment": 1}, None, None, URL_DECORATION),
    ('Decorative', None, 'Super Signguy Retail Sign... on a stick', None,
        None, 150, {"Environment": 1}, None, None, URL_DECORATION),
    ('Decorative', None, "Mr. Generic's Sign - The Floor Model", None,
        None, 175, {"Environment": 1}, None, None, URL_DECORATION),
    ('Decorative', None, 'Super Signguy Retail Sign', None,
        None, 175, {"Environment": 1}, None, None, URL_DECORATION),
    ('Decorative', None, 'The "Towel on a Metal Rod" by DecorCorp', 'DecorCorp',
        None, 200, {"Environment": 2}, None, None, URL_DECORATION),
    ('Decorative', None, 'The "Towel on a Wooden Rod" by DecorCorp', 'DecorCorp',
        None, 200, {"Environment": 3}, None, None, URL_DECORATION),
    ('Decorative', None, '"Lying in Wait" Screen', None,
        None, 945, {"Environment": 8}, None, None, URL_DECORATION),

    # ===== ELECTRONICS =====
    ('Electronics', None, "Aunt Julianna's Old Moneymaker", None,
        "Your clientele are the sort of stodgy, respectable Sims whose ancestors lived here long before it was even a country. They're not usually willing to part with their money, but since they own the gas company and the factories that supply you, they know they'll be getting it right back again. Keep their money in this distinguished old till while you hold it for them.",
        225, None, None, 2, URL_ELECTRONICS),
    ('Electronics', None, 'Electrono-Ticket Machine', None,
        "The Electrono-Ticket Machine has one sole purpose and that's to charge customers for the amount of time they spend on a business' property.",
        499, None, None, None, URL_ELECTRONICS),
    # Community Lot Only speakers / podium
    ('Electronics', None, 'Neukum Systems "Happy Shopping" Store Soundscape Wall Speaker',
        'Neukum Systems',
        None, 400, {"Fun": 2}, None, None, URL_ELECTRONICS),
    ('Electronics', None, 'Neukum Systems "Totally Rad" New Wave Wall Speaker',
        'Neukum Systems',
        None, 400, {"Fun": 2}, None, None, URL_ELECTRONICS),
    ('Electronics', None, 'Podium of Bonappitizon', None,
        None, 200, {"Environment": 10}, None, None, URL_ELECTRONICS),

    # ===== LIGHTING =====
    # Table Lamps
    ('Lighting', None, 'The Photon-Master 3000, Tabletop Edition', None,
        None, 220, {"Environment": 1}, None, None, URL_LIGHTING),
    # Floor Lamps
    ('Lighting', None, 'Alas, a Lamp', None,
        None, 340, {"Environment": 2}, None, None, URL_LIGHTING),
    ('Lighting', None, 'Euro-Torchiere Floor Lamp', None,
        None, 400, {"Environment": 2}, None, None, URL_LIGHTING),
    # Wall Lamps
    ('Lighting', None, 'Sheer Radiance Vanity Light', None,
        None, 90, {"Environment": 1}, None, None, URL_LIGHTING),
    ('Lighting', None, 'Cold Warrior Light', None,
        None, 190, {"Environment": 1}, None, None, URL_LIGHTING),
    ('Lighting', None, 'Outdoor Protector', None,
        None, 245, {"Environment": 1}, None, None, URL_LIGHTING),
    ('Lighting', None, 'Poetic Justice Wall Sconce', None,
        None, 270, {"Environment": 1}, None, None, URL_LIGHTING),
    ('Lighting', None, 'Enablature Brightener Wall Sconce', None,
        None, 285, {"Environment": 1}, None, None, URL_LIGHTING),
    # Ceiling/Hanging Lamps
    ('Lighting', None, 'Single-Track Light Set', None,
        None, 200, {"Environment": 1}, None, None, URL_LIGHTING),
    ('Lighting', None, 'Once Upon a Glowy Glow Glowlamp', None,
        None, 350, {"Environment": 2}, None, None, URL_LIGHTING),
    ('Lighting', None, 'Lucitious Hanging Pendant', None,
        None, 400, {"Environment": 2}, None, None, URL_LIGHTING),
    # Outdoor Lamps
    ('Lighting', None, 'Ankle-Height Light by GamGleam Industries', 'GamGleam Industries',
        None, 105, {"Environment": 1}, None, None, URL_LIGHTING),
    # Misc Lighting
    ('Lighting', None, 'Worldly Hue Streetlamp', None,
        None, 485, {"Environment": 2}, None, None, URL_LIGHTING),

    # ===== HOBBIES (Crafting Stations) =====
    ('Hobbies', None, 'The "That Smells Great!" Floral Workstation from \'Craftin\' It!\' Industries',
        "'Craftin' It!' Industries",
        'Flower stations cannot be set for sale on a sim-owned business. Crafts daisy, wildflower, tulip, mixed, rose, and snapdragon bouquets based on Flower Arranging talent badge level.',
        1000, None, 'Flower Arranging', None, URL_HOBBIES),
    ('Hobbies', None, 'The Crazy Fun Toybench from \'Craftin\' It!\' Industries',
        "'Craftin' It!' Industries",
        'Toy benches cannot be set for sale on a sim-owned business. Crafts blocks, fire trucks, clown-in-a-box, kites, spinners, and water wigglers. When crafted, there is a chance the toy may be "evil," producing humorous results.',
        1500, None, 'Toy Making', None, URL_HOBBIES),
    ('Hobbies', None, 'The "Non-Deadly" Robot Crafting Station from \'Craftin\' It!\' Industries',
        "'Craftin' It!' Industries",
        'Crafts robots that can perform a variety of household tasks. Higher Robotics talent badge unlocks more advanced robots, including the Servo.',
        2000, None, 'Robotics', None, URL_HOBBIES),

    # ===== MISCELLANEOUS =====
    # Dressers
    ('Miscellaneous', None, 'Anti-Quaint-Ed-Medium Ltd. Ed. Armoire', None,
        None, 235, None, None, None, URL_MISC),
    ('Miscellaneous', None, 'Werkbunnst Medium Stonewood Dresser', None,
        None, 490, {"Environment": 2}, None, None, URL_MISC),
    ('Miscellaneous', None, 'Medium Decorative House Armoire', None,
        None, 525, {"Environment": 2}, None, None, URL_MISC),
    ('Miscellaneous', None, 'Supreme Cabinet of the Lesser Items', None,
        None, 535, {"Environment": 2}, None, None, URL_MISC),
    # Decorative House Armoire (from Neoseeker, missing from StrategyWiki)
    ('Miscellaneous', None, 'Decorative House Armoire', None,
        None, 550, {"Environment": 2}, None, None,
        'https://thesims.neoseeker.com/wiki/The_Sims_2:_Open_for_Business_-_Items'),
    ('Miscellaneous', None, 'Sun King Drawers by Royale Furniture Co.', 'Royale Furniture Co.',
        None, 850, {"Environment": 3}, None, None, URL_MISC),
    ('Miscellaneous', None, 'Rob R. Barron "Nouveau" Medium Wardrobe', 'Rob R. Barron',
        None, 950, {"Environment": 3}, None, None, URL_MISC),
    ('Miscellaneous', None, 'Ye Closet', None,
        None, 1100, {"Environment": 3}, None, None, URL_MISC),
    ('Miscellaneous', None, 'Touch of Teak Tansu Medium Dresser', None,
        None, 1450, {"Environment": 4}, None, None, URL_MISC),
    ('Miscellaneous', None, '"Hold Me Closer" by Tiny Dresser Co.', 'Tiny Dresser Co.',
        None, 2000, {"Environment": 6}, None, None, URL_MISC),
    # Children
    ('Miscellaneous', None, '"Squeezin\' It" Lemonade Stand', None,
        'Enables children to make lemonade in 6-cup batches and sell it for an average price of about §6-9 per cup. The stand trains the cooking skill.',
        120, {"Fun": 10, "Environment": 6}, 'Cooking', None, URL_MISC),
    # Party (bar from Neoseeker)
    ('Miscellaneous', None, 'The Impossible Mission Island Bar', None,
        None, 1900, {"Fun": 3}, None, None,
        'https://thesims.neoseeker.com/wiki/The_Sims_2:_Open_for_Business_-_Items'),
    # Misc Misc
    ('Miscellaneous', None, 'Trash Trapper 901i', None,
        None, 40, None, None, None, URL_MISC),
]

conn = sqlite3.connect(DB, timeout=30)
conn.execute("PRAGMA busy_timeout = 30000")
cur = conn.cursor()
for cat, subcat, name, mfr, desc, cost, motives, skills, colours, source_url in items:
    cur.execute(
        "INSERT INTO items (pack_id, category, subcategory, name, manufacturer, "
        "description, cost_simoleons, motives, skills_increased, num_colours, source_url) "
        "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
        (PACK_ID, cat, subcat, name, mfr, desc, cost,
         json.dumps(motives) if motives else None, skills, colours, source_url))
conn.commit()
n = cur.execute("SELECT count(*) FROM items WHERE pack_id = ?", (PACK_ID,)).fetchone()[0]
conn.close()
print(f"Inserted {len(items)}, pack {PACK_ID} total: {n}")
