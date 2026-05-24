import sqlite3
import json

DB = '/Users/bruno/Life/sims2.db'
PACK_ID = 15

# Items: (category, subcategory, name, manufacturer, description, cost, motives, skills, num_colours, source_url)
items = [
    # Hobbies/Music & Dance — Ballet barre
    (
        'Hobbies', None,
        'Basic Barre',
        'Deuxjoint Ltd',
        None,
        500,
        None,
        'Body, Dancing',
        None,
        'https://sims.fandom.com/wiki/Ballet_barre',
    ),
    # Hobbies/Fitness — Exercise bike
    (
        'Hobbies', None,
        'Exerto Super Exercise Bike',
        'Exerto',
        "This new state of the art exercise bike from Exerto is a machine of the future. It combines both fitness and entertainment in one easy to use package. Now you can sweat bullets with style in front of the TV.",
        900,
        json.dumps({"fun": True}),
        'Body',
        None,
        'https://sims.fandom.com/wiki/Exercise_bike',
    ),
    # Hobbies/Tinkering — Model train
    (
        'Hobbies', None,
        'Round and Round Model Train Set',
        None,
        "Containing all the accoutrements missing from other so-called \"complete\" model train sets, the Round and Round provides hours of enjoyment. Experience the sublime feeling of watching a small train go in loops or the fulfillment of creating a small mountain town.",
        1750,
        json.dumps({"fun": True}),
        None,
        None,
        'https://sims.fandom.com/wiki/Model_train',
    ),
    # Hobbies/Arts & Crafts — Pottery wheel
    (
        'Hobbies', None,
        'Upright Pottery Wheel',
        'QuicKraft',
        "The Upright Pottery wheel by QuicKraft allows you to throw while standing up. This relieves the back strain that many potters feel allowing you to spend even more time crafting! The responsive foot pedal gives you great speed control and the wheel is perfectly aligned for accuracy. So let your imagination spin out of control with the Upright Pottery Wheel!",
        1000,
        None,
        'Creativity, Pottery',
        None,
        'https://sims.fandom.com/wiki/Workbench',
    ),
    # Hobbies/Sewing — Sewing machine
    (
        'Hobbies', None,
        'Mechanical Stitching Machine',
        'Antique Artifacts',
        "Who needs all those fancy buttons, knobs, and digital readouts? It's time to get back to basics with the Mechanical Stitching Machine from Antique Artifacts. Sew like your mother used to sew and let your friends know \"Yeah, I made that and I didn't even need electricity.\"",
        1250,
        None,
        'Creativity, Sewing',
        None,
        'https://sims.fandom.com/wiki/Workbench',
    ),
    # Hobbies/Music & Dance — Violin
    (
        'Hobbies', None,
        'Simavarious VII Concert Violin',
        None,
        "Rupert Simavarious loved the violin. Unfortunately, from the first time he picked up a violin and bow it was obvious that he should never, ever be allowed to play one again. His love of the violin was so strong, though, that he vowed that someday people would remember his playing so he set out to make a violin that would turn his shrieks and squeaks to sublime sounds. He never accomplished his goal, but the end results were some of the finest violins ever created. His techniques were used to create the Simavarious VII - a new line of old beauty.",
        2200,
        json.dumps({"fun": True}),
        'Creativity',
        None,
        'https://sims.fandom.com/wiki/Violin',
    ),
    # Hobbies/Music & Dance — Synthesizer
    (
        'Hobbies', None,
        '"The BOB 3942"',
        'SoundEscapes',
        "If your passion is creating audio environments that stir the soul and manipulate the mind, then touch your fingers to SoundEscapes' \"The BOB 3942\" model modular synthesizer. Our portable single-cabinet system includes a wide range of amplifiers, envelope generators, mixers, and sequencers to help bring the music in your mind to life! SoundEscapes - Release the music!",
        1500,
        json.dumps({"fun": True}),
        'Creativity',
        None,
        'https://sims.fandom.com/wiki/Synthesizer',
    ),
    # Hobbies/Music & Dance — DJ booth
    (
        'Hobbies', None,
        'The GrooveLayer 10k Professional DJ Booth',
        'HotBeets',
        "The newest version of the GrooveLayer Professional DJ Booth provides the hippest theme that's popular in today's society. Vibrant colors and styling art are the new additions to this DJ Booth. You will never want to stop Rockin' and Rollin'.",
        3000,
        json.dumps({"fun": 10, "environment": 3}),
        'Creativity',
        None,
        'https://sims.fandom.com/wiki/DJ_booth',
    ),
    # Hobbies/Sports — Basketball
    (
        'Hobbies', None,
        'H-O-R-S-E of course Basket Ball Hoop',
        None,
        "Only parent approved space grade material components are allowed for construction of this durable b-ball court. Summoning the sweetest shots will come naturally with this well crafted device.",
        2750,
        json.dumps({"fun": True}),
        'Body',
        None,
        'https://sims.fandom.com/wiki/Basketball',
    ),
    # Hobbies/Sports — Soccer goal
    (
        'Hobbies', None,
        'The Goal of Paul',
        None,
        "There is no greater joy than a ball hitting the back of the net. And if it doesn't happen, this goal will help you distinguish between a good 0:0 versus a bad 0:0. The netting is reinforced, the posts are aluminum coated and the fun is endless. As an added bonus, good old Paul will watch over you with his brown and white cloak!",
        950,
        json.dumps({"fun": 10}),
        None,
        None,
        'https://sims.fandom.com/wiki/Soccer_goal',
    ),
    # Hobbies/Science — Ant farm
    (
        'Hobbies', None,
        'The Formidable Formicarium',
        None,
        "Ants are tightly knit communities that rely on their highly organized colonies for survival. Housing these creatures is a fickle matter and should not be taken lightly. This ant farm gives your six-legged friends all the amenities they need: from building tunnels to protecting queens, your ants will find this environment antastic! The Formidable Formicarium - a eusocialite's dream.",
        185,
        None,
        None,
        None,
        'https://sims.fandom.com/wiki/Ant_farm',
    ),
    # Hobbies/Games — Pool table
    (
        'Hobbies', None,
        'Side Pocket Pool Table',
        None,
        "Are you ready to have hours of entertainment with this new fancy \"Side Pocket\" pool table? Invite your friends over and have party time fun or decide who is the coolest by performing trick shots with your friends.",
        2000,
        json.dumps({"fun": 10}),
        None,
        None,
        'https://sims.fandom.com/wiki/Pool_table',
    ),
    # Hobbies/Games — Don't Wake the Llama
    (
        'Hobbies', None,
        "Don't Wake the Llama",
        None,
        "Children need love, attention, and lots of hand-eye coordination training. Don't Wake the Llama combines everything kids need and enjoy into a tabletop stacking game full of fun, llamas, and stacking! Based on the ancient stacking game Rankut, which desert nomads played on actual sleeping llamas, Don't Wake the Llama is easier to clean up and compiles with all agricultural laws. Make any night family game night.",
        None,  # price not listed
        json.dumps({"fun": 9, "environment": 9}),
        None,
        None,
        'https://sims.fandom.com/wiki/Don%27t_Wake_the_Llama',
    ),
    # Hobbies/Tinkering — Restorable junk car
    (
        'Hobbies', None,
        "One Man's Junk Car",
        'Mechanically Minded',
        "Have you dabbled with some of the small creations available from Mechanically Minded? Are you ready for some more? Are you ready for the motherlode? One Man's Junk Car is Mechanically Minded's biggest do-it-yourself \"kit\" - a run down car, in need of a new engine and body work. All it needs is a little affection and elbow grease. Must place on driveway.",
        800,
        None,
        'Mechanical',
        None,
        'https://sims.fandom.com/wiki/Restorable_junk_car',
    ),
    # Hobbies/Tinkering — Remote control car (FreeTime)
    (
        'Hobbies', None,
        'Zip Zap Zop! Classic Model Car',
        None,
        None,
        160,
        json.dumps({"fun": 5}),
        None,
        None,
        'https://sims.fandom.com/wiki/Remote_control_vehicle',
    ),
    # Hobbies/Tinkering — Remote control helicopter (FreeTime)
    (
        'Hobbies', None,
        'Falconeer Chopper',
        None,
        None,
        180,
        json.dumps({"fun": 5}),
        None,
        None,
        'https://sims.fandom.com/wiki/Remote_control_vehicle',
    ),
    # Children/Tinkering & Arts & Crafts — Activity table
    (
        'Children', None,
        'Teeny Tikes Activity Table',
        None,
        "A fun activity table for talented (and not so talented) teeny tikes. Up to four young ones can draw or play with blocks...fundamental skill building for adulthood. It's never to learn how to share, stack or size up the creative competition.",
        200,
        json.dumps({"fun": True}),
        'Mechanical, Creativity, Cleaning',
        None,
        'https://sims.fandom.com/wiki/Activity_table',
    ),
    # Children/Toys — Paw-crafted Teddy Bear (version 1)
    (
        'Children', None,
        'Paw-crafted Teddy Bear',
        None,
        "Believe it or not, our marvelous plush teddy bears are paw-crafted by actual bears, who have been trained as part of a government-sponsored rehabilitation program. As a result, each teddy bear is imbued with the love and care of an authentic bear touch.",
        49,
        json.dumps({"comfort": 3, "fun": 10}),
        None,
        2,
        'https://sims.fandom.com/wiki/Teddy_bear',
    ),
    # Children/Toys — Little Bear Boo (sewn teddy bear, available via sewing)
    (
        'Children', None,
        'Little Bear Boo',
        None,
        "What a cute little bear! Your sewing has improved and it shows with this well put-together and cuddly toy.",
        56,
        json.dumps({"comfort": 3, "fun": 10}),
        None,
        None,
        'https://sims.fandom.com/wiki/Teddy_bear',
    ),
    # Decorative — MySims Standup
    (
        'Decorative', None,
        'MySims Standup',
        None,
        "This sculpture, created by famed sculptor M. Thorne, of MySims character Roxie Road is about as cute as you can get. Place it in your hallway and it'll cheer you up before you head out and greet you warmly upon your return. Roxie's charming outfit and blockish figure are just waiting for you to invite her home.",
        290,
        None,
        None,
        3,
        'https://sims.fandom.com/wiki/MySims_Standup',
    ),
    # Shopping/Retail — Endeavor Office Freestanding Game Rack (display rack for FreeTime games)
    (
        'Shopping', None,
        'Endeavor Office Freestanding Game Rack',
        None,
        "Upgrade from your outdated Enterprise Rack to the new and improved Endeavor Rack, which holds more and better games that your consumers will love. Mobilize your store for that gaming audience with the best new games, as well as the classics of yesterday.",
        2200,
        json.dumps({"fun": 4, "environment": 5}),
        None,
        None,
        'https://sims.fandom.com/wiki/Display_rack',
    ),
]

SOURCE_URL_DEFAULT = 'https://sims.fandom.com/wiki/Category:Objects_in_FreeTime'

conn = sqlite3.connect(DB, timeout=30)
conn.execute("PRAGMA busy_timeout = 30000")
cur = conn.cursor()

for cat, subcat, name, mfr, desc, cost, motives, skills, colours, src_url in items:
    cur.execute(
        "INSERT INTO items (pack_id, category, subcategory, name, manufacturer, "
        "description, cost_simoleons, motives, skills_increased, num_colours, source_url) "
        "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
        (PACK_ID, cat, subcat, name, mfr, desc, cost, motives, skills, colours,
         src_url if src_url else SOURCE_URL_DEFAULT),
    )

conn.commit()
n = cur.execute(
    "SELECT count(*) FROM items WHERE pack_id = ?", (PACK_ID,)
).fetchone()[0]
conn.close()
print(f"Inserted {len(items)}, pack {PACK_ID} total: {n}")
