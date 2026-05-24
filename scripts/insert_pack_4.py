import sqlite3, json

DB = '/Users/bruno/Life/sims2.db'
PACK_ID = 4
SOURCE_URL = 'https://gamefaqs.gamespot.com/pc/936829-the-sims-2-happy-holiday-stuff/faqs/51387'

# The Sims 2: Holiday Party Pack (2005) — items confirmed present in the original 40-item pack.
# Source: GameFAQs guide by warfreak for "The Sims 2: Happy Holiday Stuff" (the 2006 reissue
# of Holiday Party Pack with 20 added Mini Pack items). The guide doesn't distinguish which
# 20 are new in the reissue, so excluded items below are those publicly identified as
# Mini Pack (2006) additions (Chinese/Japanese New Year theme + a few new Christmas pieces).
# Excluded as Mini Pack additions per SimsNetwork & other sources: The Holiday Lumberjack
# Statuette, Huge Tree Extravaganza, Ski Jump Frosty, The Divine Kadomatsu (Japan New Year),
# Festive Krathong (Thai), The Little Frock Tree, Diet Festive Tree, Candles von Winterfest,
# Holiday Hyacinth, A Touch of Autumn Cornucopia, "Che Bell-a", "Holiday in Leukerbad",
# "Santa Skating", Mystery Presents, Funky the Snowman, Holiday Greetings!, Arctic Santa,
# Mr. Sanblovian, Corporal Filbert — these together account for the ~20 Mini Pack items.
# All items below are BUY MODE Decoration / Surfaces / Electronic / Miscellaneous;
# Doors/Windows/Walls/Floors/CAS are excluded per the task brief.

