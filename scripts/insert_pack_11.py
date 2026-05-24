import sqlite3, json

DB = '/Users/bruno/Life/sims2.db'
PACK_ID = 11
SOURCE_URL = 'https://sims.fandom.com/wiki/List_of_buy_mode_objects_in_The_Sims_2:_Celebration!_Stuff'

# (category, subcategory, name, manufacturer, description, cost, motives, skills, num_colours)
items = [
    # Appliances
    ('Appliances', None, 'The Hob-O-Chan 3000 grill', None,
     "Guess who's coming to a cookout near you? That's right, a little flavor enhancer called The Hob-O-Chan 3000! You'll be the envy of all the dad's on your block when you fire up this little 3000 BTU advancement in modern grilling technology. It may be wooden on the outside but inside this seemingly quaint exterior has the technology to taste everything that it comes into contact with, incinerating anything it deems unworthy for consumption, guaranteeing perfection every time. That's why you'll be saying \"I need a Hob-O-Chan!\"",
     1500, None, None, None),

    # Comfort
    ('Comfort', None, 'Bowdacious Dining Chair', None,
     "The Bowdacious Dining Chair is your tushy's best friend. Padded and draped in the most luxurious of fabrics, you are sure to be comfy and cozy while dining. Your overwhelming sense of comfort will also help to forget even the worst of toasts and speeches.",
     205, None, None, None),
    ('Comfort', None, 'Festive Foldy Chairs', 'Hey Hey Part-ay Inc.',
     "Nothing says partytime like a set of folding chairs! Here at Hey Hey Part-ay Inc., you're sure to find the right folding chairs that suit the needs of your special occasion.",
     90, None, None, None),
    ('Comfort', None, 'Floral Foldy Chairs', 'Hey Hey Part-ay inc.',
     "Nothing says partytime like a set of folding chairs! Here at Hey Hey Part-ay inc., you're sure to find a variety of folding chairs that suit the needs of your special occasion.",
     120, None, None, None),
    ('Comfort', None, 'Thrones of Passion', None,
     "Beautiful thrones to be used Queen Merry and King Fernando were the most affectionate couple to rule Equatoria. Deep believers in love, they embraced each of their three daughter's marriages. Commissioning two beau on their wedding days, the chairs were passed on through the family even to this very day. Keep the tradition alive with the Thrones of Passion as part of your event.",
     290, None, None, None),

    # Deco
    ('Deco', None, 'Bridesmaid No More Bouquet', None,
     "Show off your new bride-dom with this fantastic bouquet. Rejoice in finding that perfect mate. You're the bridesmaid? Not to worry, this too could be yours. All it takes is a couple of Simoleons... or someone willing to marry you.",
     50, None, None, None),
    ('Deco', None, 'Cameo Vase', None,
     "Excavated off the coast of St. Violine in 1942, archaeologist Harriet Penjalou pieced together 20 of these fine cameo vases and manufactured them for mass consumption. Although you know yours is a copy, Cousin Peggy and Aunt Harriet don't...",
     425, None, None, None),
    ('Deco', None, "The Deplorably Adorable Sweetheart's Figurine", None,
     "Cuter than anything you've ever encountered, the The Deplorably Adorable Sweetheart's Figurine will bring you minutes of happiness. Made from the finest of porcelain, it might make any other purchase seem less than adequate... or at least not as cute.",
     290, None, None, None),
    ('Deco', None, 'Harmonious Center Piece', None,
     "Simple, vibrant, and fun - everything that embodies a perfect party is all right here in this fantastic Harmonious Center Piece! Unlike the use of more elaborate arrangements, guests views will not be obstructed and good conversations will thrive.",
     59, None, None, None),
    ('Deco', None, 'Party Banner', None,
     "Nothing spells p-a-r-t-y like a b-a-n-n-e-r! Celebrate the good times with a festive wall hanging that lets everybody know it's time to hang loose.",
     99, None, None, None),
    ('Deco', None, 'Shades of Celebration', None,
     "Outdoor parties can be a whole lot of fun, but there are certain factors, like the weather, that you just can't plan for. When the sun is out and it's just too hot, keep your crabby guests happy with the Shades of Celebration party umbrella.",
     399, None, None, None),
    ('Deco', None, 'The Camino Real', None,
     "This artificial rose path is cleverly crafted from a blend of recycled flower petals, so you can walk the footsteps of royalty without all the guilt. It's easier on the pocket book too.",
     300, None, None, None),
    ('Deco', None, 'The "Che Bell-a"', None,
     "Ding dong! These melodious bells announce the beginning of a life of love, friendship, romance... And possibly monotony, boredom, arguments, estrangement, and snoring.",
     45, None, None, None),
    ('Deco', None, 'The Fiorella', None,
     "Outdo Cousin Peggy's wedding with The Fiorella centerpiece! Hand-picked from the far-off lands of Maibackiard, each stem is picked, washed, and dipped in sugar to make each j sweeter. each jealous moment just a little.",
     70, None, None, None),
    ('Deco', None, 'The Petalstal', None,
     "Immortalized in a plastic and cotton-poly blend and scented with the essence of morning dew, this graceful bouquet of flowers will be lovely forever. Mounted atop a classic pedestal makes for a timeless piece.",
     159, None, None, None),
    ('Deco', None, 'The Signature Piece by Garage Filler Inc.', 'Garage Filler Inc.',
     "A wedding is more meaningful when friends and relatives are present to share in the union. This commemorative piece includes the signatures of all your beloved guests, good for years of reminiscing - or at least until you put this in storage.",
     160, None, None, None),
    ('Deco', None, 'The Unity Swag', 'I Do Designs',
     "The Unity Swag by I Do Designs is perfect for framing doors and adorning walls. Made of silk and real gold, this is one party favor you won't want guests taking home.",
     25, None, None, None),

    # Lighting
    ('Lighting', None, 'The Eye of the Party Hurricane Lamp', 'Elemental Lighting',
     "Outdoor parties can be a whole lot of fun, but there are certain factors, like the weather, that you just can't plan for. Imagine a windy evening: the musicians' sheet music is flying off the stands, the guests' napkins are blowing away and Uncle Joe's comb over just won't stay put. We here at Elemental Lighting may not be able to keep that comb over down, but we can at least keep the candles it with our patented protective candle encasing. When so much else can go wrong, don't let the lights go down on your party!",
     50, None, None, None),
    ('Lighting', None, 'Jupiter over Miami Party Orbs', None,
     "Lighting can set the mood of any party, Just like the glow of the setting Sun, The Jupiter over Miami Party Orbs exude warmth and rich color. Use these orbs for your occasion and your guests will agree that the party was out of this world.",
     80, None, None, None),
    ('Lighting', None, 'Neon Wedding Tack', None,
     "Nothing says class like the Neon Wedding Tack. Hung above the jello and macaroni buffet, it will be the perfect touch to your once-in-a-lifetime affair.",
     150, None, None, None),
    ('Lighting', None, 'The Twinkly Tea Light Set', None,
     "Made from wrought iron, glass tulips, wax, and fairy dust, The Twinkly Tea Light Set beautifully illuminates the night air. Placed on every table, even the ugliest of Sims will seem alluring, which is great for picture time.",
     75, None, None, None),

    # Misc
    ('Misc', None, 'A Lot of Hot Air', None,
     "Have a ton of fun all while dabbling in a bit of science! Because our balloons are filled with a lighter gas, helium, they will float effortlessly, unlike those boring air-filled balloons. Not only that but by including helium-filled balloons in your venue you'll be adding just a touch of nobility.",
     225, None, None, None),
    ('Misc', None, 'Bottomless Pit Buffet by Horizon-al Events', 'Horizon-al Events',
     "College athletes have thrived on products such as the Bottomless Pit Buffet for eons in order satisfy their speedy metabolisms. By including Bottomless Pit Buffet at your next party, you will surely feel like part of the team. Speedy metabolism not included.",
     300, None, None, None),
    ('Misc', None, 'Classic Petalberry Cake', 'Corazon Creations',
     "Morsels of happiness and love have been baked into every inch of this Petalberry-flavored pastry. Twenty years from now we here at Corazon Creations want you to remember the wonderful day that you shared with the love of your life and not how much better it would have been if you only chose another bakery. Corazon Creations; only the finest ingredients for the finest moments in life.",
     400, None, None, None),
    ('Misc', None, 'Color Clusters of Fun', None,
     "Colorful! Clusterful! Funderful! Sprinkled around the party venue, a smorgasbord of floating circles is sure to ensue!",
     45, None, None, None),
    ('Misc', None, 'Decadent Biddlebop Cake', 'Corazon Creations',
     "Morsels of happiness and love have been baked into every inch of this Orange Biddlebop-Flavored pastry. Twenty years from now we here at Corazon Creations want you to remember the wonderful day that you shared with the love of your life and not how much better it would have been if you only chose another bakery. Corazon Creations; only the finest ingredients for the finest moments in life.",
     400, None, None, None),
    ('Misc', None, 'Elegant Violepan Cake', 'Corazon Creations',
     "Morsels of happiness and have been baked into every inch of this Elegant Violepari-flavored pastry. Twenty years from now we here at Corazon Creations want you to remember the wonderful day that you shared with the love of your life and not how much better it would have been if you only chose another bakery. Corazon Creations; only the finest ingredients for the finest moments in life.",
     400, None, None, None),
    ('Misc', None, '"I Showed Up" Arch', None,
     "Once you reach this doorway to parternship and unity there's no turning back. Tell your significant other that you're in it for the long haul by using the \"I Showed Up\" Arch in your wedding decor.",
     900, None, None, None),
    ('Misc', None, 'Party Hardy Open Bar', None,
     "Life is fantastic when there is a cause to celebrate! We hope that you will choose our Party Hardy Open Bar to raise your party to the next level of fantastic!",
     1400, None, None, None),
    ('Misc', None, 'Sophisticated Sweet Reed Cake', 'Corazon Creations',
     "Morsels of happiness and love have been baked into every inch of this Sweet Reed-flavored pastry. Twenty years from now we here at Corazon Creations want you to remember the wonderful day that you shared with the love of your life and not how much better it would have been if you only chose another bakery. Corazon Creations; only the finest ingredients for the finest moments in life.",
     400, None, None, None),
    ('Misc', None, 'The Buttery CulinaryCounter (Age++)', None,
     "Your birthday, as a child, is the one day you look forward to more than any other, but as you age it acts as a reminder of just how old you really are. If it's not your friends heckling and teasing, it's that cake with one more candle squeeeeeeezed onto that little surface each year. The way we figure, if a cake is going to make you feel bad for being a year older, at least it will taste fantastic!",
     30, None, None, None),
    ('Misc', None, 'The Limey CulinaryCounter (Age++)', None,
     "Your birthday, as a child, is the one day you look forward to more than any other, but as you age it acts as a reminder of just how old you really are. If it's not your friends heckling and teasing, it's that cake with one more candle squeeeeeeezed onto that little surface each year. The way we figure, if a cake is going to make you feel bad for being a year older, at least it will taste fantastic!",
     30, None, None, None),
    ('Misc', None, 'The Purpley CulinaryCounter (Age++)', None,
     "Your birthday, as a child, is the one day you look forward to more than any other, but as you age it acts as a reminder of just how old you really are. If it's not your friends heckling and teasing, it's that cake with one more candle squeeeeeeezed onto that little surface each year. The way we figure, if a cake is going to make you feel bad for being a year older, at least it will taste fantastic!",
     30, None, None, None),

    # Surfaces
    ('Surfaces', None, 'Larger than Life Party Table', None,
     "The Larger than Life Party table is lively and charming, yet underneath its stain-resistant covering is a pine and concrete composite tested to hold up to twenty tons of fun.",
     390, None, None, None),
    ('Surfaces', None, 'The Roundabout', None,
     "Throughout history, circular tables have been known to bring about unity, promote discussion, and demonstrate the equality of each individual seated around the perimeter... Ok, so the less important tables are furthest away from the host... but at least The Roundabout can still promote quality discussion.",
     200, None, None, None),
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
         json.dumps(motives) if motives else None, skills, colours, SOURCE_URL),
    )
conn.commit()
n = cur.execute("SELECT count(*) FROM items WHERE pack_id = ?", (PACK_ID,)).fetchone()[0]
conn.close()
print(f"Inserted {len(items)}, pack {PACK_ID} total: {n}")
