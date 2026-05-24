import sqlite3, json

DB = '/Users/bruno/Life/sims2.db'
PACK_ID = 7
SOURCE_URL = 'https://gamefaqs.gamespot.com/pc/934500-the-sims-2-glamour-life-stuff/faqs/49255'

items = [
    # [2] Comfort
    ('Comfort', None, 'Banquet Chair by Well Bred and Co.', 'Well Bred and Co.',
     "The Counterpart to the Banquet of Six dining table, the Banquet Chair combines comfort, elegance and just enough stiffness to ensure the proper posture for an exquisitely prepared meal. Rare delicacies taste far better when your delightful backside is perched upon the Banquet Chair. Truly, luxury does come atop three legs.",
     1200, {"Comfort": 7, "Environment": 2}, None, 5),
    ('Comfort', None, 'Prospreous Perch Sofa by Well Bred and Co.', 'Well Bred and Co.',
     "Finally, a sofa that will make even a Landgrabb smile! Well Bred and Co. takes quality, \"normal people\" furniture and gives it their branding to turn it into \"rich people\" furniture, which has made them the perennial choice with \"those who care\". Acquire the Prosperous Perch Sofa to turn your living room into the gathering place for wealthy neighborhood posteriors.",
     490, {"Comfort": 9, "Energy": 2, "Environment": 2}, None, 5),
    ('Comfort', None, "A Luxurious Night's Sleep", None,
     "Few mattresses and bed frames are built to support your commanding presence and stature. It's simply not fair being a Sim of wealth in this day and age! Thankfully, A Luxurious Night's Sleep has been created to relieve your aching buttocks, back and dreams. A bit of coin goes a long way, because a better bed cannot be found!",
     3200, {"Comfort": 8, "Energy": 7, "Environment": 6}, None, 7),

    # [3] Decoration
    ('Decoration', None, 'Convex Stoneware by Simporters Inc.', 'Simporters Inc.',
     "The point at which elegance meets simplicity is apparently a curved one. A convex slope, to be exact. Convex Stoneware by Simporters Inc. is no mere bowl -- it is luxury defined. It is a quality import item that one should not taint with actual use -- leave it empty! Simply place it! Gaze upon it. Enjoy its smooth perfection.",
     375, {"Environment": 3}, None, 6),
    ('Decoration', None, 'Odd Reflection of Grace', None,
     "Life is full of oddities, the best of which can be found in art. These delightful pieces, like the Odd Reflection of Grace, enliven your living space and make you look sophisticated at the same time. Just examine the name -- it's odd, yet prestigious and positively snooty. Fantastic! The Odd Reflection of Grace: Bending minds everywhere towards the fashionable.",
     525, {"Environment": 4}, None, 5),
    ('Decoration', None, 'Fountain of Opulence', None,
     "Your pool of classical outdoor decorations has dried up and the rumors are star[t]ing to trickle in. The neighbors are saying you no long exhibit the style and good taste you once did. It's time to write the check, with the Fountain of Opulence inscribed under memo. One fountain can slience the rumors and reverse the flow of prestige in your direction.",
     1000, {"Environment": 7}, None, 6),
    ('Decoration', None, 'The Ideal Sim by Van Mel', 'Van Mel',
     "The Ideal Sim by Van Mel proves that not all Sims were created equally. Inviting this stone companion into your home is also an invitation to good taste and style -- a clear indication to all that you both appreciate good art and ideal Sim form. Study the wonder of the Sim form and broaden your artistic horizons!",
     2300, {"Environment": 10}, None, 3),
    ('Decoration', None, 'Morphic to the Maxx', None,
     "Unprecedented in physical size and massive influence on the art community, Morphic to the Maxx is a revolution for your home decor. Well worth every Simoleon, only the most sophisticated and elite dare to obtain Morphic to the Maxx. It's a sign of dedication to good taste and a new lifestyle. It's to the maxx, because one \"X\" just isn't enough.",
     3000, {"Environment": 10}, None, 4),
    ('Decoration', None, 'Head on Marble', None,
     "Venture back in time to a period when architraves lined the tops of buildings and large decoy horses filled with Greeks were considered a bad thing. Lost at architrave? Worry not, for the Head on Marble is a simple concept to grasp. Elegant and beautiful, this sculpture hearkens back to \"simpler\" times.",
     4200, {"Environment": 10}, None, 3),
    ('Decoration', None, 'Lifestyle of the Pharaoh Picutre', None,
     "Pyramid lover? Fascinated by wealth, cruelty and oppression? Can't get enough of sand? We love to encourage all your eccentricities, and there's no better way to appreciate the past than the Lifestyle of the Pharaoh Picture. It's a reminder of glorious times gone by and perhaps a glimmer of your own impending greatness!",
     750, {"Environment": 6}, None, 1),
    ('Decoration', None, '"The Etched Life" by Anonymous', 'Anonymous',
     "This stark composition of hard lines and cold materials reminds the viewer of a harsher time when life wasn't about leather sofas and silk pajamas. This sculpture should serve as a constant reminder that life won't ever be as good as it is right now.",
     1200, {"Environment": 8}, None, 4),
    ('Decoration', None, 'Erratic Glass by Van Mel', 'Van Mel',
     "The art world is abuzz with Van Mel! Erratic Glass is the scultpure designed for those who tire of simplistic, patterned glass sculptures. After years of experimentation and a handful of financial backers, Van Mel has finally achieved the break-through in home decor society needs!",
     2100, {"Environment": 10}, None, 4),
    ('Decoration', None, '"Untitled" by Len Bledgemann', 'Len Bledgemann',
     "After a disenchanting tenure in the foodservice industry, Bledgemann emerged as one of the art scene's most intriguing self-taught artists. His series of pop-art imaged is renowned for criticizing modern culture subtly, yet scathingly.",
     2700, {"Environment": 10}, None, 1),
    ('Decoration', None, 'A Sim Noir Paint', None,
     "It was cold. Rain was falling, the water running down the street like loose words in a bad novel. \"I just don't know, doll face,\" he said. She knew he would never know and a simple tear formed at her eye's corner. Guilt pulled his heart strings like a bad guitarist, and he knew it was over.",
     3000, {"Environment": 10}, None, 6),
    ('Decoration', None, '"The Muse" by Stella Livorno', 'Stella Livorno',
     "Long rumored to be the secret lover of Malcolm Landgrabb I, Stella Livorna is considered by many to be the driving force of the New Expressionism movement. Though this work is one of her earliest, her distinctive style is already evident.",
     3200, {"Environment": 10}, None, 1),
    ('Decoration', None, '"Abstrusionism" by Gordon Flatcher', 'Gordon Flatcher',
     "Is it possible for an abstract image to be so good it's bad, or so bad that it's good? Is it possible to price a bad painting so expensively that even the uneducated observer will be convinced of its quality? This piece explores these questions in depth.",
     5000, {"Environment": 10}, None, 1),
    ('Decoration', None, 'Fancy Sycopahcy Mirror', None,
     "Oh my. You're looking spectacular today! There's a light in your eyes, a glow about your skin and a bounce in your step. You've got a certain I-don't-know-what that's sure to drive the guys and/or girls wild with desire. This is your big day, tiger. Go get 'em.",
     1400, {"Environment": 7}, "Charisma", 4),
    ('Decoration', None, 'Weirdness is the Art Rug', None,
     "Weirdness is the Art Rug that defies logic, geometry and common sense and has shocked the worldwide community thrice over. No explanation will suffice, therefore, none shall be forthcoming. This is creativity, expression and love. This is the art!",
     700, None, None, 5),
    ('Decoration', None, 'Labyrinth Rug', None,
     "The Labyrinth Rug distracts passers by with its intricate patterns. Its paths don't lead to anywhere in particular, which leads to questions: What makes you so stylish? Why did you pay so much? Why haven't you bought it yet? We don't have the answers, but we do have the rug. Can you say the same?",
     900, None, None, 5),
    ('Decoration', None, 'Rug de Exuberance', None,
     "Your feet deserve a better surface than the floor, much like your palette deserves better wine than that from a box. The Rug de Exuberance is a hand-crafted piece of euphoric delight for your feet, as well as a delight to gaze upon. Such quality such ... exuberance, must simple be experience by those who love imported goods.",
     1100, None, None, 4),

    # [4] Electronics
    ('Electronics', None, 'Pampered Sounds Stereo', None,
     "Massage sore eyes and ears alike with this dapper addition to your collection of home electronics. The Pampered Sounds Stereo ensures complete satification and aural delights with its patented Snoots Sound Wave Technology. Anyone below the upper crust of society should simply keep browsing, because this is, without a doubt, the finest sound system available to the affluent masses",
     3000, {"Fun": 10, "Environment": 4}, "Body", 5),

    # [5] Lighting
    ('Lighting', None, 'Shimmering Light of Elegance', None,
     "As your return from an evening dancing at a fantastically glamorous ball, you realize that only a light of equal radiance, style and lavishness will satify your weary eyes. Let the Shimmering Light of Elegance gracefully light your path. Keep this evening, or any evening really, alive and vivid before your eyes. The golden glow is money well spent!",
     320, {"Environment": 2}, None, 4),
    ('Lighting', None, 'Ribbons Aplenty Lamp by Safestyle Inc', 'Safestyle Inc',
     "It's not uncommon for the most wealthy and successful Sims to develop paranoid tendencies. Are \"they\" coming to get you? Is your spouse cheating with the handyman? The last thing you need on your mind is a lighting fixture with lots of dangerous corners. Bask in its warm glow while simultaneously basking in safety.",
     475, {"Environment": 3}, None, 5),
    ('Lighting', None, 'R.O.I. Lighting', None,
     "Your current lighting fails to impress, because you simply didn't pay enough. These days, true luxury, like R.O.I. Lighting, must be purchased for a premium. Steep, you say? Pull out your spreadsheet, because a simple analysis will prove that the high-quality glow and stylish light casing are more than ample returns on your investment. R.O.I. Lighting: The investment 4 out of 5 accountants approve [of]!",
     500, {"Environment": 3}, None, 2),

    # [6] Tables
    ('Tables', None, 'Banquet of Six by Well Bred and Co.', 'Well Bred and Co.',
     "A family supported by such ample holdings should savor every meal time. Delicacies should be enjoyed in between pompous mutterings of \"could you please pass the salt,\" and this is just the dining table for well-to-do consumers of haute cuisine. The Banquet of Six - designed for elitists with money.",
     1050, {"Environment": 2}, None, 5),
    ('Tables', None, 'the Good Butler End Table', None,
     "Wealthy families cannot easily afford a permanent butler these days. Fret not, for your new right hand (or left, if you choose to place it so) is merely a purchase away. The Good Butler is the perfect surface upon which to place bills, a flower vase -- whatever you'd normally hand a butler. Good Butler: Classic adaptation for modern times.",
     375, None, None, 4),
    ('Tables', None, 'Coffee for Four by Well Bred and Co.', 'Well Bred and Co.',
     "Leave the dining room and head to the living room for some post-banquet coffee and desserts. The Coffee for Four, much like its dining table cousin, is designed exclusively with the social elite - the creme de la creme -- in mind. Make no mistake -- only those with the credentials and pedigree deserve the Coffee for Four.",
     350, None, None, 2),
    ('Tables', None, 'Bureaucratic Bureau by Well Bred and Co.', 'Well Bred and Co.',
     "Difficult decisions must be made, important papers signed and the cogs of the machine kept spinning. Well Bred and Co. sought to design the perfect work space for such actions. After years of back-room dealings and design reviews drifting through the \"proper channels\", the Bureaucratic Bureau emerged. It's a sign of wealth and power -- take your seat and get to work!",
     1300, {"Environment": 4}, None, 5),

    # [7] Misc
    ('Misc', None, 'First Class Shelves by Well Bred and Co.', 'Well Bred and Co.',
     "A stellar book can be a rousing adventure tightly nestled within the fibers of paper and ink. First Class Shelves are a guarantee that your journey is one of luxury and leisure. Leave the heavy lifting, bore, toil and trouble to the porters and concierge -- for your literary delights, it's First Class all the way.",
     900, {"Fun": 1, "Environment": 2}, "Mechanical, Cooking, Cleaning", 2),
    ('Misc', None, 'High-Class Dresser by Well Bred and Co.', 'Well Bred and Co.',
     "It is simply not enough to dress stylishly. Indeed, one must also store their clothing in a suitable dresser -- one that indicates your estate's more-than-adequate assets. The High-Class Dresser is a cost worth incurring -- an investment in stature. Improve your furnishings, your wardrobe, your lifestyle ... today!",
     520, {"Environment": 2}, None, 4),
    ('Misc', None, 'Affluent Armoire by Well Bred and Co.', 'Well Bred and Co.',
     "It is simply not enough to dress stylishly. Indeed, one must also store their clothing in a suitable dresser -- one that indicates your estate's more-than-adequate assets. The High-Class Dresser is a cost worth incurring -- an investment in stature. Improve your furnishings, your wardrobe, your lifestyle ... today!",
     925, {"Environment": 3}, None, 4),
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