items = [
    # Surfaces - Tables (3)
    ('Surface', 'Table', 'FestiValue "HoliDine" Table Small', None,
     "The holiday dinner table is synonymous with family, friends, and over-stuffed bellies. Don't settle for some card table or cheap Swedish fold-out contraption that will inevitably turn each gathering into a squabbling nightmare. Solid stable families and solid stable tables. Available in small, medium and large sizes too!",
     405, None, None, 7),
    ('Surface', 'Table', 'FestiValue "HoliDine" Table', None,
     "The holiday dinner table is synonymous with family, friends, and over-stuffed bellies. Don't settle for some card table or cheap Swedish fold-out contraption that will inevitably turn each gathering into a squabbling nightmare. Solid stable families and solid stable tables. Available in small, medium and large sizes too!",
     815, {"Environment": 2}, None, 7),
    ('Surface', 'Table', 'FestiValue "HoliDine" Table Large', None,
     "The holiday dinner table is synonymous with family, friends, and over-stuffed bellies. Don't settle for some card table or cheap Swedish fold-out contraption that will inevitably turn each gathering into a squabbling nightmare. Solid stable families and solid stable tables. Available in small, medium and large sizes too!",
     855, {"Environment": 2}, None, 7),

    # Decoration
    ('Decoration', None, 'COPG Garland', None,
     "Holiday cheer comes in all forms, a mother's hug, a visit from loved ones and of course the robotic precision of carefully crafted paper garlands by state of the art CheerO'matic Precision-Garlarama. COPG Garland is made from a paper-like substance that is perfectly safe under several situations (keep out of reach of children) and is guaranteed to provide all the cheer you can handle!",
     8, {"Environment": 1}, None, 6),
    ('Decoration', None, 'Sled Track Wall Lights by XtremeHoliday Sporting', 'XtremeHoliday Sporting',
     'The greatest sled racer in all the world, Gunther Uumberhander, once remarked "I always check the course, water my reindeer, polish my polycarbonate sled blades and drape Sled Track Racing Lights by XtremeHoliday Sporting, on the judge\'s booth before every race. If it\'s extreme, it\'s an XtremeHoliday! Thanks Gunther, the check is in the mail."',
     10, {"Environment": 1}, None, 1),
    ('Decoration', None, 'Sled Track Holiday Wall Lights by XtremeHoliday Sporting', 'XtremeHoliday Sporting',
     'The greatest sled racer in all the world, Gunther Uumberhander, once remarked "I always check the course, water my reindeer, polish my polycarbonate sled blades and drape Sled Track Racing Lights by XtremeHoliday Sporting, on the judge\'s booth before every race. If it\'s extreme, it\'s an XtremeHoliday! Thanks Gunther, the check is in the mail."',
     10, {"Environment": 1}, None, 1),
    ('Decoration', None, 'Sled Track White Lights by XtremeHoliday Sporting', 'XtremeHoliday Sporting',
     'The greatest sled racer in all the world, Gunther Uumberhander, once remarked "I always check the course, water my reindeer, polish my polycarbonate sled blades and drape Sled Track Racing Lights by XtremeHoliday Sporting, on the judge\'s booth before every race. If it\'s extreme, it\'s an XtremeHoliday! Thanks Gunther, the check is in the mail."',
     10, {"Environment": 1}, None, 1),
    ('Decoration', None, 'Holiday Bow', None,
     "The Holiday Bow; simple, elegant, stylish. Keep one in your home.",
     15, {"Environment": 1}, None, 4),
    ('Decoration', None, 'Holiday Wreath', None,
     "This wreath is probably one of the most versatile holiday decorations of all time. Not only is the wreath found on doors, walls and windows, but on flat surfaces as well. The sheer number of uses for the common holiday wreath is staggering. Sadly our wreath is just for looking at. We hope you find joy in our wreaths, no matter what you desire.",
     15, {"Environment": 1}, None, 1),
    ('Decoration', None, 'Sacred Star', None,
     "The five point star carries dynamic archetypal qualities and multiple layers of meaning. In ancient times, the pentacle was revered as a symbol of life - the four elements of earth, air, fire and water, join with spirit to create life. But don't let all that hipple - New Age - crystals - philosophising hamper your purchase! Make up your own meaning and spiritual beliefs with a sacred star today!",
     18, {"Environment": 1}, None, 4),
    ('Decoration', None, 'The "Classic" Wreath', None,
     'The "Classic" Wreath is the perfect decoration for any family. Each wreath is painstakingly pieced together by hand. Every twist of the tiny metal wire about each pine branch was painstakingly crafted by the children of the Tis-the-Season Sweatshop. Finally when the last piece is in place, we carefully shellac every inch of this beautiful wall hanging so that it may last a lifetime. Let our wreath tickle your nose with the fresh fragrance that comes from every spritz of the imitation pine scent (spritz not included). The "Classic" Wreath: a joy for you, a profit for us.',
     20, {"Environment": 6}, None, 4),
    ('Decoration', None, 'Holiday Candle', 'CheerWick',
     'Trees, garlands, packages, bows, ribbons, streamers, lights, bell, plastic yard ornaments ... with such a horde of holiday goodness it can be difficult to remember the little things like a Holiday Candle by CheerWick. Great for centerpiece decorations, bathroom deodorizing or simply lighting your way. The Holiday Candle by CheerWick: "a wick a day is all we ask."',
     23, {"Environment": 1}, None, 6),
    ('Decoration', None, "Ring a'Ding Earthquake Detection System", "Ring a'Ding",
     "The Ring a'Ding Earthquake Detection System has been thoroughly tested to provide near accurate results less than .001% of the time. Don't trust your family's safety to just any ol' EDS, get a Ring a'Ding: it's a name your can trust.",
     30, {"Environment": 2}, None, 2),
    ('Decoration', None, 'Super Stuffer Mantle Warmers', None,
     "Are you tired of high prices you are forced to endure for simple ornaments each holiday season? Are the holidays spent in loneliness and isolation? Cheer up the place with these affordably priced, pre-stuffed faux stockings. Nylon shells resist dust while epoxy strip on underside keeps stockings in place. All the memories and warmth - without the hassle.",
     35, {"Environment": 1}, None, 1),
    ('Decoration', None, "Ring a'Ding Earthquake Detection System Holiday Special!", "Ring a'Ding",
     "The Ring a'Ding Corp, makers of precision Earthquake Detection Systems, now brings you the Ring a'Ding EDS Holiday Special! This special edition EDS is easily placed on most ceilings and is guaranteed to provide you with the same quality earthquake detection found in all of Ring a'Dings products. Don't trust your families safety to just any ol' EDS, get a Ring a'Ding EDS!",
     40, {"Environment": 1}, None, 2),
    ('Decoration', None, 'ValueSpite Funny Bunny', 'ValueSpite',
     "Easter. Christmas. Valentines Day. So many holidays, so many decorations ... so much money! Stop breaking your back and your bank by putting up and taking down holiday decor year round. With ValueSpite generic decorations, all three holidays are rolled into one cutesy all-purpose image. Symbolic references close enough to remind you of your beliefs, without inflicting them on others.",
     40, {"Environment": 1}, None, 1),
    ('Decoration', None, '"Share the Bounty" Nutcracker', None,
     "Who better to crack your nuts than a symbol of tyrannical military power? In the 17th century, nutcrackers were cleverly designed to resemble powerful people like royalty, policemen, and soldiers. These caricatures of rulers were place on holiday tables to perform the lowly task of cracking nuts. The villagers would laugh and laugh as they crammed nuts into the little toy's mouth and thought of how often the fruits of their labour were taken by those in power. These days nutcrackers are widely viewed as a joyous symbol of holiday cheer.",
     45, {"Environment": 1}, None, 4),
    ('Decoration', None, 'Gingerbread House', None,
     'Sugar, almonds, ginger, nutmeg, tiny silver balls that crack your teeth ... its just doesn\'t feel like the holidays without them does it? Yet just a few hundred years ago these spices were unknown to Europeans until Medieval Crusaders brought them back from their "travels." Catholic monks created elaborately craved and spiced "cookie boards" depicting saints at Christmas. Ironically, the modern gingerbread "house" instead of "saint" was invented by the Puritians, who rejected traditional Christmas images.',
     60, {"Environment": 1}, None, 1),
    ('Decoration', None, 'Magic Mistletoe', None,
     "Ah the joy of kissing under the festive Mistletoe ... it makes sense this nutty ritual began as a pagan fertility rite. Ancient druids used to harvest the sacred plant off mystic oaks during the winter solstice to use in animal sacrifices to insure a good harvest. Luckily, the only thing YOU need to sacrifice these days is a few simoleons to enjoy this legendary holiday decoration.",
     80, {"Environment": 1}, None, 1),
    ('Decoration', None, 'Kwanzaa Kinara', None,
     "Kwanzaa is a seven day festival celebrating the African American people, culture, and history. Every evening of Kwanzaa, a family member lights a candle in a special candleholder called a Kinara. Each of the candles represents one of the seven principles of Kwanzaa, and the red, black, and green colours represent the Pan American flag.",
     91, {"Environment": 1}, None, 1),
    ('Decoration', None, 'Chanukah Menorah', None,
     "Chanukah, the Jewish Festival of Lights, celebrates the rededication of the Temple of Jerusalem. It is also a celebration of the miracle of the oil that burned for eight days when there was only enough for one. This miracle is commemorated by lighting a candle on the menorah each night for eight nights, plus one candle called the Shamash, which is used to light the other candles.",
     91, {"Environment": 1}, None, 2),
    ('Decoration', None, '"Poinsettia Gift Pack" from the All Seasons Nursery and Logging Camp', 'All Seasons Nursery and Logging Camp',
     'The All Seasons Nursey and Logging Camp is here to cater to your gift giving needs. Our "Poinsettia Gift Pack" is a beauty to behold and a joy to care for. Our specially crafted gift pack comes with everything you need to get started; one poinsettia, one wrapped pot and dirt! Yes, we now include the dirt. (Sandy Clay Loam included not recommended for Poinsettias)',
     95, {"Environment": 1}, None, 1),
    ('Decoration', None, 'Cat-A-Strophic Luminous Lawn Ornament', 'U.G. Lee Americana Company',
     "Don't be a scaredy-cat this Halloween! Install this inflatable block cat on your lawn and be the cool cat on your block! Your neighbours will be catty with jealously and have a cat fit while you relax and take a catnap. Looks great catty-corner to almost anything. It would be cataclysmic not to have this. So large that even those with cataracts caneasily see it. For outdoor use only, this secures to your lawn with tethers and ground stakes and comes with a heavy-duty fan that really blows. Made by the U.G. Lee Americana Company so you know it will continue to blow for years and years!",
     99, {"Fun": 1, "Environment": 1}, None, 1),
    ('Decoration', None, 'Four Dead Guys Luminous Lawn Ornament', 'U.G. Lee Americana Company',
     "Great grinning green ghosts get grounded grabbed a grimy gourd ... er, cauldron. These cheerful ghosts are really full of hot air, and have made an iron kettle their haunt. Let this ghost inflatable lawn ornament lift your Halloween spirits! For outdoor use only, this secures to your lawn with tethers and ground stakes and comes with a heavy-duty fan that really blows. Made by the U.G. Lee Americana Company so you know it will continue to blow for years and years!",
     99, {"Fun": 1, "Environment": 1}, None, 1),
    ('Decoration', None, 'Jack-O-Hattern Luminous Lawn Ornament', 'U.G. Lee Americana Company',
     'What is cuter than a grinning jack-o-lantern? If you said "a giant jack-o-lantern wearing a large witch\'s hat," then this luminous ornament is for you! This darling addition to your lawn statuary collection can be enjoyed by all your neighbours around the clock - day and night. Not just at Halloween time but year-round, too! For outdoor use only, this secures to your lawn with tethers and ground stakes and comes with a heavy-duty fan that really blows. Made by the U.G. Lee Americana Company so you know it will continue to blow for years and years!',
     99, {"Fun": 1, "Environment": 1}, None, 1),
    ('Decoration', None, '"Downhill Snowmanning"', None,
     'After several attempts, Kilpatrick the "lesser known" Snowman, finally qualified for the Downhill Invitational at Snowplow Fields. His time for the course was just under 8 minutes and 12 seconds, narrowly wedging his way into the finals, just behind Marty the Blue Nosed Reindeer, Alfonso "Uncle Time" Humberdash and the youthful lad with his percussion device. "Downhill Snowmanning" is our tribute to Kilpatricks achievement that day at the DISF. We\'re really sorry about the congratulatory bonfire Kilpatrick, we miss you.',
     130, {"Environment": 1}, None, 1),
    ('Decoration', None, 'Christmas Tree', None,
     "Since Roman times, trees have been decorated with lights to honour the gods of the harvest and light. Northern Europeans later adapted these rituals to fancy, new Eastern religions. Made even more popular in 19th century Germany, some contend the tree is really a throwback to the mythological Norse tree named Yggdrasil.",
     295, {"Environment": 2}, None, 2),
    ('Decoration', None, 'Berge the Proliferating Reindeer', None,
     "Berge the Proliferating Reindeer is a keepsake lawn ornament of your family to enjoy and love. Now you can bring the loved story of Berge to your very own yard! The journey of Berge the Proliferating Reindeer, without whom the reindeer population would surely have dwindled to extinction, is a fanciful tale that all children will be sure to love for years to come. Warm your families' hearts with the tale of Berge as you lounge in front of a cozy fire and keep your children laughing as you recount his wacky adventures.",
     300, {"Environment": 3}, None, 1),
    ('Decoration', None, 'A Portrait of My First Holiday Memory', None,
     '"I watched the people scurrying along with their packages from store to store, each with a cheerful bounce to their stride. I can\'t help but wonder about the tree at the end of the road. How did it get there? Was it happy? And then I saw my mother coming towards me with a giant stuffed llama, and I forgot all about that tree at the end of the road. I learned a lot that day. The holidays are a time for giving, good cheer and giant llamas. I named him Reggie."',
     900, {"Environment": 6}, None, 1),

    # Snowman Construction Set pieces (4)
    ('Decoration', None, 'Snowman Construction Set - Hat', None,
     "Have a ball building your own snowman! Each of the pieces of this versatile set are stackable, and can add up to a snowman or anything else you can imagine. The snowman base and middle sections can be used alone as unique coffee tables, or stacked to reach greater heights. Made out of non-melting snow substitute for indoor or outdoor use year-round.",
     10, None, None, 1),
    ('Decoration', None, 'Snowman Construction Set - Middle', None,
     "Have a ball building your own snowman! Each of the pieces of this versatile set are stackable, and can add up to a snowman or anything else you can imagine. The snowman base and middle sections can be used alone as unique coffee tables, or stacked to reach greater heights. Made out of non-melting snow substitute for indoor or outdoor use year-round.",
     10, None, None, 1),
    ('Decoration', None, 'Snowman Construction Set - Base', None,
     "Have a ball building your own snowman! Each of the pieces of this versatile set are stackable, and can add up to a snowman or anything else you can imagine. The snowman base and middle sections can be used alone as unique coffee tables, or stacked to reach greater heights. Made out of non-melting snow substitute for indoor or outdoor use year-round.",
     10, None, None, 1),
    ('Decoration', None, 'Snowman Construction Set - Head', None,
     "Have a ball building your own snowman! Each of the pieces of this versatile set are stackable, and can add up to a snowman or anything else you can imagine. The snowman base and middle sections can be used alone as unique coffee tables, or stacked to reach greater heights. Made out of non-melting snow substitute for indoor or outdoor use year-round.",
     10, None, None, 1),

    # Miscellaneous (kid toy + fireworks/party items)
    ('Miscellaneous', None, "Li'l Chimera's Plush Bunny-Bear", "Li'l Chimera",
     "This adorably fluffy abomination of modern science updates the classic Teddy Bear with lovingly-hand-stitched snippets of rabbit DNA sewn right into the fabric of the doll. Perfect for tea-parties, playing house, or playing God.",
     49, {"Comfort": 3, "Fun": 10}, None, 1),
    ('Miscellaneous', None, "DinCo's Crackers", "DinCo",
     "Crack! Pop! Bang! DinCo's crackers are a surefire way to blast life into your dying party! DinCo's the makers of fine china and quality explosives, want only the very best for your families entertainment needs. Let DinCo's explode into your lives!",
     50, {"Fun": 5}, None, 1),
    ('Miscellaneous', None, "DinCo's Fountain of Fiery Jubilations", "DinCo",
     "Keep the party popping with DinCo's Fountain of Fiery Jubilations. DinCo's, makers of fine china and quality explosives, provides only the very best to ensure your family minutes of boundless entertainment! Let DinCo's shower your loved ones in fiery brillance. Warning: Do Not Eat",
     75, {"Fun": 5}, None, 1),
    ('Miscellaneous', None, "DinCo's \"Box A' Noise\"", "DinCo",
     'Originally sold for the Jewish Purim Festival as traditional noisemakers, DinCo now offers there "aduio accessories" to the general public for all holidays. Try making an enjoying rattle during Christmas Eve dinner. Or how about some noise during Easter or Ramadan prayers? You can even spin and rattle these things at a funeral or wake to spice things up. Literally endless fun in a box, for a low, low price.',
     99, {"Fun": 1}, None, 1),
    ('Miscellaneous', None, "DinCo's \"Box O Blasts\"", "DinCo",
     "Pop pop popper poppin' pops! DinCo makes your party tops! Pop one and two and three and four! Pop just once and pop some more! Pop pop popper poppin' pops! A DinCo party never stops!!!",
     150, {"Fun": 2}, None, 1),
    ('Miscellaneous', None, "DinCo's \"Sparks N' Stuff\"", "DinCo",
     "New from DinCo! Sparks N' Stuff holiday sparkers! Just light one up and presto - instant sparkles! AMAZING! Kids love to experiment with danger! Moms love 'em because they keep kids out of the kitchen! Dads will enjoy the schadenfreude of toasted adolescent fingers fumbling with underserved, obligatory, high-tech gifts. Perfect for the entire family!",
     199, {"Fun": 3}, None, 1),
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
