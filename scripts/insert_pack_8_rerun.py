import sqlite3, json

DB = '/Users/bruno/Life/sims2.db'
PACK_ID = 8

existing_names = set()
conn = sqlite3.connect(DB, timeout=30)
conn.execute("PRAGMA busy_timeout = 30000")
cur = conn.cursor()
for (name,) in cur.execute("SELECT name FROM items WHERE pack_id = ?", (PACK_ID,)):
    existing_names.add(name)

# Pets expansion — non-pet buy-mode items from StrategyWiki Pets per-category pages.
# Schema: (category, subcategory, name, manufacturer, description, cost, motives_or_None, skills_or_None, colours, source_url)

URL_COMFORT     = "https://strategywiki.org/wiki/The_Sims_2:_Pets/Comfort"
URL_SURFACES    = "https://strategywiki.org/wiki/The_Sims_2:_Pets/Surfaces"
URL_DECORATION  = "https://strategywiki.org/wiki/The_Sims_2:_Pets/Decoration"
URL_LIGHTING    = "https://strategywiki.org/wiki/The_Sims_2:_Pets/Lighting"
URL_ELECTRONICS = "https://strategywiki.org/wiki/The_Sims_2:_Pets/Electronics"
URL_PLUMBING    = "https://strategywiki.org/wiki/The_Sims_2:_Pets/Plumbing"
URL_MISC        = "https://strategywiki.org/wiki/The_Sims_2:_Pets/Miscellaneous"
URL_OTHER       = "https://strategywiki.org/wiki/The_Sims_2:_Pets/Other"

