"""Insert The Sims 2: Nightlife buy-mode items (pack_id=3) into sims2.db.

Source: StrategyWiki — multiple sub-pages under
https://strategywiki.org/wiki/The_Sims_2:_Nightlife/New_Objects.
Each item references the specific sub-page it came from.

Schema fields:
    pack_id, category, subcategory, name, manufacturer, description,
    cost_simoleons, motives (JSON dict), skills_increased, num_colours, source_url

Notes on parsing choices:
    - "manufacturer" is the text after " by " in the item's name, when present.
    - "description" is the wiki commentary text shown below the item's stat
      table (verbatim). NULL if the wiki shows no commentary for the item.
    - "motives" come from the "Need Effects" row, e.g. "Comfort 8, Energy 2"
      -> {"Comfort": 8, "Energy": 2}. NULL when the page omits effects.
    - "skills_increased" comes from the "Skill(s)" row.
    - "num_colours" — StrategyWiki does not list colour counts, so NULL.
    - "subcategory" — NULL per the workflow instructions.
"""

import sqlite3
import json

DB = '/Users/bruno/Life/sims2.db'
PACK_ID = 3

URL_COMFORT = 'https://strategywiki.org/wiki/The_Sims_2:_Nightlife/Comfort'
URL_SURFACES = 'https://strategywiki.org/wiki/The_Sims_2:_Nightlife/Surfaces'
URL_DECORATIVE = 'https://strategywiki.org/wiki/The_Sims_2:_Nightlife/Decorative'
URL_PLUMBING = 'https://strategywiki.org/wiki/The_Sims_2:_Nightlife/Plumbing'
URL_ELECTRONICS = 'https://strategywiki.org/wiki/The_Sims_2:_Nightlife/Electronics'
URL_LIGHTING = 'https://strategywiki.org/wiki/The_Sims_2:_Nightlife/Lighting'
URL_HOBBIES = 'https://strategywiki.org/wiki/The_Sims_2:_Nightlife/Hobbies'
URL_MISCELLANEOUS = 'https://strategywiki.org/wiki/The_Sims_2:_Nightlife/Miscellaneous'
URL_OTHER = 'https://strategywiki.org/wiki/The_Sims_2:_Nightlife/Other'

