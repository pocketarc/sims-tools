PRAGMA journal_mode = WAL;
PRAGMA busy_timeout = 30000;

CREATE TABLE packs (
  id INTEGER PRIMARY KEY,
  name TEXT NOT NULL UNIQUE,
  type TEXT NOT NULL CHECK (type IN ('base', 'expansion', 'stuff')),
  release_year INTEGER,
  release_date TEXT
);

CREATE TABLE items (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  pack_id INTEGER NOT NULL,
  category TEXT,
  subcategory TEXT,
  name TEXT NOT NULL,
  manufacturer TEXT,
  description TEXT,
  cost_simoleons INTEGER,
  motives TEXT,
  skills_increased TEXT,
  num_colours INTEGER,
  source_url TEXT,
  FOREIGN KEY(pack_id) REFERENCES packs(id)
);

CREATE INDEX idx_items_pack ON items(pack_id);
CREATE INDEX idx_items_category ON items(category);
CREATE INDEX idx_items_name ON items(name);

INSERT INTO packs (id, name, type, release_year, release_date) VALUES
  (1,  'The Sims 2',                                          'base',      2004, '2004-09-14'),
  (2,  'The Sims 2: University',                              'expansion', 2005, '2005-03-01'),
  (3,  'The Sims 2: Nightlife',                               'expansion', 2005, '2005-09-13'),
  (4,  'The Sims 2: Holiday Party Pack',                      'stuff',     2005, '2005-11-08'),
  (5,  'The Sims 2: Open for Business',                       'expansion', 2006, '2006-03-02'),
  (6,  'The Sims 2: Family Fun Stuff',                        'stuff',     2006, '2006-04-13'),
  (7,  'The Sims 2: Glamour Life Stuff',                      'stuff',     2006, '2006-08-31'),
  (8,  'The Sims 2: Pets',                                    'expansion', 2006, '2006-10-17'),
  (9,  'The Sims 2: Happy Holiday Stuff',                     'stuff',     2006, '2006-11-07'),
  (10, 'The Sims 2: Seasons',                                 'expansion', 2007, '2007-03-01'),
  (11, 'The Sims 2: Celebration! Stuff',                      'stuff',     2007, '2007-04-03'),
  (12, 'The Sims 2: H&M Fashion Stuff',                       'stuff',     2007, '2007-06-05'),
  (13, 'The Sims 2: Bon Voyage',                              'expansion', 2007, '2007-09-04'),
  (14, 'The Sims 2: Teen Style Stuff',                        'stuff',     2007, '2007-11-06'),
  (15, 'The Sims 2: FreeTime',                                'expansion', 2008, '2008-02-26'),
  (16, 'The Sims 2: Kitchen & Bath Interior Design Stuff',    'stuff',     2008, '2008-04-15'),
  (17, 'The Sims 2: IKEA Home Stuff',                         'stuff',     2008, '2008-06-24'),
  (18, 'The Sims 2: Apartment Life',                          'expansion', 2008, '2008-08-26'),
  (19, 'The Sims 2: Mansion & Garden Stuff',                  'stuff',     2008, '2008-11-04');
