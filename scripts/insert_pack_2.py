"""Insert The Sims 2: University buy mode items into sims2.db.

Source: StrategyWiki, category subpages for each Sims 2: University buy-mode
category (Comfort, Surfaces, Decoration, Plumbing, Appliances, Electronics,
Lighting, Hobbies, Miscellaneous, Other). Each row in `items` was hand-parsed
from the published tables on those pages: `Price` -> cost_simoleons,
`Need Effects` -> motives, `Skill(s)` -> skills_increased. Descriptions are
verbatim from the wiki text below each table; an empty description becomes
NULL. Manufacturer is the substring after " by " if present in the item name,
otherwise NULL. num_colours is unknown from this source, so all values are NULL.
"""

import sqlite3
import json

DB = '/Users/bruno/Life/sims2.db'
PACK_ID = 2

# Map each item to its source URL.
SOURCE_URLS = {
    'Comfort': 'https://strategywiki.org/wiki/The_Sims_2:_University/Comfort',
    'Surfaces': 'https://strategywiki.org/wiki/The_Sims_2:_University/Surfaces',
    'Decoration': 'https://strategywiki.org/wiki/The_Sims_2:_University/Decoration',
    'Plumbing': 'https://strategywiki.org/wiki/The_Sims_2:_University/Plumbing',
    'Appliances': 'https://strategywiki.org/wiki/The_Sims_2:_University/Appliances',
    'Electronics': 'https://strategywiki.org/wiki/The_Sims_2:_University/Electronics',
    'Lighting': 'https://strategywiki.org/wiki/The_Sims_2:_University/Lighting',
    'Hobbies': 'https://strategywiki.org/wiki/The_Sims_2:_University/Hobbies',
    'Miscellaneous': 'https://strategywiki.org/wiki/The_Sims_2:_University/Miscellaneous',
    'Other': 'https://strategywiki.org/wiki/The_Sims_2:_University/Other',
}


def manuf(name: str):
    if ' by ' in name:
        return name.split(' by ', 1)[1].strip()
    return None


