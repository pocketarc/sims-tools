import sqlite3, json

DB = '/Users/bruno/Life/sims2.db'
PACK_ID = 8

# Items extracted from The Sims Wiki (Fandom) — Category:Objects in Pets (The Sims 2)
# Each tuple: (category, subcategory, name, manufacturer, description, cost,
#              motives_list_or_None, skills_or_None, num_colours_or_None, source_url)

items = [
    # Pet Beds (Pets-exclusive)
    ('Pet', None, 'Comfy Pet Pillow', None,
     "Floors are hard. Would you sleep on them? Of course not! So how would you expect your beloved pet to sleep on the cold, stiff, dank, uncomfortable, depressing floor with no comfort when you wouldn't yourself? Either lead by example and sleep on the kitchen floor. Or (and its a big or) get them a decent bed. We recommend the Comfy Pet Pillow!",
     160, ['Comfort', 'Energy'], None, None,
     'https://sims.fandom.com/wiki/Pet_bed'),

    ('Pet', None, 'The Basket Experience', None,
     "Born from the simple need for a place for pets to sleep, and named from the undeniably cool love of bands with the name \"experience\" comes... The Basket Experience. It combines woven basket fibres to very excellent they cause one to rock out empathetically, with pillows that embody the cherished indie feel/ Sell outs need not purchase what is sure to be the breakout bet basket of the year.",
     270, ['Comfort', 'Energy'], None, None,
     'https://sims.fandom.com/wiki/Pet_bed'),

    ('Pet', None, 'The Comfy Critter Pallet', None,
     "You'll rest easy knowing that your pet is also resting easy. The Comfy Critter Pallet is specially designed to swaddle your furry friend in a silken chrysalis of comfort. With this cosy spot of luxury, you'll get a Great-Dane-sized comfort at a kitten-size price!",
     375, ['Comfort', 'Energy'], None, None,
     'https://sims.fandom.com/wiki/Pet_bed'),

    ('Pet', None, 'Pet Pillow Fantastic', None,
     "Of course you want the best for your pet, but not quite so much that you're willing to let them sleep in your bed. With this comfortable sleeping space, you and your pet will both be sleeping soundly with separate sleeping arrangements!",
     625, ['Comfort', 'Energy'], None, None,
     'https://sims.fandom.com/wiki/Pet_bed'),

    # Pet Houses
    ('Pet', None, "Pets' Desires House", None,
     "Pets, like children, want so many things in life, many of which you must provide. Always whining! Dogs must be bathed and cats must be served - no matter the species, pets have demands and needs. Easily give them what they want by purchasing the Pets' Desires House. This simple, yet relaxing and affordable bed comforts your pets with minimal effort on your part. What a deal!",
     300, ['Comfort', 'Energy'], None, None,
     'https://sims.fandom.com/wiki/Pet_house'),

    ('Pet', None, 'Average Paws Bedding', None,
     "Never really concerned with being the best, but always a bit above the worst, the crafters behind Average Paws Bedding have always resided comfortably below the bar that has been raised by their competitors. When you buy a product from a company whose mission statement simply says \"eh\", you know your purchase will be inoffensive, functional and just right for your dog or cat.",
     550, ['Comfort', 'Energy'], None, None,
     'https://sims.fandom.com/wiki/Pet_house'),

    ('Pet', None, 'Galactix Animal Home', None,
     "Pets have always been the last to benefit from the wonders of modern technology. The Galactix Animal Home rectifies that slightly by providing a simulated space-aged sleep habitation unit that combines modern comfort with tomorrow's whiz-bang technology. One small step for pet homes, one giant step for furred kind.",
     1500, ['Comfort', 'Energy'], None, None,
     'https://sims.fandom.com/wiki/Pet_house'),

    ('Pet', None, 'Scratchpaw Manor Pet House', None,
     "Domestic trouble got you in the dog house? You wish! The kind of spacious luxury that Scratchpaw Manor provides is for Pets only. Because as everyone knows, every pet's home is its castle.",
     2500, ['Comfort', 'Energy'], None, None,
     'https://sims.fandom.com/wiki/Pet_house'),

    # Pet Toys
    ('Pet', None, 'Kitty Kraze Katnip', None,
     "Do you wish your kitty was just a tad more erratic, comical and exciting? If zany, unpredictable antics are your desire, Kitty Kraze Katnip is the answer! This wonder herb is odorless for humans, but delightfully pungent for your favorite furry friends. Don't wait a second longer to bend your cat's little brain into a fun new shape!",
     35, ['Fun'], None, None,
     'https://sims.fandom.com/wiki/Pet_toy'),

    ('Pet', None, 'The Chewinator by ChompCo', 'ChompCo',
     "Is your dog eating the seating? Biting the lighting? Masticating the fence-and-gating? While the rhyming schemes here at ChompCo are a bit of stretch, you can rest assured there'll be no stretching of our products. At ChompCo, our chew toys are made of patented EverBite polymer, the perfect marriage of advanced plastics and ham. EverBite polymer is guaranteed to resist dents, scuffs and loss of shape. Also, it has ham in it. Dogs love ham.",
     55, ['Fun', 'Chew'], None, None,
     'https://sims.fandom.com/wiki/Pet_toy'),

    ('Pet', None, 'Feline Birdie Stick', None,
     "Cats must sometimes satisfy their basic instincts... like hunting. It's good to encourage healthy sport -- as long as the cats don't consider you \"healthy sport\". The Feline Birdie Stick simulates a \"real\" hunting experience for cats. Every stick comes with an evasive and vocal birdie that's guaranteed to please even the most hyper cat. The Feline Birdie Stick = Better it than you.",
     60, ['Fun'], None, None,
     'https://sims.fandom.com/wiki/Pet_toy'),

    # Scratching Posts
    ('Pet', None, 'Scratch-O-Matic Scratching Post', None,
     "The cat has destroyed your furniture, right? You've got two options: buy a Scratch-O-Matic Scratching Post or watch the adorable fur ball destroy all of your replacement furniture. Piece...by...piece. Seeing as how the last suggestion will doom your home to be a wasteland of dust and scrap, we suggest the Scratch-O-Matic Scratching Post. Economical and stylish, we guarantee the cat won't destroy your furniture... much.",
     100, ['Scratch'], None, 4,
     'https://sims.fandom.com/wiki/Scratching_post'),

    ('Pet', None, 'Los Gatos Condominiums', None,
     "Comfort, security, style -- these are the things that we here at Los Gatos Condominiums provide to our customers. It has been our mission from day one to provide every cat with a fantastic condo of which they can be proud. Aesthetics and economy always take priority, and we think your feline will purr with delight after one night with Los Gatos.",
     450, ['Scratch', 'Comfort', 'Fun'], None, 4,
     'https://sims.fandom.com/wiki/Scratching_post'),

    # Food Bowls
    ('Pet', None, 'Good Value Pet Bowl', None,
     "You prefer value and function over pure aesthetics -- we understand! The adage \"waste not want not\" is more apt than ever before, and though your pets may not understand the sayings of old Sims, they do like to be fed. Good Value Pet Bowl lets your pets eat without the fluff and fanfare that gets in the way of hungry tongues.",
     45, ['Hunger'], None, 3,
     'https://sims.fandom.com/wiki/Food_bowl'),

    ('Pet', None, 'Scientifically Superior Pet Dish', None,
     "Pet owners everywhere wonder how to determine which is the finest pet dish on the market, and a scientific study conducted by our labs has finally put the matters to rest. 8 out of 10 pets surveyed seemed to prefer eating pet food out of our dish to eating pine cones out of our leading competitor's dish. Wonder no more!",
     80, ['Hunger'], None, 8,
     'https://sims.fandom.com/wiki/Food_bowl'),

    ('Pet', None, 'Affluent Animal Dinner Dish', None,
     "Well-heeled pets demand nothing but the best, from their manicured claws to their personal chef. Keep your treasured companion living in style to which it has become accustomed with this classy container.",
     125, ['Hunger'], None, 3,
     'https://sims.fandom.com/wiki/Food_bowl'),

    # Pet Display Cases
    ('Pet', None, 'Cat-Crazy Pet Display', None,
     "Pet display case for selling cats. Pet displays work similarly to those in Unleashed, except that Sims can no longer interact with pets inside the cases. Like in Unleashed, players can customize their pet before purchase. Pet displays can also be used in an owned business; marking the display case for sale allows pets to be sold from it.",
     222, ['Fun', 'Environment'], None, None,
     'https://sims.fandom.com/wiki/Pet_display_case'),

    ('Pet', None, 'Doggonit Pet Display', None,
     "Pet display case for selling dogs. Pet displays work similarly to those in Unleashed, except that Sims can no longer interact with pets inside the cases. Like in Unleashed, players can customize their pet before purchase. Pet displays can also be used in an owned business; marking the display case for sale allows pets to be sold from it.",
     222, ['Fun', 'Environment'], None, None,
     'https://sims.fandom.com/wiki/Pet_display_case'),

    # Litter Box
    ('Pet', None, '"Mentionable" Plastic Litter Box', None,
     "A striking example of what feline toilet facilities are meant to be! Brought to you by the creators of the \"Mentionable Porcelain Toilet, the \"Mentionable\" Plastic Litter Box will be the clear choice of felines everywhere by once again making the unmentionables...mentionable. Streamlined, smooth plastic and vivid colors make this something that every cat owner - and cat - must have!",
     150, ['Bladder'], None, 4,
     'https://sims.fandom.com/wiki/Litter_box'),

    # Aquarium (Pets-exclusive saltwater)
    ('Decorative', None, 'Mr. Maritime', None,
     "Why spend the time, energy and expense to enjoy the beauty of the sea when you can bring it into the home with the \"Mr. Maritime\" saltwater aquarium? Any room is enhanced by the rare beauty of exotic reef fish and corals, and all you have to do is feed them regularly, clean frequently and restock them when the unthinkable happens. You can't do all that with the ocean! Fish guaranteed to live as long as they survive.",
     3000, ['Fun', 'Environment'], None, None,
     'https://sims.fandom.com/wiki/Aquarium'),

    # Rodent cage (womrat)
    ('Pet', None, 'FMCU 3000', None,
     "Womrat cage. The Sims 2: Pets adds womrats. They can be purchased by buying the FMCU 3000 in buy mode, and then using the cage's \"Restock\" option, which can only be done if the cage is empty and clean. Womrats cost §75.",
     250, ['Fun'], None, 3,
     'https://sims.fandom.com/wiki/Rodent'),

    # Bird cage (parrot)
    ('Pet', None, 'Tropico Avian Sanctuary', None,
     "Naturalist Steven Crest discovered a species of brightly colored birds while exploring the jungle. He quickly noticed that the birds were talking! Realizing he could socialize with birds instead of Sims, Crest devised the Tropico Avian Sanctuary and brought them home. Whether you're lonely and need a companion or just wish to add some colorful plumage to your home, Crest's birds are the answer!",
     500, ['Fun'], 'Charisma', None,
     'https://sims.fandom.com/wiki/Bird'),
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