new_items = [
    # ----- Comfort -----
    ("Comfort", None, "Little Space Rangers Chair", None, None, 175,
     {"comfort": 3}, None, None, URL_COMFORT),
    ("Comfort", None, "Nuclear Family Dining Chair by Nuclar Novelties", "Nuclar Novelties", None, 450,
     {"comfort": 6}, None, None, URL_COMFORT),
    ("Comfort", None, "E-to-the-Z Chair", None, None, 875,
     {"comfort": 8, "environment": 2}, None, None, URL_COMFORT),
    ("Comfort", None, "Lounge-O-Rama by Nuclar Novelties", "Nuclar Novelties", None, 850,
     {"comfort": 8, "energy": 2, "environment": 2}, None, None, URL_COMFORT),
    ("Comfort", None, "Atomicles Loveseat by Nucular Novelties", "Nucular Novelties", None, 1000,
     {"comfort": 8, "energy": 2}, None, None, URL_COMFORT),
    ("Comfort", None, "Super Settee by Sputnix Furnishings", "Sputnix Furnishings", None, 1375,
     {"comfort": 8, "energy": 2, "environment": 1}, None, None, URL_COMFORT),
    ("Comfort", None, "SpaceKid Sims Sonic Sleeper", None,
     "After a dynamic day of saving the universe - even SpaceKid Sim needs to power up again. Tuck your little SpaceKid into the Sonic Sleeper and let their dreams take flight because \"If a SpaceKid doesn't sleep then no aliens can be beat.\"",
     500, {"comfort": 3, "energy": 3}, None, None, URL_COMFORT),
    ("Comfort", None, "Sleepwave 42 by Streamlined Industries", "Streamlined Industries",
     "Utilizing technology far beyond our comprehension, Streamlined Industries has created a sleeping appliance that enhances both Energy Output (EO) and Overal Comfort Potential (OCP) by using 42 different calculations to determine the length of sleep needed for Maximum Energy Gain (MEG). The Sleepwave 42 is the ultimate answer to a good night's sleep and everything else...",
     2500, {"comfort": 6, "energy": 6, "environment": 5}, None, None, URL_COMFORT),
    ("Comfort", None, "Atom Bench by Nucular Novelties", "Nucular Novelties", None, 600,
     {"comfort": 8, "energy": 2, "environment": 10}, None, None, URL_COMFORT),
    ("Comfort", None, "Barstool by Simulated Comfort", "Simulated Comfort", None, 690,
     {"comfort": 7, "environment": 2}, None, None, URL_COMFORT),

    # ----- Surfaces -----
    ("Surfaces", None, "Neo-Quartzo by Astro-Tops", "Astro-Tops", None, 770,
     {"environment": 2}, "Cleaning", None, URL_SURFACES),
    ("Surfaces", None, "Marbleplex Island Counter by Astro-Tops Design", "Astro-Tops Design", None, 770,
     {"environment": 2}, "Cleaning", None, URL_SURFACES),
    ("Surfaces", None, "Formicium Counter by Astro-Tops Design", "Astro-Tops Design", None, 770,
     {"environment": 2}, None, None, URL_SURFACES),
    ("Surfaces", None, "Beta Fomicron Dining Table", None, None, 260,
     None, None, None, URL_SURFACES),
    ("Surfaces", None, "Junior Cosmonauts Bedside Table", None, None, 115,
     None, None, None, URL_SURFACES),
    ("Surfaces", None, "Inner Atmos End Table", None, None, 260,
     None, None, None, URL_SURFACES),
    ("Surfaces", None, "Zip Zap! Coffee Table", None, None, 300,
     {"environment": 2}, None, None, URL_SURFACES),
    ("Surfaces", None, "Andromeda Li'l Astronaut Desk", None, None, 550,
     None, None, None, URL_SURFACES),

    # ----- Decorative (StrategyWiki "Decoration" page) -----
    # Plants
    ("Decorative", None, "Pot of Roses by Pot-a-Ree", "Pot-a-Ree", None, 120,
     {"environment": 2}, None, None, URL_DECORATION),
    ("Decorative", None, "Mixed Flowers Planter by BowerFlox", "BowerFlox", None, 175,
     {"environment": 1}, None, None, URL_DECORATION),
    ("Decorative", None, "Ring-O-Posies Commercial Planter", None, None, 175,
     {"environment": 3}, None, None, URL_DECORATION),
    # Sculptures
    ("Decorative", None, "The Beckoning Cat from Worldly Stuff Inc.", "Worldly Stuff Inc.", None, 70,
     {"fun": 4, "environment": 1}, None, None, URL_DECORATION),
    ("Decorative", None, "The Prototype X94 “Angsternaut” Robosuit", None, None, 150,
     {"environment": 1}, None, None, URL_DECORATION),
    ("Decorative", None, "Hydrocyanic Cat No. 7", None, None, 165,
     {"environment": 1}, None, None, URL_DECORATION),
    ("Decorative", None, "The Imposing Falcon", None, None, 200,
     {"environment": 2}, None, None, URL_DECORATION),
    ("Decorative", None, "Shapes in Space", None, None, 300,
     {"environment": 3}, None, None, URL_DECORATION),
    ("Decorative", None, "A Cat Haiku by D. Marga", "D. Marga", None, 325,
     {"environment": 3}, None, None, URL_DECORATION),
    ("Decorative", None, "A Dog Haiku by D. Marga", "D. Marga", None, 325,
     {"environment": 3}, None, None, URL_DECORATION),
    ("Decorative", None, "Johnny the Pump", None, None, 325,
     {"environment": 3}, None, None, URL_DECORATION),
    ("Decorative", None, "Elemental Balance", None, None, 375,
     {"environment": 3}, None, None, URL_DECORATION),
    ("Decorative", None, "Aqueduct of the Future!", None, None, 475,
     {"environment": 4}, None, None, URL_DECORATION),
    # Wall Hangings
    ("Decorative", None, "Yummers in My Tummers! Poster", None, None, 40,
     {"environment": 1}, None, None, URL_DECORATION),
    ("Decorative", None, "The House Pets Comic", None, None, 50,
     {"environment": 1}, None, None, URL_DECORATION),
    ("Decorative", None, "King Kricket Klobberin’ Klub", None, None, 75,
     {"environment": 1}, None, None, URL_DECORATION),
    ("Decorative", None, "Scruffles the Quilted Dog", None, None, 100,
     {"environment": 1}, None, None, URL_DECORATION),
    ("Decorative", None, "In Memory of Johnny Gnome", None, None, 120,
     {"environment": 1}, None, None, URL_DECORATION),
    ("Decorative", None, "Kitten vs. Yarn: Season 1 Print", None, None, 130,
     {"environment": 1}, None, None, URL_DECORATION),
    ("Decorative", None, "Stumped Hound – Reprint", None, None, 130,
     {"environment": 1}, None, None, URL_DECORATION),
    ("Decorative", None, "The Stodgy Badger Family Portrait (Male)", None, None, 130,
     {"environment": 1}, None, None, URL_DECORATION),
    ("Decorative", None, "The Stodgy Badger Family Portrait (Female)", None, None, 130,
     {"environment": 1}, None, None, URL_DECORATION),
    ("Decorative", None, "Leash Racque by DeFarge", "DeFarge", None, 145,
     {"environment": 1}, None, None, URL_DECORATION),
    ("Decorative", None, "Sirloin Shuffle Screenshot", None, None, 190,
     {"environment": 2}, None, None, URL_DECORATION),
    ("Decorative", None, "The Perfect Cat", None, None, 245,
     {"environment": 2}, None, None, URL_DECORATION),
    ("Decorative", None, "Spacious Spaces", None, None, 295,
     {"environment": 2}, None, None, URL_DECORATION),
    ("Decorative", None, "Tropico Birds in the Wild", None, None, 325,
     {"environment": 3}, None, None, URL_DECORATION),
    ("Decorative", None, "A Portrait of Fuzzy Babies", None, None, 415,
     {"environment": 3}, None, None, URL_DECORATION),
    ("Decorative", None, "Boronica by d’Lange", "d’Lange", None, 625,
     {"environment": 5}, None, None, URL_DECORATION),
    ("Decorative", None, "Sumo!!! Kite", None, None, 750,
     {"environment": 6}, None, None, URL_DECORATION),
    ("Decorative", None, "Snoozing Enemies Comic", None, None, 950,
     {"environment": 7}, None, None, URL_DECORATION),
    ("Decorative", None, "Nova Jazz by Saturn McGee", "Saturn McGee", None, 2750,
     {"environment": 10}, None, None, URL_DECORATION),
    ("Decorative", None, "Fierce Gargoyle – Home Edition", None, None, 4500,
     {"environment": 10}, None, None, URL_DECORATION),
    # Mirrors
    ("Decorative", None, "Discombobulated Mirrortron from Galactico", "Galactico", None, 525,
     {"environment": 3}, "Charisma", None, URL_DECORATION),
    # Rugs
    ("Decorative", None, "Bone Rug by Bonafide Luxury", "Bonafide Luxury", None, 100,
     None, None, None, URL_DECORATION),
    ("Decorative", None, "Planetoid Explorer Rug", None, None, 200,
     None, None, None, URL_DECORATION),
    ("Decorative", None, "Paws-A-Plenty Rug by Bonafide Luxury", "Bonafide Luxury", None, 360,
     None, None, None, URL_DECORATION),
    ("Decorative", None, "Organically Atomic Rug", None, None, 950,
     None, None, None, URL_DECORATION),
    # Decoration Misc (signs, outdoor decor)
    ("Decorative", None, "EcoPure Park Sign", None, None, 50,
     {"environment": 1}, None, None, URL_DECORATION),
    ("Decorative", None, "Beware of Pet Sign", None, None, 70,
     {"environment": 1}, None, None, URL_DECORATION),
    ("Decorative", None, "Pet Store Sign by Super SignGuys", "Super SignGuys", None, 99,
     {"environment": 1}, None, None, URL_DECORATION),
    ("Decorative", None, "Pet Sculpture Solution", None, None, 100,
     {"environment": 1}, None, None, URL_DECORATION),

    # ----- Lighting -----
    ("Lighting", None, "Neo Lighto by Glucolux", "Glucolux", None, 200,
     {"environment": 3}, None, None, URL_LIGHTING),
    ("Lighting", None, "The Children’s Fusion Lamp by Galactico", "Galactico", None, 220,
     {"environment": 2}, None, None, URL_LIGHTING),
    ("Lighting", None, "Rings of Saturn Light by Galactico", "Galactico", None, 250,
     {"environment": 2}, None, None, URL_LIGHTING),
    ("Lighting", None, "Asteroid Standing Lamp", None, None, 300,
     {"environment": 3}, None, None, URL_LIGHTING),
    ("Lighting", None, "The Photonic Ha’Sphere by Glucolux", "Glucolux", None, 250,
     {"environment": 2}, None, None, URL_LIGHTING),
    ("Lighting", None, "Saturnocity Lighting from Galactico", "Galactico", None, 275,
     {"environment": 3}, None, None, URL_LIGHTING),
    ("Lighting", None, "Asteroid Bowl Lamp", None, None, 300,
     {"environment": 3}, None, None, URL_LIGHTING),
    ("Lighting", None, "Asayake MZ-30: Soothing Sun Device", None, None, 195,
     {"environment": 2}, None, None, URL_LIGHTING),
    ("Lighting", None, "The Luna Torch by Glucolux", "Glucolux", None, 85,
     {"environment": 3}, None, None, URL_LIGHTING),

    # ----- Electronics -----
    ("Electronics", None, "Futur-Vu by Vidioblast", "Vidioblast", None, 800,
     {"fun": 7, "environment": 3}, None, None, URL_ELECTRONICS),
    ("Electronics", None, "Talkatron 9000C by AEC Techtronics", "AEC Techtronics", None, 125,
     None, None, None, URL_ELECTRONICS),
    ("Electronics", None, "Talkatron 9000W by AEC Techtronics", "AEC Techtronics", None, 175,
     None, None, None, URL_ELECTRONICS),
    ("Electronics", None, "Moonshot Thruster Clock", None, None, 230,
     None, None, None, URL_ELECTRONICS),
    ("Electronics", None, "Neukum Systems “Yee Haw” Country Wall Speaker", "Neukum Systems", None, 400,
     {"fun": 2}, None, None, URL_ELECTRONICS),

    # ----- Plumbing -----
    ("Plumbing", None, "Moon Hopper Sink by Atmos Furnishings", "Atmos Furnishings", None, 340,
     {"hygiene": 5}, "Cleaning, Mechanical", None, URL_PLUMBING),

    # ----- Miscellaneous (Pets/Miscellaneous: dressers, party, kids, and non-pet items) -----
    ("Miscellaneous", None, "Andromeda Far Out Dresser", None, None, 485,
     {"environment": 10}, None, None, URL_MISC),
    ("Miscellaneous", None, "Zero-G Dresser", None, None, 500,
     {"environment": 10}, None, None, URL_MISC),
    ("Miscellaneous", None, "SpaceKid Sim’s Atomic Armoire", None, None, 850,
     {"environment": 4}, None, None, URL_MISC),
    ("Miscellaneous", None, "Atomic Clothing Manager by Streamlined Industries", "Streamlined Industries", None, 950,
     {"environment": 5}, None, None, URL_MISC),
    ("Children", None, "Atomotoybot by Galactico", "Galactico", None, 55,
     {"fun": 7}, None, None, URL_MISC),
    ("Miscellaneous", None, "Solo Neutrino by Astro-Tops Design", "Astro-Tops Design", None, 1800,
     {"fun": 3}, None, None, URL_MISC),
    # New non-pet-bowl pet-shop item in Misc:
    ("Miscellaneous", None, "Collar Connection Display", None, None, 1500,
     {"fun": 4, "environment": 6}, None, None, URL_MISC),

    # ----- Other (aspiration reward) -----
    ("Other", None, "Kibble of Life", None,
     "The Kibble of Life can be used to reverse your pet's current age. There is no chance of failure from using this object. Its powers can only be used five times, indicated by the five glowing lights on the bowl. Every time it is used, a green light changes to red, until all five green lights are red. After it has been used five times, its powers can be used no more, but it can still be used as a functioning eating bowl for your Sims' pets.",
     12000, None, None, None, URL_OTHER),
]

inserted = 0
skipped = []
for cat, subcat, name, mfr, desc, cost, motives, skills, colours, url in new_items:
    if name in existing_names:
        skipped.append(name)
        continue
    cur.execute(
      "INSERT INTO items (pack_id, category, subcategory, name, manufacturer, "
      "description, cost_simoleons, motives, skills_increased, num_colours, source_url) "
      "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
      (PACK_ID, cat, subcat, name, mfr, desc, cost,
       json.dumps(motives) if motives else None, skills, colours, url))
    inserted += 1
conn.commit()
total = cur.execute("SELECT COUNT(*) FROM items WHERE pack_id = ?", (PACK_ID,)).fetchone()[0]
conn.close()
print(f"Inserted {inserted} new items, skipped {len(skipped)} dupes. Pack 8 total now: {total}")
if skipped:
    print(f"Skipped (already in DB): {skipped[:10]}")
