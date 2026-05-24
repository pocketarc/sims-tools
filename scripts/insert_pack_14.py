"""Insert The Sims 2: Teen Style Stuff buy mode items into sims2.db (pack_id=14).

Sources:
- Fandom List of buy mode objects (canonical names, descriptions, prices, category headings):
  https://sims.fandom.com/wiki/List_of_buy_mode_objects_in_The_Sims_2:_Teen_Style_Stuff
- GameFAQs PurpleNightOwl Object List (motives/skills, variation counts, occasional price corrections):
  https://gamefaqs.gamespot.com/pc/943039-the-sims-2-teen-style-stuff/faqs/79423/...

Where Fandom and GameFAQs disagree on price, we use GameFAQs (the in-game-catalog guide).
Descriptions are quoted verbatim from Fandom (cleaner) with light cleanup of obvious OCR
artefacts where they appeared on the Fandom page (e.g. "In a In a pile!" -> "In a pile!").
"""
import sqlite3
import json

DB = '/Users/bruno/Life/sims2.db'
PACK_ID = 14
SOURCE_FANDOM = 'https://sims.fandom.com/wiki/List_of_buy_mode_objects_in_The_Sims_2:_Teen_Style_Stuff'

# (category, subcategory, name, manufacturer, description, cost, motives, skills, colours, url)
items = [
    # --- COMFORT ---
    ('Comfort', 'Dining Chairs', 'Roll On', 'Fun in the Sun',
     "Chairs with wheels have been much maligned, but the Roll On changes all that. With a sturdy base and a fun plastic bucket that comes in several different colors, you can roll this chair to and fro all day long. And you can do it while sitting down.",
     195, {'Comfort': 3}, None, 4, SOURCE_FANDOM),
    ('Comfort', 'Dining Chairs', 'Ahead of the Table', 'It Creations',
     "When the elite dine, they certainly don't do it on folding plastic chairs or ordinary wooden ones. Why should you? Ahead of the Table is a chair that demands respect to both itself and the person seated in it. Comfy upholstering and classy design merge to make this chair a must-have for any rising star.",
     295, {'Comfort': 3}, None, 4, SOURCE_FANDOM),
    ('Comfort', 'Dining Chairs', 'Seat of High-Backed Terror', 'Darkness',
     "One need only glance at thrones around the world to realize that a chair requires a high back in order to be taken seriously. Taking this maxim and adding comfort to the equation, the Seat of High-Backed Terror provides lush padding for long sitting times without discomfort. A high back provides the rest.",
     395, {'Comfort': 5}, None, 4, SOURCE_FANDOM),
    ('Comfort', 'Living Chairs', 'Fluffy Rocker', 'Fun in the Sun',
     "A new age demands a new living room chair. The Fluffy Rocker heralds the coming of a new dawn when chairs are no longer constrained to their wooden roots. With a stylish plastic base and an ergonomic seat, this rocker won't leave you hurting.",
     395, {'Comfort': 6}, None, 4, SOURCE_FANDOM),
    ('Comfort', 'Beds', 'Simple Single', 'Fun in the Sun',
     "Sometimes a simple bed is the best. Being distracted by the bright colors and unnecessary additions to a bed can make relaxing, daydreaming, or sleeping harder work than they already are. The Simple Single manages to capture the fun of a swim in the ocean and distill it down to a simple bed frame with built-in box spring.",
     550, {'Comfort': 3, 'Energy': 3}, None, 4, SOURCE_FANDOM),
    ('Comfort', 'Beds', 'Fit for Royalty', 'It Creations',
     "Being an actual member of a royal family is such a pain. Being born to the right people at the right time, being resigned to a life of public service, being married off early. Who needs it? With the Fit for Royalty bed from It Creations, you can experience a calm night's sleep as the ruler of your own private domain.",
     650, {'Comfort': 3, 'Energy': 3, 'Environment': 1}, None, 4, SOURCE_FANDOM),
    ('Comfort', 'Beds', 'Side by Side', 'Darkness',
     "Bed headboards are like spoilers on cars: hardly necessary but there to make a statement. The Side by Side dominates other beds with its large, padded headboard. Relaxing on such a bed is easy; mastering it can take an entire lifetime.",
     1499, {'Comfort': 4, 'Energy': 4, 'Environment': 3}, None, 4, SOURCE_FANDOM),

    # --- DECORATIVE ---
    ('Decorative', 'Wall Hangings', 'Hollywood Print', None,
     "There's no better way to show your affection for your favorite film than hanging an authorized limited edition print of the official movie poster. With accurate 5-color printing technology and glossy finish, these posters are long-lasting and lovable.",
     49, {'Environment': 1}, None, 3, SOURCE_FANDOM),
    ('Decorative', 'Wall Hangings', 'The It Poster', None,
     "You may never be rich enough to buy that third summer home or famous enough to have throngs of autograph-seeking fans, but you can almost certainly afford a poster of someone who has achieved such fame and prosperity.",
     63, {'Environment': 1}, None, 4, SOURCE_FANDOM),
    ('Decorative', 'Wall Hangings', 'Cork It Over Memory Board', None,
     "No longer will you have to submit to an untidy desk full of brilliant creations. With the Cork It Over Memory Board, there's plenty of room to stick a tack in your best artwork, various chore reminders, and pictures of your friends and enemies.",
     95, {'Environment': 1}, None, 4, SOURCE_FANDOM),
    ('Decorative', 'Wall Hangings', 'Anthony Roc Board Hanger', 'Fun in the Sun',
     "Old skateboards never die. They just get turned into pieces of furniture. Fun in the Sun has taken skateboards and moved them from the pavement to the home. You can now hang your coat and hat on a former piece of asphalt-shredding, rail-grinding hardware.",
     105, {'Environment': 1}, None, 4, SOURCE_FANDOM),
    ('Decorative', 'Wall Hangings', 'Princess Collection Coat Rack', 'It Creations',
     "Hang your coat and accessories upon a rack worthy of them. The Princess Collection Coat Rack not only comes with enough knobbed pegs for all of your nearest and dearest items, it also comes with a limited edition doll from the Around the World Princess set to fill out your collection.",
     125, {'Environment': 1}, None, 4, SOURCE_FANDOM),
    ('Decorative', 'Wall Hangings', 'Create-a-Collage Poster Set', None,
     "Why put one poster on your wall when you can put a pre-planned well-coordinated collection of posters on your wall? With Create-a-Collage, you can choose an entire wall spread that fits your personality, room, and moods. Perfect poster sets from Create-a-Collage; design with you in mind.",
     133, {'Environment': 1}, None, 3, SOURCE_FANDOM),
    ('Decorative', 'Wall Hangings', 'Surfer Racka', 'Fun in the Sun',
     "Storing your surfboard in your garage can damage the board and can be hard when you don't have a garage. With the Surfer Racka, your stored surfboard suddenly turns into a wall decoration as well. With it looking so cool on the wall, you may never take it down again to actually, well, surf.",
     525, {'Environment': 5}, None, 4, SOURCE_FANDOM),
    ('Decorative', 'Sculptures', 'Curves Music Manager', None,
     "Combining the aesthetic beauty of the curves with the solid support of shelves, the Curves Music Manager can hold up to 125 CDs while looking uncluttered and aloof. Isn't it about time you showed up your great taste in music to the world in a way that wasn't CDs randomly scattered around your room?",
     345, {'Environment': 3}, None, 3, SOURCE_FANDOM),
    ('Decorative', 'Mirrors', 'Mirror on the Wall', 'Darkness',
     "You don't need a mirror to tell you that you're the fairest of them all, but staring at your own pretty face every once in a while can't hurt. Mirror on the Wall provides eye-level reflection so that you can see your soulful eyes gazing back without having the awkwardness of a full-length view. You know, just in case.",
     375, {'Environment': 2}, 'Charisma', 7, SOURCE_FANDOM),
    ('Decorative', 'Rugs', 'Dirty Clothes Pile', None,
     "Dirty clothes! In a pile! When you're too busy to sully up your room with actual dirty clothes - I mean, who has all that time to spend wearing different clothes? - turn to the pre-made Dirty Clothes Pile. Guaranteed to get on your parents' nerves!",
     5, None, None, 4, SOURCE_FANDOM),
    ('Decorative', 'Rugs', 'Bullseye Throw Rug', None,
     "I know what you're saying: everyone gets stuff from Bullseye and I want to be unique! Well, the Bullseye Throw Rug allows you to pick from several fashionable choices while remaining affordable and comfortable to walk on. Believe me, you'll still be unique.",
     395, None, None, 7, SOURCE_FANDOM),

    # --- ELECTRONICS ---
    ('Electronics', 'TVs', 'The Television Television', None,
     "The Television Television will be the centerpiece in any room it goes in. With included entertainment center, upscaling DVD player, stereo speakers, and 1280 resolution, this HDTV will rock any entertainment lover's world. Combine that with the compact size of the entire unit and the razon thin flat-screen display and you've got yourself a yummy little package.",
     1800, {'Fun': 8, 'Environment': 3}, 'Cooking, Body', 4, SOURCE_FANDOM),
    ('Electronics', 'Computers', 'Pear ShinyStation XTR', None,
     "The Pear ShinyStation XTR comes with enough technical firepower to run the latest games, do some serious online chatting, or find a wide variety of jobs. It can hold more songs than you can sing and runs at 1.21 GigaWatts. Plus, it'll give you a whole bunch of geek cred.",
     2000, {'Fun': 7, 'Environment': 2}, 'Creativity', 5, SOURCE_FANDOM),
    ('Electronics', 'Audio', 'TuneJammy Blammer Boombox', None,
     "So your parents say they don't like your music? Typical. No generation has ever been able to accept the brilliant aural symphony of perfection that has been created after their time. With the TuneJammy Blammer Boombox, leave the past behind and dance to your own +5 dB bass-boosted beat.",
     200, {'Fun': 8}, 'Body', 4, SOURCE_FANDOM),

    # --- HOBBIES / KNOWLEDGE (Bookshelves) ---
    ('Hobbies', 'Knowledge', 'EDUKATE Shelf', 'Fun in the Sun',
     "You know what most bookshelves are missing? Poles! Where others fail the Fun in the Sun EDUKATE Shelf delivers in spades. With four sturdy poles and a curved frame, this shelf will spread fun from wherever it is placed.",
     325, {'Fun': 1}, None, 4, SOURCE_FANDOM),
    ('Hobbies', 'Knowledge', 'The Better Bookshelf', 'It Creations',
     "It Creations knows that you're perfect and you don't need any stinking books to better yourself. Nevertheless, you have books lying around and wouldn't it just look nicer to have them all on a bookshelf? The Better Bookshelf provides plenty of fashionable shelf space for all your books and smaller belongings, while also providing a sense of accomplishment and cleanliness.",
     375, {'Fun': 1}, None, 4, SOURCE_FANDOM),
    ('Hobbies', 'Knowledge', 'Higher Education', 'Darkness',
     "If books take on the properties of the bookcase they are placed in, be careful when filling the Higher Education bookcase from Darkness. Some have said that a power lurks inside the wood used to make these shelves, although Darkness has claimed this to be nothing but exaggerated rumor.",
     425, {'Fun': 1}, None, 4, SOURCE_FANDOM),

    # --- LIGHTING ---
    ('Lighting', 'Table Lamps', 'Lumosity Candle Holder', 'Darkness',
     "Darkness doesn't want you to have any...well, darkness. Not if they can help it. The Lumosity Candle Holder serves as emergency lighting should the electricity go out, as well as classic mood lighting to set just the right tone, creating shadows and pools of light like no modern light fixture can.",
     60, {'Environment': 1}, None, 4, SOURCE_FANDOM),
    ('Lighting', 'Table Lamps', 'Nova Table Lamp', 'Vintage Victorian',
     "Living in a Queen Anne house in the Victorian era wasn't all fun and games. There were many rules of polite society one had to commit to memory. Luckily, how to light a reading nook was never a difficulty as this replica of a Victorian table lamp demonstrates. Show everyone you're still living the life of extravagance with the Nova Table Lamp.",
     160, {'Environment': 1}, None, 5, SOURCE_FANDOM),
    ('Lighting', 'Wall Lamps', 'Wall Flare Lamp', 'Vintage Victorian',
     "Finding room for a table lamp can be cumbersome still. Want the elegance of the Victorian era without the modern difficulties of light installation? With a little empty wall space, it's easy to stick on a Wall Flare Lamp. You'll be basking under its warm, superior light in no time at all.",
     220, {'Environment': 1}, None, 5, SOURCE_FANDOM),
    ('Lighting', 'Ceiling Lamps', 'Light Waves Ceiling Lamp', 'Fun in the Sun',
     "Quick science lesson: light travels in both wave form and particle form. The Light Waves ceiling lamp captures the essence of stem and particle-like bud at the end. Either way you be with theavy more pleased with the waves and particles of bright light that come from this classy ceiling lamp.",
     210, {'Environment': 1}, None, 3, SOURCE_FANDOM),
    ('Lighting', 'Ceiling Lamps', 'Four Star Ceiling Lamp', 'Vintage Victorian',
     "Tired of having to beat your friends to be the first in line with the latest trends, fashions, and fads? There's an easy solution - go vintage! With the Four Star Ceiling Lamp, Vintage Victorian provides an easy way to light up your room and give it the shine and elegance of a grander time in history.",
     320, {'Environment': 2}, None, 5, SOURCE_FANDOM),

    # --- MISC (Dressers) ---
    ('Misc', 'Dressers', 'Pompadour Dresser', 'Fun in the Sun',
     "Fun in the Sun wants to remind you that dressers have personalities, too. It just so happens that the current dresser line - the Pompadour dresser - is a fun-loving, good-looking hunk of furniture looking for a like-minded mate. Put clothes in it, take clothes out of it, and watch action movies together; the Pompadour will never complain.",
     210, None, None, 4, SOURCE_FANDOM),
    ('Misc', 'Dressers', 'Couture Clothing Chest', 'It Creations',
     "When a cool collection of clothing calls for a convincingly cultured counterpart, count on the Couture Clothing Chest. Created collectively by a cartel of chic creators, clothing comprehends consummate comfort in the confines of this constructed closet.",
     260, None, None, 4, SOURCE_FANDOM),
    ('Misc', 'Dressers', 'Tall and Terrible Armoire', 'Darkness',
     "Furniture shouldn't just be functional; it should be imposing. That is the motto of Darkness, a company dedicated to making your furniture the most ominous presence in the room. The Tall and Terrible Armoire makes an immediate impression both with its height and color scheme, and continues to show its authority when someone dares to touch its cool silver handles.",
     360, None, None, 4, SOURCE_FANDOM),

    # --- SURFACES ---
    ('Surfaces', 'End Tables', 'Curves and Swerves End Table', 'Fun in the Sun',
     "Like a surfer in motion, a racecar driver shifting gears, a ski jumper moments before liftoff, the Curves and Swerves End Table hits all the right turns at exactly the right times. It's got more mojo than a monkey playing ping pong, and it's just waiting to let it loose.",
     135, None, None, 3, SOURCE_FANDOM),
    ('Surfaces', 'End Tables', 'Subtle Touch End Table', 'It Creations',
     "It's easy to coordinate your bedroom with the It Creations set, but the Subtle Touch End Table could fit in anywhere. With subtle wood trim decorations and light breezy colors, this end table is the perfect complement to any sunny room.",
     165, None, None, 3, SOURCE_FANDOM),
    ('Surfaces', 'End Tables', 'Patchwork End Table', 'Darkness',
     "With a surface as checkered as its past, the Patchwork End Table stands alone at the end of the day. Like a deputy from the wild west, this end table makes its own rules and then treats them more as guidelines. Sturdy and reliable in the face of danger, it can truly be a great friend to those in need.",
     195, None, None, 3, SOURCE_FANDOM),
    ('Surfaces', 'Desks', 'Swervy Curvy Desk', 'Fun in the Sun',
     "Many adults think that straight lines are the way to go, but Fun in the Sun knows the truth. Straight lines are so last season. That's why the Swervy Curvy desk boasts just enough straight conformity melded with its fun, hip curves.",
     175, None, None, 3, SOURCE_FANDOM),
    ('Surfaces', 'Desks', 'Fine Finish Desk', 'It Creations',
     "A desk is a desk, right? Not quite, responds It Creations. An ordinary desk may just be a piece of furniture to write on, but the Fine Finish Desk, with its built-in shelving provides not only surfaces for writing but surfaces for placing, stacking, and sorting. Not to mention it'll match all your other It Creations furniture.",
     275, None, None, 3, SOURCE_FANDOM),
    ('Surfaces', 'Desks', 'Patchwork Desk', 'Darkness',
     "Some say that a desk reflects the souls of the individuals who write upon it. If so, the Patchwork Desk is meant for those with patches of light and dark within them, at times benevolent spirits of kindness, at times angry maelstroms of emotion. Write it all down on the flat, hard surface. You'll feel better, we promise.",
     375, None, None, 3, SOURCE_FANDOM),
    ('Surfaces', 'Miscellaneous', "You're So Vanity", 'It Creations',
     "You probably think this vanity is about you, but you'd be wrong. This vanity is not about who you are, but rather who you can be in a few short years. With the right charisma, polite manners, and impeccable hair - all of which can benefit from the purchase of this vanity - the world will be your oyster.",
     750, {'Environment': 2}, None, 3, SOURCE_FANDOM),
]

conn = sqlite3.connect(DB, timeout=30)
conn.execute("PRAGMA busy_timeout = 30000")
cur = conn.cursor()
for cat, subcat, name, mfr, desc, cost, motives, skills, colours, url in items:
    cur.execute(
        "INSERT INTO items (pack_id, category, subcategory, name, manufacturer, "
        "description, cost_simoleons, motives, skills_increased, num_colours, source_url) "
        "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
        (PACK_ID, cat, subcat, name, mfr, desc, cost,
         json.dumps(motives) if motives else None, skills, colours, url))
conn.commit()
n = cur.execute("SELECT count(*) FROM items WHERE pack_id = ?", (PACK_ID,)).fetchone()[0]
conn.close()
print(f"Inserted {len(items)}, pack {PACK_ID} total: {n}")
