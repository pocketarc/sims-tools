import sqlite3, json

DB = '/Users/bruno/Life/sims2.db'
PACK_ID = 6
FANDOM_URL = 'https://sims.fandom.com/wiki/List_of_buy_mode_objects_in_The_Sims_2:_Family_Fun_Stuff'
GAMEFAQS_URL = 'https://gamefaqs.gamespot.com/pc/932341-the-sims-2-family-fun-stuff/faqs/79416'

# Tuples: (category, subcategory, name, manufacturer, description, cost, motives, skills, colours, source_url)
items = [
    # --- Comfort ---
    ('Comfort', None, 'Chair de la Mer', None,
     "Ever wanted to sit atop a coral throne and rule over an underwater kingdom? Well, this is more of a desk chair, and it's not coral, but still, nobody's stopping you from building that underwater kingdom!",
     170, {'comfort': 3}, None, 5, GAMEFAQS_URL),
    ('Comfort', None, '"My Valiant Steed" Dining Chair', 'Mystical Furnishings',
     "Is your child a big, terrified baby? Perhaps your child should be sent to a psychiatrist? Or perhaps they just need a leg up on the average bully and other bad things! Get them their very own \"My Valiant Steed\" Dining Chair! Nothing cures the incurable like a good kick in the imagination and a mighty horse upon which to sit! Mystical Furnishings: Valiant steeds for all.",
     240, {'comfort': 3}, None, 8, GAMEFAQS_URL),
    ('Comfort', None, 'Deep Blue Sleep System', None,
     "It's time to dive into the ocean and snorkel your tired little self to sleep! Drift amongst the seashells, ocean-blue sheets and sea-foam comforter. This is the bed where the depths of your slumber are only rivaled by the depths of the sea.",
     470, {'comfort': 3, 'energy': 3}, None, 6, GAMEFAQS_URL),
    ('Comfort', None, '"My Impregnable Fortress" Bed', 'Mystical Furnishings',
     "Children love to crawl into a warm and safe bed and let their imaginations run free. Soon they are filled with fears of drooling beasts sprawled beneath their bed, or jammed claw to hoof in the closet. We at Mystical Furnishings believe it is our job to nurture your child's wild imagination and let them explore their deepest fears. What better way then to provide for them a fortress from which they can fight back the demons! Mystical Furnishings: Defending the castle for centuries.",
     570, {'comfort': 3, 'energy': 3}, None, 8, GAMEFAQS_URL),

    # --- Decorative ---
    ('Decorative', None, 'Adorable Ocean Liner', None,
     "Not many of us can actually own an ocean liner...or even afford a trip on one. However, with the Adorable Ocean Liner, your Sims can sample all the romance and luxury of a vacation cruise just by gazing at this intricate scale model. Anchors away!",
     275, None, None, None, FANDOM_URL),
    ('Decorative', None, 'Dry Land Flotation Device', None,
     "Ever felt like you were drowning in the world, because of stress, pressure, and...life? You may not be standing in water, but you sure are in over your head. Stick the Dry Land Flotation Device on your wall to provide relief from the insurmountable tidal wave of pain that is your life.",
     250, None, None, None, FANDOM_URL),
    ('Decorative', None, 'Fancy Fairy', 'Ogre Corp',
     "Once upon a time, cruel Ogres captured a young fairy artist and commanded her to make a tapestry glorifying ogres. To spite them, she made a tapestry of a fairy instead. The ogres were angry about her disobedience, but they quickly realized they could sell the tapestries to human children for a handsome profit. Who has the last laugh now, fairy?",
     190, None, None, None, FANDOM_URL),
    ('Decorative', None, "Foulbreath's Mat", None,
     "Foulbreath had the worst smelling flames in the kingdom. When attacking villages his victims would scream extra loudly, for the smell (and burning sensation) was just too much to bear. Though the humans could not harm him physically, they took an emotional stab at him by placing his image on a mat. \"If we have to smell his breath, then he must smell our feet!\"",
     225, None, None, None, FANDOM_URL),
    ('Decorative', None, "Globe L'Empereur", None,
     "Ah, the age-old problem: you have a vast army, but nobody to conquer. Well, short stuff, today's your lucky day! Tuck your hand in your jacket and give the Globe L'Empereur a quick glance. See a country you like? Take it with overwhelming force! Globe L'Empereur guarantees your victories will be swifter and more glorious. Vive L'Empereur!",
     350, None, None, None, FANDOM_URL),
    ('Decorative', None, 'Itty Bitty Clay Vases', None,
     "That end table needs...something. Made of clay...and really tiny. Are you thinking what we're thinking? You should, because advertising is never wrong! That's right, the Itty Bitty Clay Vases are perfect for that empty spot in your house. Not only do they make the place a little nicer, but they're tiny: and tiny things are cute!",
     175, None, None, None, FANDOM_URL),
    ('Decorative', None, '"Just in Case" Oars', None,
     "The Captain always said, \"ye never know when ye might be needin' some oars.\" Everyone knows that's an undeniable truth. Sure, the cataclysmic flood waters may never come and the oars will be little more than an extremely fashionable decoration. But then again, you don't know that for sure. Are you willing to risk it, or will you heed the Captain's warning?",
     450, None, None, None, FANDOM_URL),
    ('Decorative', None, "Kepler's Celestial Wall Mirror", None,
     "When Johannes Kepler first explained planetary motion as based on the shape of an ellipse, thereby founding the field of celestial mechanics, how could he ever have known that one day in the distant future there would be mirrors created in his name? When your Sims gaze into this handsome wall mirror, they won't be able to resist its heady mix of history and science.",
     475, None, None, None, FANDOM_URL),
    ('Decorative', None, "Kepler's Planetary Floor Mirror", None,
     "Johannes Kepler was the first to correctly explain planetary motion as based on the ellipse, thereby becoming the founder of celestial mechanics. This elliptical mirror is named in his honor. As you gaze into it, you can't help but wonder, \"Will I be the next to define a new universal law?\"",
     550, None, None, None, FANDOM_URL),
    ('Decorative', None, 'Los Pescados of the Wall', None,
     "\"I must mount this fish!\" exclaimed the fisherman. He wanted it to look really special, so he mounted it and painted it with vibrant, pretty colors. However, this made the fish look a bit too \"cute\". He had no desire to show off \"cute\" fish, so he quickly hung them up in his children's bedroom and passed them off as decorative objects.",
     78, None, None, None, FANDOM_URL),
    ('Decorative', None, 'Los Pescados of the Wall Two', None,
     "\"I must mount this fish too!\" exclaimed the fisherman. He wanted this one to look special too, so he mounted it and painted it with vibrant, pretty colors. However, this fish also turned out to be a bit on the \"cute\" side. Again, he had no desire to show off a \"cute\" fish, so he hung the fish up next to the others.",
     78, None, None, None, FANDOM_URL),
    ('Decorative', None, 'Mr. Shuffles', None,
     "Mr. Shuffles had a good life. He wasn't the first bunny to circumnavigate the globe in a wheelbarrow, but he's done that. Nor was he the first bunny to launch into space on a wheelbarrow, but he's done that, too. What did Mr. Shuffles do, you say? What DIDN'T he do, we say! And for that, we salute you, Mr. Shuffles, for everything you (and your wheelbarrow) do.",
     95, None, None, None, FANDOM_URL),
    ('Decorative', None, 'Power Mirror', 'ZapScorch Industries',
     "The Power Mirror has been specifically designed to unleash the hidden power in each and every Sim. Just gazing into this mirror will send your Sim's charisma skyrocketing, creating a powerful urge to partake in power lunches, power naps, power trips, power surges, and other activities of the rich and powerful. The Power Mirror, by ZapScorch Industries - you're powerless to resist it!",
     625, None, 'charisma', None, FANDOM_URL),
    ('Decorative', None, 'Ship Rotation Device', None,
     "Is there a boat lying in your front yard that you wish were turned just a hair port or starboard? Do you wish you had a steering wheel to play with in the home? The Ship Rotation Device is just the fix! Buy it for your wall now and before long you'll be screaming \"hard to starboard\" like a true seaman.",
     250, None, None, None, FANDOM_URL),
    ('Decorative', None, 'Tell-Me-Tall', 'Grow Co',
     "Little kids are cute. But kids grow like weeds, and before you know it, they want to borrow the car. Don't be caught off-guard when your darling toddler transforms into a dastardly teen. With the Tell-Me-Tall, you're prepared for the worst.",
     90, None, None, None, FANDOM_URL),
    ('Decorative', None, 'The Disguise of Mr. Romance', None,
     "Mr. Romance, the dangerous dream of the ladies of ancient Veronaville, wore this mask to disguise his face. No one ever discovered his true identity, but his legend lives on to this day in the form of a mask. Bring the mystery of Mr. Romance into your very own home for a very reasonable price!",
     140, None, None, None, FANDOM_URL),
    ('Decorative', None, 'The Fishy Rug', None,
     "As you stand on this rug you might be perplexed and think to yourself, \"there's something fishy about this rug.\" Your thoughts are most certainly correct! Step back and take a look...it's a fish! Feel better?",
     150, None, None, None, FANDOM_URL),
    ('Decorative', None, "The King's Jester", None,
     "The King's Jester was always such a prankster. On Halloween the trees in the Royal Orchard were filled with toilet paper. New Year's meant not only firecrackers, but exploding wine caskets. Brighten up your home with this mask, and let the hilarity ensue! Huzzah!",
     3200, None, None, None, FANDOM_URL),
    ('Decorative', None, 'The Pounding Waves Rug', None,
     "The sensation of gentle and cool waves at the beach pales in comparison to the soft material and implied waves of the Pounding Waves Rug. It may not be the real thing, but then again, you don't have to be concerned with jellyfish or driftwood.",
     175, None, None, None, FANDOM_URL),
    ('Decorative', None, 'The Stones of Stepping', None,
     "Unsure of your next step? Does the plain, single-colored ground offer too many choices? End your confusion now and lay down a clear path with The Stones of Stepping! Our elegant, smooth stones clearly show you the best places to put your feet down, so take the next step and purchase The Stones of Stepping!",
     100, None, None, None, FANDOM_URL),
    ('Decorative', None, 'Used Propellers', None,
     "These Used Propellers were \"obtained\" directly from boats in the shipyard and brought to you, our valued customers, to use as you see fit. At the black market rate, these babies will fly out of stock faster than they were pulled off the turbines! You don't have an ocean liner? Who cares! Used Propellers make great decorations or even a blender, assuming you have a huge bowl.",
     450, None, None, None, FANDOM_URL),
    ('Decorative', None, 'Well Rounded', 'Circulator',
     "The concentric circles surrounding this mask serve only to enhance the ageless beauty of the face at its center. Just as a circle represents continuity and the endless cycle of life, so this mask will bring a comforting sense of continuity into your Sim's life.",
     3100, None, None, None, FANDOM_URL),

    # --- Lighting ---
    ('Lighting', None, 'Stinging Jelly Light', None,
     "Up until now, jellyfish have done little more than inflict pain and misery. Not anymore! After adding a \"healthy dose\" of radioactivity, these pulpous villains can now contribute to society as the Stinging Jelly Light! Turn it on and bask in the glow of their little squishy danglies.",
     90, {'environment': 1}, None, 3, GAMEFAQS_URL),
    ('Lighting', None, 'Dreams Alight', 'Guildsmen Industries',
     "It's time to begin your quest and find that which you seek. Light your path with Dreams Alight by Guildsmen Industries to ensure you do not stumble or falter. Slay a goblin, learn a spell, or finish eating your peas. The Dreams Alight can alter any path - no matter how insignificant.",
     125, {'environment': 1}, None, 8, GAMEFAQS_URL),

    # --- Miscellaneous ---
    ('Miscellaneous', None, 'The Aquadresser', None,
     "Growing weary of boring, land-based storage? Submerge your valuables in the briny depths of this sleek, marine-themed dresser.",
     245, None, None, 5, GAMEFAQS_URL),
    ('Miscellaneous', None, 'The Aquarmoire', None,
     "Growing weary of boring, land-based storage? Submerge your valuables in the briny depths of this sleek, marine-themed armoire.",
     300, None, None, 5, GAMEFAQS_URL),
    ('Miscellaneous', None, '"The Dragon\'s Horde"', 'Mystical Furnishings',
     "You've tracked the dragon to his cave. What treasures will you find stashed within? You sneak up to the cave's entrance. You are ready for the dragon! What was his, will soon be yours! When the battle is over, you'll rush home with \"The Dragon's Horde\" Dresser eager to dig through its secrets. Mystical Furnishings: Treasure tucked away in every crevice.",
     345, None, None, 8, GAMEFAQS_URL),
    ('Miscellaneous', None, '"Vault of Mysteries" Armoire', 'Mystical Furnishings',
     "Food, shelter, love; sure these are all good things to provide to your child, but are you feeding their imagination? We don't think so. That's why we ask that you let the \"Vault of Mysteries\" Armoire fill that dark, endless chasm of intellectual stimulation that we know your child has succumbed to. Pick your child up from the dusty corner and get their imagination stirring! Mystical Furnishings: Furnishing the imagination.",
     400, None, None, 8, GAMEFAQS_URL),
    ('Miscellaneous', None, 'Toyboxtopus', None,
     "Is your home littered with so many toys you'd swear your children have eight limbs? Keep all of the toys in one place with the Toyboxtopus!",
     55, {'fun': 7}, None, 5, GAMEFAQS_URL),
    ('Miscellaneous', None, 'The Castle Keep Toybox', None,
     "Make sure your little Princess or Prince has a safe place to store their Royal treasures. Guaranteed protection from marauding hordes and angry, torch-wielding peasants!",
     55, {'fun': 7}, None, 8, GAMEFAQS_URL),

    # --- Surfaces ---
    ('Surfaces', None, '"The Reef" End Table', None,
     "Establish a solid underwater collection with \"The Reef\" end table. The fish and toyboxtopi in your underwater bedroom will feel so much more at home!",
     100, None, None, 5, GAMEFAQS_URL),
    ('Surfaces', None, 'A Fantastic End Table!', None,
     "If the journey of your day is finally at an end, settle down in bed or on a comfortable couch, and place your wares on this Fantastic End Table! Like a loyal servant, it will hold things without question. There should be A Fantastic End Table next to all of your furniture!",
     140, None, None, 8, GAMEFAQS_URL),
    ('Surfaces', None, "First Mate's Desk", None,
     "It's time to get to work, first mate! Sit down at the First Mate's Desk and show those scurvy dogs just how hard you work. Sure, the first mates of old didn't have a computer, but then again, many of them had scurvy! The First Mate's Desk is guaranteed to keep you scurvy free. Comes with a pleasant citrus scent!",
     140, None, None, 5, GAMEFAQS_URL),
    ('Surfaces', None, '"My Very First Castle" Desk', 'Mystical Furnishings',
     "Your reign begins with the \"My Very First Castle\" Desk. Will you rule with an iron fist...or a gentle touch? Will the peasants cower at the very sight of your fearsome visage, or will they shower you with flower petals and sing praises to your name? Mystical Furnishings: Helping rulers deal with peasants for centuries.",
     180, None, None, 8, GAMEFAQS_URL),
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
         json.dumps(motives) if motives else None, skills, colours, src))
conn.commit()
n = cur.execute("SELECT count(*) FROM items WHERE pack_id = ?", (PACK_ID,)).fetchone()[0]
conn.close()
print(f"Inserted {len(items)}, pack {PACK_ID} total: {n}")