# Each tuple:
# (category, subcategory, name, manufacturer, description, cost, motives,
#  skills, num_colours, source_url)
items = [
    # --- Comfort (URL_COMFORT) ---
    ('Comfort', None, 'Jacuster\'s "Last Stand" Sectional Booth', 'Jacuster',
     "This is the only booth in The Sims 2: Nightlife and so counts as the booth for subinteractions reviewed in New Socials. These booths will join when placed on touching tiles. If three of these booths are placed at a 90-degree angle or 270-degree angle it will form an interior or exterior corner depending on how you arrange this object.",
     300, {"Comfort": 8, "Energy": 2}, None, None, URL_COMFORT),

    ('Comfort', None, 'Hipster Metal Chair by Big Daddy', 'Big Daddy',
     None, 350, {"Comfort": 4, "Environment": 1}, None, None, URL_COMFORT),

    ('Comfort', None, '"More Sleeka" Dining Chair by Simplonics', 'Simplonics',
     None, 650, {"Comfort": 6, "Environment": 1}, None, None, URL_COMFORT),

    ('Comfort', None, '"Contorto" Dining Chair by Ernesto Doloroso', 'Ernesto Doloroso',
     None, 850, {"Comfort": 7, "Environment": 2}, None, None, URL_COMFORT),

    ('Comfort', None, 'Molded Sectional by WorldMold', 'WorldMold',
     "These chairs connect and will make 90 and 270 degree turns. However, they can not act as booths.",
     255, {"Comfort": 6, "Energy": 1}, None, None, URL_COMFORT),

    ('Comfort', None, '"Mr Section" by Comfortitude', 'Comfortitude',
     "These chairs also connect and make angles. They can't act as booths either.",
     255, {"Comfort": 8, "Energy": 2}, None, None, URL_COMFORT),

    ('Comfort', None, '"Mr Section with Arms" by Comfortitude', 'Comfortitude',
     "Connects with itself and the above object. If a side with arms is connected, the arms will be removed but only on the connecting side.",
     260, {"Comfort": 8, "Energy": 2}, None, None, URL_COMFORT),

    ('Comfort', None, 'Deep Sleeper by Igor and Sons', 'Igor and Sons',
     "Igor and Sons, crafters of quality and comfort for over one thousand years has done it!  Form!  Function!  Unnecessary grandeur!  You can rest assured that when you take sanctuary beneath the reassuringly opaque lid and settle into its seductive satin embrace that only the dead will find a sounder sleep. Arise refreshed and ready to tackle the night. Homeland soil not included.",
     1500, {"Comfort": 1, "Energy": 7}, None, None, URL_COMFORT),

    ('Comfort', None, 'Hipster Barstool by Big Daddy', 'Big Daddy',
     None, 340, {"Comfort": 5}, None, None, URL_COMFORT),

    ('Comfort', None, '"Sleeka" Barstool by Simplonics', 'Simplonics',
     None, 600, {"Comfort": 5, "Environment": 1}, None, None, URL_COMFORT),

    ('Comfort', None, 'The Sumptuous Brasserie Barstool', None,
     None, 680, {"Comfort": 6, "Environment": 1}, None, None, URL_COMFORT),

    # --- Surfaces (URL_SURFACES) ---
    ('Surfaces', None, 'The Forbidden Fruit Counter by Neontrix', 'Neontrix',
     None, 590, None, None, None, URL_SURFACES),

    ('Surfaces', None, '"NeonServe" by Neontrix', 'Neontrix',
     "Connects with \"NeonBar\" by Neontrix.",
     590, None, None, None, URL_SURFACES),

    ('Surfaces', None, 'Fat City Counters', None,
     None, 630, None, None, None, URL_SURFACES),

    ('Surfaces', None, 'The "Sometimes A Man Is An Island" Counter Island, by Fat City Counters', 'Fat City Counters',
     None, 630, None, None, None, URL_SURFACES),

    ('Surfaces', None, '"Castanoga" Counter by Wood You Believe Furnishings', 'Wood You Believe Furnishings',
     None, 680, None, None, None, URL_SURFACES),

    ('Surfaces', None, 'Recherché Counter Island', None,
     None, 680, None, None, None, URL_SURFACES),

    ('Surfaces', None, 'Vintage Retro Classic Dining Table', None,
     None, 235, None, None, None, URL_SURFACES),

    ('Surfaces', None, 'Good Taste Dining Table', None,
     None, 400, None, None, None, URL_SURFACES),

    ('Surfaces', None, 'American Tableau Table', None,
     None, 425, None, None, None, URL_SURFACES),

    ('Surfaces', None, '"Visivue" Dining Table', None,
     None, 500, None, None, None, URL_SURFACES),

    ('Surfaces', None, '"La Table" Square Dining Table', None,
     None, 710, None, None, None, URL_SURFACES),

    ('Surfaces', None, 'Great Taste Dining Table', None,
     None, 810, None, None, None, URL_SURFACES),

    ('Surfaces', None, 'Impeccable Taste Dining Table', None,
     None, 850, None, None, None, URL_SURFACES),

    ('Surfaces', None, '"La Table" Long Dining Table', None,
     None, 876, None, None, None, URL_SURFACES),

    ('Surfaces', None, 'The Qube', None,
     None, 340, None, None, None, URL_SURFACES),

    # --- Decorative (URL_DECORATIVE) ---
    # Plants
    ('Decorative', None, 'Hanging Flower by Copur Ceramics', 'Copur Ceramics',
     "A plant that hangs from the wall.",
     100, None, None, None, URL_DECORATIVE),

    ('Decorative', None, 'Large Flower Arrangement', None,
     "Mark a tombstone with this bouquet.",
     155, None, None, None, URL_DECORATIVE),

    ('Decorative', None, "Potted Ficus from Nature's Garden", "Nature's Garden",
     "This plant is surrounded by the sectional sofas.",
     320, None, None, None, URL_DECORATIVE),

    ('Decorative', None, '"Potted Plant in Spiral Elegance" an existential piece by Natural Pretzel', 'Natural Pretzel',
     "You don't need to trim this plant.",
     150, None, None, None, URL_DECORATIVE),

    ('Decorative', None, 'Potted Palm', None,
     None, 600, None, None, None, URL_DECORATIVE),

    # Sculptures
    ('Decorative', None, "Bit O'This and That", None,
     "This object doesn't give Sims salt and pepper. It's purely a decoration.",
     150, None, None, None, URL_DECORATIVE),

    ('Decorative', None, 'Potted Potential', None,
     None, 300, None, None, None, URL_DECORATIVE),

    ('Decorative', None, 'The Sorrowful Scions', None,
     "Find this peculiar object all througout Downtown.",
     450, None, None, None, URL_DECORATIVE),

    ('Decorative', None, 'Rackmaster 850 Bowling Ball Rack by Hurling Matters', 'Hurling Matters',
     "This object isn't functional, it just improves the look of your bowling alleys.",
     2000, None, None, None, URL_DECORATIVE),

    ('Decorative', None, 'Bust of Tylopoda', None,
     "This head may recall a historical figure in the Sims universe.",
     3130, None, None, None, URL_DECORATIVE),

    ('Decorative', None, 'Florid Font', None,
     "This fountain is just like the ones in University.",
     5800, None, None, None, URL_DECORATIVE),

    ('Decorative', None, 'The Gray Woman of SimCity', None,
     "This statue looks over the Downtown graveyard.",
     6000, None, None, None, URL_DECORATIVE),

    # Wall Hangings
    ('Decorative', None, 'Feckless Accessories for the Kitchen', None,
     None, 70, None, None, None, URL_DECORATIVE),

    ('Decorative', None, '"Sims Must Wash Hands" Sign', None,
     "This object won't make sloppy Sims clean up. You have to do that.",
     50, None, None, None, URL_DECORATIVE),

    ('Decorative', None, 'Llama Xing Sign', None,
     None, 70, None, None, None, URL_DECORATIVE),

    ('Decorative', None, 'Children Safety Sign', None,
     "Signs can't be attached to poles.",
     70, None, None, None, URL_DECORATIVE),

    ('Decorative', None, 'Exclaim! Sign', None,
     None, 71, None, None, None, URL_DECORATIVE),

    ('Decorative', None, 'Uber-Duper Deluxe Curves Ahead Sign', None,
     None, 72, None, None, None, URL_DECORATIVE),

    ('Decorative', None, 'An Anonymous Masterpiece', None,
     None, 110, None, None, None, URL_DECORATIVE),

    ('Decorative', None, 'Reprint Serial #S-COPU4', None,
     "A landscape painting from an unknown artist.",
     130, None, None, None, URL_DECORATIVE),

    ('Decorative', None, 'Route 66', None,
     None, 200, None, None, None, URL_DECORATIVE),

    ('Decorative', None, 'Spring Majesty', None,
     None, 291, None, None, None, URL_DECORATIVE),

    ('Decorative', None, '"Nature\'s Perfection" by E.Z. Phun', 'E.Z. Phun',
     None, 299, None, None, None, URL_DECORATIVE),

    ('Decorative', None, 'Four Vegetables in repose', None,
     None, 325, None, None, None, URL_DECORATIVE),

    ('Decorative', None, 'Marketing Print by Seph Epia', 'Seph Epia',
     None, 330, None, None, None, URL_DECORATIVE),

    ('Decorative', None, '"That Place Over There" by Retina Bluri', 'Retina Bluri',
     None, 550, None, None, None, URL_DECORATIVE),

    ('Decorative', None, '"Lily Pads" by Myo Pia', 'Myo Pia',
     "This painting hangs in the art museum Downtown.",
     625, None, None, None, URL_DECORATIVE),

    ('Decorative', None, '"Pineapple" by Lynn D\'Saye', "Lynn D'Saye",
     None, 850, None, None, None, URL_DECORATIVE),

    ('Decorative', None, '"Grilled Cheese" by Renu Tumush', 'Renu Tumush',
     None, 850, None, None, None, URL_DECORATIVE),

    ('Decorative', None, '"Sent to My Room Without Dinner" by Picts Ellle', 'Picts Ellle',
     None, 900, None, None, None, URL_DECORATIVE),

    ('Decorative', None, '"A Stroke" by Alfred D\'Simvo', "Alfred D'Simvo",
     None, 1700, None, None, None, URL_DECORATIVE),

    ('Decorative', None, '"B Stroke" by Alfred D\'Simvo', "Alfred D'Simvo",
     None, 1700, None, None, None, URL_DECORATIVE),

    ('Decorative', None, '"C Stroke" by Alfred D\'Simvo', "Alfred D'Simvo",
     None, 1700, None, None, None, URL_DECORATIVE),

    ('Decorative', None, 'Cantankerous Splatters', None,
     None, 2750, None, None, None, URL_DECORATIVE),

    ('Decorative', None, '"Two Dogs and an Olive" by Mixt Hupp', 'Mixt Hupp',
     "Create your own signs from the artpieces in The Sims 2.",
     2900, None, None, None, URL_DECORATIVE),

    # Mirrors
    ('Decorative', None, '"Bigger is Better" Wall Mirror by ExPand', 'ExPand',
     None, 450, None, "Charisma", None, URL_DECORATIVE),

    ('Decorative', None, 'Modart Noudeco Mirror (1-panel)', None,
     "A design mode variation lets you make this a continuous wall mirror.",
     660, None, "Charisma", None, URL_DECORATIVE),

    ('Decorative', None, 'Modart Noudeco Mirror (3-panel)', None,
     None, 660, None, "Charisma", None, URL_DECORATIVE),

    # Rugs
    ('Decorative', None, 'Chazz Gassed Incandescent Floor Tile', None,
     "Try any combination of tiles you want. These tiles can even be placed under other objects. These dance floor tiles have several different settings. Changing them for one tile affects all tiles on the lot.",
     30, None, None, None, URL_DECORATIVE),

    ('Decorative', None, '"Thirsty" the bath mat', None,
     "This rug is meant for the bathroom.",
     50, None, None, None, URL_DECORATIVE),

    ('Decorative', None, 'The Fun Spot Kids Rug', None,
     None, 135, None, None, None, URL_DECORATIVE),

    ('Decorative', None, 'Recherché Floor Runner', None,
     "This rug doesn't have to go under coffins.",
     325, None, None, None, URL_DECORATIVE),

    ('Decorative', None, '"Unbridled Braids" Oval Rug', None,
     None, 350, None, None, None, URL_DECORATIVE),

    ('Decorative', None, 'Recalling Rug', None,
     None, 500, None, None, None, URL_DECORATIVE),

    ('Decorative', None, 'Sung-Gyu Sunburst Oriental Rug', None,
     None, 800, None, None, None, URL_DECORATIVE),

    ('Decorative', None, 'The Inlaid Medallion', None,
     None, 875, None, None, None, URL_DECORATIVE),

    ('Decorative', None, 'Recalling Rug 3x3', None,
     None, 1000, None, None, None, URL_DECORATIVE),

    # Decorative Miscellaneous
    ('Decorative', None, 'ClubCube by Luminescent Projections', 'Luminescent Projections',
     "Another light source for your nightclubs. Also club cubes can be stacked on one another. The ClubCube can be programmed just like the dance floor tiles. It offers the same interactions as them. Changing the cube will not affect floor tile settings.",
     65, None, None, None, URL_DECORATIVE),

    ('Decorative', None, 'Juice on the Wall Sculpture', None,
     "This isn't a bar, it just looks like a drink rack.",
     240, None, None, None, URL_DECORATIVE),

    ('Decorative', None, 'The HottCorp Burning 8-R Series Fire Jet', 'HottCorp',
     None, 325, None, None, None, URL_DECORATIVE),

    # --- Plumbing (URL_PLUMBING) ---
    ('Plumbing', None, 'Shinytyme Kitchen Sink by Gurglomics', 'Gurglomics',
     "This sink must be placed in a counter.",
     300, {"Hygiene": 5}, None, None, URL_PLUMBING),

    # --- Electronics (URL_ELECTRONICS) ---
    ('Electronics', None, 'SwingarmCo 27" Multivid V Television', 'SwingarmCo',
     "This wall mounted TV contains the same features and interactions as other TVs.",
     750, {"Fun": 7, "Environment": 3}, None, None, URL_ELECTRONICS),

    ('Electronics', None, 'Dancing Fiend Jukebox', None,
     "Contains all the same features as other stereos including the Dance Smustle interaction.",
     1100, {"Fun": 9, "Environment": 2}, None, None, URL_ELECTRONICS),

    ('Electronics', None, 'VovoPhonicSim Karaoke Machine', None,
     None, 1800, {"Fun": 8, "Environment": 1}, "Creativity", None, URL_ELECTRONICS),

    ('Electronics', None, 'The GrooveLayer 9000 Professional DJ Booth by HotBeets', 'HotBeets',
     "Contains the same interactions as a stereo plus DJ-specific interactions: Work as the DJ, Be the DJ, Change Style, Request.",
     2750, {"Fun": 10, "Environment": 3}, "Creativity", None, URL_ELECTRONICS),

    # --- Lighting (URL_LIGHTING) ---
    ('Lighting', None, 'Romantic Romance by Elle and Eye', 'Elle and Eye',
     None, 100, {"Environment": 1}, None, None, URL_LIGHTING),

    ('Lighting', None, '"Squintimacy" Votive table lamp by Dimview and Co.', 'Dimview and Co.',
     None, 110, {"Environment": 1}, None, None, URL_LIGHTING),

    ('Lighting', None, 'Mr. Lampy McFourlegs', None,
     None, 150, {"Environment": 1}, None, None, URL_LIGHTING),

    ('Lighting', None, '"Belle Epoque" Tiffany wall lamp by Frufru Lighting Design', 'Frufru Lighting Design',
     None, 50, {"Environment": 1}, None, None, URL_LIGHTING),

    ('Lighting', None, 'Lunatech Light Disc', None,
     None, 95, {"Environment": 1}, None, None, URL_LIGHTING),

    ('Lighting', None, 'One Pin, Two Pin', None,
     None, 125, {"Environment": 1}, None, None, URL_LIGHTING),

    ('Lighting', None, '"Five Diamonds" Wall Light', None,
     None, 130, {"Environment": 1}, None, None, URL_LIGHTING),

    ('Lighting', None, 'EverGlow Uranium Rod', None,
     "Connects with itself and plutonium rods.",
     170, {"Environment": 1}, None, None, URL_LIGHTING),

    ('Lighting', None, 'EverGlow Plutonium Rod', None,
     "Connects with itself and uranium rods.",
     175, {"Environment": 1}, None, None, URL_LIGHTING),

    ('Lighting', None, 'BeamOLite Compacto Wall Lamp by Ray Diant', 'Ray Diant',
     None, 210, {"Environment": 1}, None, None, URL_LIGHTING),

    ('Lighting', None, 'BeamOLite Extendo Wall Lamp by Ray Diant', 'Ray Diant',
     None, 225, {"Environment": 1}, None, None, URL_LIGHTING),

    ('Lighting', None, '"Diamonds Forever" Wall Light', None,
     None, 500, {"Environment": 2}, None, None, URL_LIGHTING),

    ('Lighting', None, 'The Shadow Streamer', None,
     "This light and the next one profiled are programmable club lights that allow you to manipulate them in a number of ways. You can select what light patterns it will do. They are also individual so you can select what lights flash on and off and when they do it. By default they flash on and off at the same time.",
     375, {"Environment": 2}, None, None, URL_LIGHTING),

    ('Lighting', None, 'The Gobo-a-Go-Go Spotlighter by LumiO', 'LumiO',
     None, 425, {"Environment": 2}, None, None, URL_LIGHTING),

    ('Lighting', None, 'The Prismo RotoBall by LumiO', 'LumiO',
     None, 550, {"Environment": 3}, None, None, URL_LIGHTING),

    # --- Hobbies (URL_HOBBIES) ---
    ('Hobbies', None, 'ElectroDance Sphere by LimIntense Unlimited', 'LimIntense Unlimited',
     "The dance sphere is a major element of dates and outings.",
     3500, {"Fun": 10}, "Body", None, URL_HOBBIES),

    ('Hobbies', None, '"52 Pickup" Card Table', None,
     "The card table needs chairs around it to be interacted with. When you place chairs next to the table, the chair automatically faces the table. When you move the table, the chairs are moved with the object.",
     630, {"Fun": 9}, None, None, URL_HOBBIES),

    ('Hobbies', None, '"Pinmaster 3000" Bowling Alley by Hurling Fun Products, Inc', 'Hurling Fun Products, Inc',
     "Bowling is a new pastime in The Sims 2: Nightlife.",
     5500, {"Fun": 10}, "Body", None, URL_HOBBIES),

    # --- Miscellaneous (URL_MISCELLANEOUS) ---
    # Party (bars)
    ('Misc', None, '"The Grease Stands Alone" Island Bar', None,
     "Connects with The \"Sometimes A Man Is An Island\" Counter Island, by Fat City Counters island counter.",
     1780, {"Fun": 3}, None, None, URL_MISCELLANEOUS),

    ('Misc', None, 'The Oasis', None,
     "Connects with Recherché Counter Island.",
     1850, {"Fun": 3}, None, None, URL_MISCELLANEOUS),

    ('Misc', None, '"NeonBar" by Neontrix', 'Neontrix',
     "Connects with \"NeonServe\" by Neontrix island counter.",
     2100, {"Fun": 3}, None, None, URL_MISCELLANEOUS),

    # Cars
    ('Vehicles', None, 'The Smoogo Minima', None,
     None, 950, {"Comfort": 1, "Fun": 2}, None, None, URL_MISCELLANEOUS),

    ('Vehicles', None, 'The Smord P328', None,
     None, 2250, {"Comfort": 1, "Fun": 4}, None, None, URL_MISCELLANEOUS),

    ('Vehicles', None, 'The Landwhale by Heaveola', 'Heaveola',
     None, 4250, {"Comfort": 4, "Energy": 1, "Fun": 2}, None, None, URL_MISCELLANEOUS),

    ('Vehicles', None, 'The Yomoshoto Evasion', None,
     None, 6250, {"Comfort": 6, "Energy": 2, "Fun": 5}, None, None, URL_MISCELLANEOUS),

    ('Vehicles', None, 'Hunka 711 by Hwang Motors', 'Hwang Motors',
     None, 11950, {"Comfort": 8, "Energy": 3, "Fun": 9}, None, None, URL_MISCELLANEOUS),

    # Miscellaneous (photo booth)
    ('Misc', None, '"Sit \'n\'Grin" Photo Booth from iBurn Commercial Imagery', 'iBurn Commercial Imagery',
     None, 1300, {"Fun": 9}, None, None, URL_MISCELLANEOUS),

    # --- Other / Community-Lot Only (URL_OTHER) ---
    ('Surfaces', None, 'Chiclettina "Fjord" All purpose Counter', 'Chiclettina',
     "Community-lot only counter.",
     750, {"Environment": 2}, None, None, URL_OTHER),

    ('Decorative', None, 'Signs of Elliptical Joy by Alexandra Workman', 'Alexandra Workman',
     "Community-lot only sign.",
     100, {"Environment": 1}, None, None, URL_OTHER),

    ('Decorative', None, 'The Parallelosign by Signalellocorp', 'Signalellocorp',
     "Community-lot only sign.",
     100, {"Environment": 1}, None, None, URL_OTHER),

    ('Decorative', None, 'Restaurant Sign by Upturned Nose', 'Upturned Nose',
     "Community-lot only restaurant sign.",
     100, {"Environment": 10}, None, None, URL_OTHER),

    ('Electronics', None, 'Neukum Systems "Hep Cat" 50s Rock Wall Speaker', 'Neukum Systems',
     "Plays only one kind of music stated in the object name.",
     400, {"Fun": 2}, None, None, URL_OTHER),

    ('Electronics', None, 'Neukum Systems "Isorhythm" Classical Wall Speaker', 'Neukum Systems',
     "Plays only one kind of music stated in the object name.",
     400, {"Fun": 2}, None, None, URL_OTHER),

    ('Appliances', None, 'Tempest Cooktop from Cuas', 'Cuas',
     "Spawns the chef NPC. Required for restaurants. This object is also available with Open for Business.",
     2500, {"Environment": 10}, None, None, URL_OTHER),

    ('Misc', None, '"Gastronomique" Restaurant Podium', None,
     "Required for restaurants. Spawns the host and server NPCs.",
     200, None, None, None, URL_OTHER),

    ('Misc', None, '"Compulsion" Fragrance Display', None,
     "Sells cologne at 1, 3, 5 and 10 bottles per purchase. Cologne can be a turn on or off and so has strategic advantage in the dating game.",
     3500, {"Fun": 4, "Environment": 9}, None, None, URL_OTHER),
]

conn = sqlite3.connect(DB, timeout=30)
conn.execute("PRAGMA busy_timeout = 30000")
cur = conn.cursor()

for cat, subcat, name, mfr, desc, cost, motives, skills, colours, src in items:
    cur.execute(
        "INSERT INTO items (pack_id, category, subcategory, name, manufacturer, "
        "description, cost_simoleons, motives, skills_increased, num_colours, source_url) "
        "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
        (PACK_ID, cat, subcat, name, mfr, desc, cost,
         json.dumps(motives) if motives else None, skills, colours, src),
    )

conn.commit()
n = cur.execute("SELECT count(*) FROM items WHERE pack_id = ?", (PACK_ID,)).fetchone()[0]
conn.close()
print(f"Inserted {len(items)}, pack {PACK_ID} total: {n}")