# (category, subcategory, name, description, cost, motives, skills, num_colours)
items = [
    # ---- Comfort ----
    ('Comfort', 'Dining Chairs', 'AOD Dining Chair',
     None, 320, {'Comfort': 4}, None, None),
    ('Comfort', 'Dining Chairs', 'Mysteriously Medieval Dining Chair',
     None, 950, {'Comfort': 7, 'Environment': 2}, None, None),
    ('Comfort', 'Living Chairs', 'Wornable Easy Chair',
     None, 180, {'Comfort': 7}, None, None),
    ('Comfort', 'Living Chairs', 'Tushugger Cushy Chair',
     None, 380, {'Comfort': 7}, None, None),
    ('Comfort', 'Living Chairs', 'Retro Overeasy Eggseater',
     None, 620, {'Comfort': 7}, None, None),
    ('Comfort', 'Living Chairs', 'Magnificently Medieval Armchair',
     None, 1000, {'Comfort': 9, 'Environment': 2}, None, None),
    ('Comfort', 'Recliners', 'Retro Overeasy Eggseater Recliner',
     None, 640, {'Comfort': 7, 'Environment': 2}, None, None),
    ('Comfort', 'Sofas and Loveseats', 'Really Distressed Loveseat by Club Distress',
     None, 165, {'Comfort': 5, 'Energy': 2}, None, None),
    ('Comfort', 'Sofas and Loveseats', 'Wornable Sofa',
     None, 195, {'Comfort': 5, 'Energy': 2}, None, None),
    ('Comfort', 'Sofas and Loveseats', 'Retro Bodacious Loveseat',
     None, 615, {'Comfort': 7, 'Energy': 2}, None, None),
    ('Comfort', 'Sofas and Loveseats', 'Masterfully Medieval Sofa',
     None, 840, {'Comfort': 8, 'Energy': 2}, None, None),
    ('Comfort', 'Sofas and Loveseats', 'Mediocre Medieval Loveseat',
     None, 1350, {'Comfort': 8, 'Energy': 2}, None, None),
    ('Comfort', 'Beds', "Flowin' Protozoan Single Bed",
     'The award winning designer Herman Hipee had this to say about his latest creation: "We were all one-celled  organisms once, but then we evolved, man, and now we\'ve got busses and cars and space capsules, and no one knows where the at is at anymore, and I just want to get back to that place where things flowed, man,  where I could just be one instead of many, diggit?"',
     520, {'Comfort': 3, 'Energy': 3}, None, None),
    ('Comfort', 'Beds', "Flowin' Protozoan Double Bed",
     'When asked how the double version of his famous single bed meshed with his philosophy, Herman Hippee quipped: "Being a single-celled organism gets lonely.  Sometimes you\'ve got to merge, man." Hipee then pulled the covers over his head and spent the rest of the day impersonating an amoeba.',
     620, {'Comfort': 2, 'Energy': 3}, None, None),
    ('Comfort', 'Beds', 'Maturely Medieval Single Bed',
     "Designer Anne Tee Di'Luvian says that your royal prince or princess will dream great adventures of dragons, damsels in distress, and knights in shining armor whilst sleeping comfortably in this bed of the finest wood and wrought iron frame.",
     1100, {'Comfort': 5, 'Energy': 6}, None, None),
    ('Comfort', 'Beds', 'Majestically Medieval Double Bed',
     "After a day of slaying dragons, managing the royal household, and holding festive banquets, your Sims will sleep comfortably in this richly appointed bed from designer Anne Tee Di'Luvian. The wood is heavy timber and richly carved, the iron is wrought, and the sheer canopy will not suppress the frivolity of the Knight and his Lady jousting!",
     3400, {'Comfort': 8, 'Energy': 8}, None, None),

    # ---- Surfaces ----
    ('Surfaces', 'Counters', 'Locker Room CounterFeet',
     None, 90, None, 'Cleaning', None),
    ('Surfaces', 'Counters', 'Way Coolinary Countertop',
     None, 410, None, 'Cleaning', None),
    ('Surfaces', 'Counters', 'Industrial Steelate Counter',
     None, 560, None, 'Cleaning', None),
    ('Surfaces', 'Counters', 'Club Room Countertop',
     None, 600, None, 'Cleaning', None),
    ('Surfaces', 'Counters', 'Cafeteria-Style Steelate Counter Island',
     None, 810, None, 'Cleaning', None),
    ('Surfaces', 'Counters', 'Way Coolinary Island',
     None, 810, None, 'Cleaning', None),
    ('Surfaces', 'Tables', 'Mini-Disco Dinette Table',
     None, 255, None, None, None),
    ('Surfaces', 'Tables', 'Myne Cafeteria Table',
     None, 380, None, None, None),
    ('Surfaces', 'Tables', 'AOD Disco Dining Table',
     None, 755, None, None, None),
    ('Surfaces', 'Tables', 'Merry-Making Dining Table',
     None, 1025, None, None, None),
    ('Surfaces', 'End Tables', 'Blooms & Boomers End Table',
     None, 120, None, None, None),
    ('Surfaces', 'End Tables', 'Modest Medieval End Table',
     None, 355, None, None, None),
    ('Surfaces', 'Coffee Tables', 'Psychedelic SimAtri Coffee Table',
     None, 145, None, None, None),
    ('Surfaces', 'Miscellaneous', 'Cornerstone Veritable Vanity',
     'The vanity a new object introduced in The Sims 2: University. It actually works similar to any mirror, with a few special interactions. Not only can your Sims use it to Change Appearance like they can with mirrors, but the Makeover interaction allows your Sim to change the appearance of other Sims, including NPCs and Townies.',
     1200, None, None, None),

    # ---- Decoration ----
    ('Decoration', 'Wall Hangings', 'Fists of Bunny Poster',
     None, 45, {'Environment': 1}, None, None),
    ('Decoration', 'Wall Hangings', "It's Reggae, Mon Poster",
     None, 45, {'Environment': 1}, None, None),
    ('Decoration', 'Wall Hangings', 'Revolutionary Rebellion Poster',
     None, 45, {'Environment': 1}, None, None),
    ('Decoration', 'Wall Hangings', 'Space Oddity',
     None, 50, {'Environment': 1}, None, None),
    ('Decoration', 'Wall Hangings', 'SimCity Championship Roster 1984-85 Season Poster',
     None, 55, {'Environment': 1}, None, None),
    ('Decoration', 'Wall Hangings', 'The Truth Is Somewhere',
     None, 55, {'Environment': 1}, None, None),
    ('Decoration', 'Wall Hangings', 'Surfing the Universe Poster',
     None, 59, {'Environment': 1}, None, None),
    ('Decoration', 'Wall Hangings', 'Don Meswitthis Bunny Pennant',
     None, 65, {'Environment': 1}, None, None),
    ('Decoration', 'Wall Hangings', 'Fighting Llamas Pennant',
     None, 65, {'Environment': 1}, None, None),
    ('Decoration', 'Wall Hangings', 'Fighting Llamas Tri-Pennant Combo',
     None, 65, {'Environment': 1}, None, None),
    ('Decoration', 'Wall Hangings', 'Fighting Piranhas Tri-Pennant Combo',
     None, 65, {'Environment': 1}, None, None),
    ('Decoration', 'Wall Hangings', "Stick 'Em Up Bulletin Board",
     None, 75, {'Environment': 1}, None, None),
    ('Decoration', 'Wall Hangings', 'We Call It Football Limited Edition Prints',
     None, 75, {'Environment': 1}, None, None),
    ('Decoration', 'Wall Hangings', 'Simgreek Letter Sign – Cham',
     None, 100, {'Environment': 1}, None, None),
    ('Decoration', 'Wall Hangings', 'Simgreek Letter Sign – Hoh',
     None, 100, {'Environment': 1}, None, None),
    ('Decoration', 'Wall Hangings', 'Simgreek Letter Sign – Urele',
     None, 100, {'Environment': 1}, None, None),
    ('Decoration', 'Wall Hangings', 'Simgreek Letter Sign – Annya',
     None, 100, {'Environment': 1}, None, None),
    ('Decoration', 'Wall Hangings', 'Simgreek Letter Sign – Fruhm',
     None, 100, {'Environment': 1}, None, None),
    ('Decoration', 'Wall Hangings', 'Simgreek Letter Sign – Nagard',
     None, 100, {'Environment': 1}, None, None),
    ('Decoration', 'Wall Hangings', 'Simgreek Letter Sign – Oresha',
     None, 100, {'Environment': 1}, None, None),
    ('Decoration', 'Wall Hangings', 'Simgreek Letter Sign – Var',
     None, 100, {'Environment': 1}, None, None),
    ('Decoration', 'Wall Hangings', 'Rugged Llamas of the North Souvenir Rugby Jersey',
     None, 115, {'Environment': 1}, None, None),
    ('Decoration', 'Sculpture', 'Blossoming Heart',
     None, 485, {'Environment': 4}, None, None),
    ('Decoration', 'Sculpture', 'Fallorayne Fountain',
     'Not only can Sims view this fountain for Fun, they can also add soap as a prank, which causes it to foam up.',
     625, {'Environment': 10, 'Fun': 3}, None, None),
    ('Decoration', 'Sculpture', 'Spaceship Spacious Fountain',
     None, 6250, {'Environment': 10, 'Fun': 3}, None, None),
    ('Decoration', 'Mirrors', 'Deceptico Piano Glass',
     None, 580, {'Environment': 3}, 'Charisma', None),

    # ---- Plumbing ----
    ('Plumbing', 'Showers and Tubs', 'Strut Your Stuff Communal Shower',
     None, 425, {'Hygiene': 7}, 'Mechanical', None),

    # ---- Appliances ----
    ('Appliances', 'Cooking', 'ShinyTyme Cooktop',
     "With this particular stove, you can only cook stovetop food. Anything that needs cooking in the oven will be unavailable. Although this stove can be placed and used on any type of lot, where it's been placed will affect how it operates and what interactions are available. When placed on any college dorm or community lot, an NPC Cafeteria Worker will automatically show up every day and work on the stove between 6am and 11pm, serving group meals.",
     900, {'Hunger': 10}, None, None),
    ('Appliances', 'Refrigerators', 'MMM Mini Fridge',
     "The mini fridge is a little different to other refrigerators in The Sims 2. For a start, it has smaller food capacity, and it fits under countertops. Ideally, it should only be used for cold, toaster oven, and microwave food, and it can't be used to get baby bottles. Items can be placed on top of the mini fridge, including microwaves, and Sims can also prepare meals on top of it.",
     350, {'Hunger': 10}, None, None),
    ('Appliances', 'Refrigerators', 'Wornable Fridge',
     None, 375, {'Hunger': 10}, None, None),

    # ---- Electronics ----
    ('Electronics', 'Games', 'A-maz-ing Matey!',
     'It costs §1 every time a Sim plays this arcade game. Other Sims can watch for Fun and Social.',
     1050, {'Fun': 6}, None, None),
    ('Electronics', 'Games', 'Pimp Viking 3D Arcade Game',
     None, 1050, {'Fun': 6}, None, None),
    ('Electronics', 'Games', 'Wrath of Sack Man Pinball',
     None, 1750, {'Fun': 10, 'Environment': 2}, None, None),

    # ---- Lighting ----
    ('Lighting', 'Table Lamps', 'Flickering Mercenary Table Lamp',
     None, 195, {'Environment': 1}, None, None),
    ('Lighting', 'Floor Lamps', 'Circle of Light Friendship Lamp',
     None, 215, {'Environment': 1}, None, None),
    ('Lighting', 'Floor Lamps', 'Shining Knight Standing Lamp',
     None, 315, {'Environment': 2}, None, None),
    ('Lighting', 'Wall Lamps', 'Blinding Soldier Wall Lamp',
     None, 230, {'Environment': 1}, None, None),
    ('Lighting', 'Hanging Lamps', 'Orbs of Connectedness Ceiling Lamp',
     None, 180, {'Environment': 1}, None, None),

    # ---- Hobbies ----
    ('Hobbies', 'Creativity', 'Simbic Bisectaur Bass',
     None, 1800, {'Fun': 10, 'Environment': 2}, 'Creativity', None),
    ('Hobbies', 'Creativity', 'Superflux Uber UV Guitar',
     None, 2500, {'Fun': 10, 'Environment': 3}, 'Creativity', None),
    ('Hobbies', 'Creativity', 'Downbeat Kit',
     None, 3100, {'Fun': 10, 'Environment': 3}, 'Creativity', None),
    ('Hobbies', 'Knowledge', 'Dahlen Library Bookcases',
     None, 700, {'Fun': 1}, 'Cooking, Mechanical, Cleaning', None),
    ('Hobbies', 'Exercise', 'Exerto Free Press Exercise Machine',
     None, 900, {'Fun': 1, 'Environment': 2}, 'Body', None),
    ('Hobbies', 'Exercise', 'Exerto Butterfly Exercise Machine',
     None, 900, {'Fun': 1, 'Environment': 2}, 'Body', None),
    ('Hobbies', 'Exercise', 'Exerto Leg Extension Exercise Machine',
     None, 900, {'Fun': 1, 'Environment': 2}, 'Body', None),
    ('Hobbies', 'Exercise', "Fearless Flyin' 4000 Treadmill",
     'The treadmill is a new type of workout equipment that comes with University, but it essentially functions the same as the other exercise equipment.',
     2250, {'Fun': 5, 'Environment': 2}, 'Body', None),
    ('Hobbies', 'Recreation', 'Corner Pocket Pool Table',
     "The pool table is a new object introduced in University. Sims can play alone or with other Sims, up to 3. The pool table comes with a new hidden Pool skill, which determines who wins. Playing pool provides Fun, and if playing with others, also gives Social. Sims can also perform trick shots; how well they are performed depends on the Sim's Pool skill. Sims can hustle each other for money, but winning has a negative impact on the Sims' relationship.",
     1800, {'Fun': 10}, None, None),

    # ---- Miscellaneous ----
    ('Miscellaneous', 'Dressers', 'Groovy Dresser by Keen Co.',
     None, 425, {'Environment': 4}, None, None),
    ('Miscellaneous', 'Dressers', "Fusty Hors D'oeuvres Gym Lockers",
     None, 700, {'Environment': 4}, None, None),
    ('Miscellaneous', 'Party', 'Fruit Punch Barrel',
     'This item is good to have when a Sports Party is taking place. Child Sims or older can drink from a cup, or from the tap.',
     145, {'Hunger': 1, 'Fun': 6}, None, None),
    ('Miscellaneous', 'Party', 'Stack-O-Flames Bonfire',
     "Bonfires must be placed outside but won't set other objects on fire. Teens or older can get the fire going. Once the bonfire has been lit, it burns for 3 hours. Sims can stand around it to gain Fun and Social. They can also roast marshmallows, tell each other stories, and dance around the fire. Once the fire has burnt out, it needs to be cleaned up.",
     245, {'Environment': 10}, None, None),
    ('Miscellaneous', 'Party', 'White Rabbit Nirvana Blower',
     'Child or older Sims can use this new bubble blower object. When using it, Sims will float. Up to 4 Sims can use it at a time. The bubbles that are produced have different colours.',
     1720, {'Comfort': 6, 'Fun': 8}, None, None),
    ('Miscellaneous', 'Miscellaneous', 'Skimmer Securities Ceiling Sprinkler',
     'Sprinklers are a handy new object to have on any lot. If a fire breaks out, the sprinkler will extinguish it if in range. It does, however, create puddles. Sims can pull a prank with the sprinkler by holding an lighter underneath it, setting it off. Rival college mascots like to perform this prank. Getting wet from the sprinklers reduces Fun, Comfort, Hygiene and Energy.',
     245, None, None, None),

    # ---- Other (personal inventory + community lot + career rewards) ----
    # Personal inventory objects (sold via gadget kiosk, not Buy Mode catalogue, but they are buy-mode-style purchasable objects with prices). Keep them.
    ('Other', 'Personal Inventory', 'NOVIN 2680 Cellular Phone',
     "Sims can either Text or Call each other using the cell phone. Texting does increase Fun and Social, but the message isn't sent to a specific Sim, so no relationship points are gained. The cell phone more-or-less works like any other phone, and it can be used anywhere, whether at home or on community lots.",
     149, None, None, None),
    ('Other', 'Personal Inventory', 'Cozmo MP3 Player',
     'To use the music player, all interactions must be selected through the Sim themself. Sims can listen to music, and switch to any of the stations.',
     195, None, None, None),
    ('Other', 'Personal Inventory', 'LeTournament Decahedron XS',
     'This handheld game console can be played alone or with another Sim who is also carrying their own device. The other Sim will always accept. All Townie Sims carry this device.',
     245, None, None, None),
    # Community lot objects
    ('Other', 'Community Lot - Appliances', 'Impresso Espress-O-Matic',
     'Sims can order coffee for §5. Drinking coffee satisfies Hunger but depletes Bladder. Sims can also work the expresso machine for extra cash.',
     1495, None, None, None),
    ('Other', 'Community Lot - Electronics', 'Sellafone Gadget Kiosk',
     'Sims can purchase the three new personal inventory objects from this kiosk: the cellphone, handheld games console, and music player.',
     2500, {'Fun': 4, 'Environment': 7}, None, None),
    ('Other', 'Community Lot - Miscellaneous', 'Way Coolinary Fluid Island Bar',
     None, 1850, {'Fun': 3}, None, None),
    # Aspiration reward (price is reward points, not simoleons -> leave cost NULL)
    ('Other', 'Aspiration Reward', "Genuine Buck's Famous Counterfeiting Machine",
     "With this machine, teens or older Sims can counterfeit their own money. It does come with risks though. There's a chance the machine can catch fire whilst using it, but there's also a risk that the police will show up and fine your Sim a hefty §2,000 and confiscate the machine. To get the money, your Sim must crank the machine and then collect the money.",
     None, None, None, None),
    # Career reward objects (unlocked by reaching career levels, not bought; price unknown)
    ('Other', 'Career Reward', "Dr. Vu's Automated Cosmetic Surgeon",
     'Unlocked by reaching Show Business career level 6.',
     None, None, None, None),
    ('Other', 'Career Reward', 'Laganaphyllis Simnovorii',
     'Unlocked by reaching Natural Scientist career level 6. The "Cow Plant." It eats neighbors who try to take the cake on its tongue. After it eats someone, you can milk it for an elixir that adds 5 days to a Sim\'s life.',
     None, None, None, None),
    ('Other', 'Career Reward', 'Luminous Pro Antique Camera',
     'Unlocked by reaching Artist career level 5.',
     None, None, None, None),
    ('Other', 'Career Reward', 'Resurrect-O-Nomitron',
     'Unlocked by reaching Paranormal career level 5. Provides a direct line to the Grim Reaper to bring Sims back from the beyond.',
     None, None, None, None),
]


def run():
    conn = sqlite3.connect(DB, timeout=30)
    conn.execute("PRAGMA busy_timeout = 30000")
    cur = conn.cursor()

    for cat, subcat, name, desc, cost, motives, skills, colours in items:
        mfr = manuf(name)
        url = SOURCE_URLS.get(cat)
        cur.execute(
            "INSERT INTO items (pack_id, category, subcategory, name, manufacturer, "
            "description, cost_simoleons, motives, skills_increased, num_colours, source_url) "
            "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (
                PACK_ID,
                cat,
                subcat,
                name,
                mfr,
                desc,
                cost,
                json.dumps(motives) if motives else None,
                skills,
                colours,
                url,
            ),
        )

    conn.commit()
    n = cur.execute(
        "SELECT count(*) FROM items WHERE pack_id = ?", (PACK_ID,)
    ).fetchone()[0]
    by_cat = cur.execute(
        "SELECT category, count(*) FROM items WHERE pack_id = ? GROUP BY category ORDER BY category",
        (PACK_ID,),
    ).fetchall()
    conn.close()
    print(f"Inserted {len(items)}, pack {PACK_ID} total: {n}")
    for c, k in by_cat:
        print(f"  {c}: {k}")


if __name__ == '__main__':
    run()
