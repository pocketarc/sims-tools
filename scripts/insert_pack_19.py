import sqlite3, json

DB = '/Users/bruno/Life/sims2.db'
PACK_ID = 19
SOURCE_URL = 'https://sims.fandom.com/wiki/List_of_buy_mode_objects_in_The_Sims_2:_Mansion_%26_Garden_Stuff'

# (category, subcategory, name, manufacturer, description, cost, motives, skills, colours)
items = [
    # Lighting
    ('Lighting', None, 'C-C-C-Chandelower', None,
     "A low-hanging chandelier with so much class, three Cs just weren't enough. A hanging light with enough courage to wrestle a bear. A lamp with enough height to play basketball. All this and more describe the multi-floor wonder of the C-C-C-Chandelower.",
     1500, None, None, None),
    ('Lighting', None, "Helier's Streetlamp", None,
     "A crusader of beautifying public spaces, Helier always found streetlamps to be an important part of any area. However, he never thought that current streetlights were quite good enough. So he made his own.",
     750, None, None, None),
    ('Lighting', None, 'Sconce Helier', None,
     "In his elder years, Bernt Helier began to lose some of his sight. In contrast with this personal tragedy, Helier began to do some of his best work, including this brilliant sconce.",
     240, None, None, None),

    # Decorative > Misc
    ('Decorative', 'Misc', '"Air to the Thrown" Ceiling Fan', None,
     "A ceiling fan is a great way to help regulate the temperature inside, and is useful in any season. This improved model is our number one fan, and you will be too once you've tried it.",
     260, None, None, None),
    ('Decorative', 'Misc', "'Leaf Blower'", 'FANatics',
     "Stagnant air is unhelpful air. Move that lazy gas around! Bring the hot air down in the winter; create a cooling breeze in the summer! With the FANatics Leaf Blower, you are the master of the air.",
     310, None, None, None),
    ('Decorative', 'Misc', 'The Aerodynamo', None,
     "This windmill is the perfect Simoleon saving device for any thrifty energy user. Harness the power of a breezy day by converting said breeze directly into electricity for your house! Just don't try using it as a giant fan when it's not windy; they do not work that way.",
     1680, None, None, None),
    ('Decorative', 'Misc', 'The Magnificent Swirling Device', None,
     "The sturdy blades dance a mechanical ballet of precision rotations and angular momentum. The swirling effects are captivating, enrapturing onlookers and soothing the spirit. Apparently, this outstanding piece of artwork also doubles as a ceiling fan! We were just as surprised as you!",
     400, None, None, None),
    ('Decorative', 'Misc', '"You got Sol"', 'Stellar Products',
     "Harness the power of the very sun! State of the art photovoltaic systems convert otherwise wasted solar rays into utilizable electric energy! Note: Does not harness ALL the power of the very sun. That would be dangerous.",
     600, None, None, None),
    ('Decorative', 'Misc', '"You got Sol" (2-tile)', 'Stellar Products',
     "Harness the power of the very sun! State of the art photovoltaic systems convert otherwise wasted solar rays into utilizable electric energy! Note: Does not harness ALL the power of the very sun. That would be dangerous.",
     1200, None, None, None),

    # Decorative > Plants
    ('Decorative', 'Plants', 'Barbed Teeth', 'Tope-O-Rama',
     "If you need a slightly dangerous plant that won't require much of you, this is the one. Just water it a few times a year and make sure you don't \"accidentally\" push someone into it.",
     350, None, None, None),
    ('Decorative', 'Plants', 'Barrow of Flowers', "Planter's Paradise",
     "Want something unique in your garden? Want an interesting conversation piece in the dining room? Turn to the lovely and rustic Barrow of Flowers, which provides the fresh smell of flowers coupled with the stylish look of a mini-wheelbarrow in one tidy package.",
     105, None, None, None),
    ('Decorative', 'Plants', 'Cacti Collection', "Planter's Paradise",
     "A present for someone you don't completely enjoy the company of or a serious boon for any cacti collector, the Cacti Collection is an expertly picked set of low-maintenance cacti that gives that desert feel to any space.",
     110, None, None, None),
    ('Decorative', 'Plants', 'Green Steps', "Planter's Paradise",
     "This one-of-a-kind bundle includes several premier pots and plants along with a decorative stepladder. Everything you need to get started on your own backyard garden is included, except for enthusiasm and a backyard.",
     275, None, None, None),
    ('Decorative', 'Plants', 'Green with Envy', 'Tope-O-Rama',
     "Tope-O-Rama continues to improve on nature with this upwardly upscale topiary in a way too expensive pot.",
     310, None, None, None),
    ('Decorative', 'Plants', 'Hanging Plantery', "Planter's Paradise",
     "Don't have enough room in your house for your blossoming botanic obsession? Hang this potted beauty anywhere in the home and you'll see plants on a whole new level - eye level!",
     210, None, None, None),
    ('Decorative', 'Plants', 'Ivy Down!', None,
     "Ivy makes everything look more erudite and there's no better place for ivy than on a nice respectable lower half of a wall. Don't worry about stooping and hurting your back, though - Ivy Down! comes with free installation. So just stand back and enjoy your Ivy Down!",
     60, None, None, None),
    ('Decorative', 'Plants', 'Ivy in the Middle!', None,
     "Can't decide if you like Ivy Up! or Ivy Down!? No problem! ivy in the Middle! has got you covered. The ivy goes right in the middle, which is where it looks best anyways. Of course, it comes with free installation. Would you expect anything less?",
     50, None, None, None),
    ('Decorative', 'Plants', 'Ivy Up!', None,
     "Ivy makes everything look more lived-in and there's no better place for ivy than high up on a wall. Don't worry about getting out the ladder - Ivy Up! comes with free installation meaning you just sit back and enjoy your Ivy Up!",
     40, None, None, None),
    ('Decorative', 'Plants', 'More Tragic than Thou', 'Tope-O-Rama',
     "Never wanting to confuse style with substance or substance with style, Tope-O-Rama offers this tragically hip topiary.",
     245, None, None, None),
    ('Decorative', 'Plants', 'Potted Coleus', "Planter's Paradise",
     "Missing some solenostemon from your garden? Fret not! Planter's Paradise has got you covered. Put a potted coleus anywhere inside or outside and make your life just that much greener!",
     190, None, None, None),
    ('Decorative', 'Plants', 'Potted Perennials', "Planter's Paradise",
     "Like botany but know nothing about it? Get started with these simple and lovely flowers professionally potted by the masters at Planter's Paradise. Soon, you'll be confident in your green thumb, but starting with these is a great stepping stone.",
     162, None, None, None),
    ('Decorative', 'Plants', 'PSBs', "Planter's Paradise",
     "When potted plants seem a bit hackneyed but there's no plot of land for flowers to take root, Planter's Paradise provides their Perfect Sized Boxes - planters that fit anywhere.",
     425, None, None, None),
    ('Decorative', 'Plants', 'The Titan Arum', None,
     "Most flowers are small and dinky and don't smell like rotting meat. What use are they? Take a gander at the grandiose Titan Arum, a plant that can grow up to almost 9 feet and smells kind of like corpses. And kind of like... victory.",
     325, None, None, None),

    # Decorative > Rugs
    ('Decorative', 'Rugs', 'Folksy Weaving', 'Rugs-n-More',
     "Rugs-n-More found this perfect little rug on a buying trip in the Yucatan. Its lively pattern will be more than enough to cover that stain on the floor.",
     250, None, None, None),
    ('Decorative', 'Rugs', 'Pawsy Rug', 'Rugs-n-More',
     "The perfect place for your paws, this rug will look great in the bathroom, the kitchen, or by the front door.",
     410, None, None, None),

    # Decorative > Sculptures
    ('Decorative', 'Sculptures', "Caon's Stuffed Freezer Bunny", None,
     "This is a very special handmade freezer bunny. Look at its poofy tail! Its mysteriously infectious smile! Its disturbingly disheveled eyes! This is a wonderful addition to any stuffed animal collection.",
     16, None, None, None),
    ('Decorative', 'Sculptures', 'Daisy, 1st Prize Winner at the Fair', None,
     "This is an exact replica of the MySims (tm) Kingdom Fair Cattle Cutie winner for this year. This is the standard that all other cows will be judged against for the rest of the year, and there is a lot of pressure on Daisy to keep her stunning good looks until another winner is selected next year. Three cheers for Daisy, the Cattle Cutie!",
     32, None, None, None),
    ('Decorative', 'Sculptures', 'Equine and Roses Garden Statue', None,
     "What could be more charming than a lovely spring day gazing at the simple beauty of your flowers? Three words: Flying Horse Statue.",
     3750, None, None, None),
    ('Decorative', 'Sculptures', 'Fiery Smooth Jade Dragon', None,
     "The dragon symbolizes our desire for wisdom and understanding in the fluctuating fabric of our everyday existence. This bejeweled being will bring strength and fire into your Sim's life, balanced with the smoothness and calmness of sculpted jade.",
     47, None, None, None),
    ('Decorative', 'Sculptures', "Look at the Piggy Mommy! Isn't it Cute?", 'Ivette, Lady of MySimgascar',
     "The Lady Ivette once visited a local fair, and while wandering around the \"Largest Vegetable\" competition booth, she came face to face with a piggy that looked a lot like a Pug she had met many, many years ago. It looked so happy playing around the giant ears of corn, that she returned to her castle, locked herself up, and feverishly worked for days to capture that moment in this sculpture.",
     36, None, None, None),
    ('Decorative', 'Sculptures', 'Memories of the Seven Seas', None,
     "Master Ship-in-Bottle craftsman Jorgen von Buttle uses his memories of being in the ocean for weeks on end to bring to you this marvelously hand-crafted ship. It is a mystery how he creates these works of marvel since he locks himself in a room overlooking the bustling bay of Hamburg Cove and lets no one see his work until it's finished. This truly unique piece of art will be a great addition to your Sim's home.",
     62, None, None, None),
    ('Decorative', 'Sculptures', 'Mushroom Mania', None,
     "Do you like mushrooms? Do you get them on your pizza and put them in your salads? Would you like a way to have them grow in your rather barren yard? Now you can! Kind of. If by grow, you mean place stone versions of.",
     260, None, None, None),
    ('Decorative', 'Sculptures', 'The Epic Fount', None,
     "It seems like every landscaper and their mothers have installed manmade ponds in their backyards nowadays. How does one stand out from the crowd? With The Epic Fount, of course. This slate fountain installs easily in any water body, sounds calming, and looks epic.",
     750, None, None, None),
    ('Decorative', 'Sculptures', 'The Gazing Crystal', None,
     "A replica of high-elf Ellondo's crystal gazing paladeer from the film series of The King of the Jewels, this is the perfect way to show everyone that you're a huge fan of the series, that you're half-elven, or that you really enjoy research in applied optics.",
     435, None, None, None),
    ('Decorative', 'Sculptures', 'The Little Fairy', None,
     "Who says fairies aren't real? The Little Fairy is a hand-carved fairy made of stone that shows that with the power of belief and enough Simoleons, fairies can be quite real.",
     365, None, None, None),

    # Decorative > Wall Hangings
    ('Decorative', 'Wall Hangings', 'Super Shed Supplements', None,
     "Want neighbors to think that you work hard in your yard without all that hard work in the yard? Get some Super Shed Supplements to toss on a wall. Soon, everyone will be praising your toil and yardwork and you won't even have to break a sweat!",
     195, None, None, None),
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
