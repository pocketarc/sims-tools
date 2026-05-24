# Sims 2 modding toolkit

Two things in this repo:

1. **Items database**: SQLite catalog of every buy-mode item in The Sims 2 and its 18 expansion/stuff packs (1,419 items, 100% description coverage).
2. **Career toolkit**: extract EA careers, author new ones, build `.package` mods you drop into the game's `Downloads/` folder.

Both share `sims2_dbpf.py`, a pure-Python DBPF/QFS parser for the Legacy Collection's binary formats.

---

## Items database

Built from web FAQ guides plus direct extraction of `.package` files from the Legacy Collection install.

### Files

```
sims2.db                       database (1,419 items, 19 packs)
sims2.html                     static HTML view
sims2.xml + sims2.xsl          data + XSLT view with live filter
sims2_dbpf.py                  DBPF / QFS parser (shared with the career toolkit)
sims2_extract_all.py           walks packages, dumps catalog JSON
sims2_reconcile.py             exact-name match + backfill
sims2_reconcile_fuzzy.py       fuzzy-name match for typo cases
sims2_export_html.py           DB -> sims2.html
sims2_export_xml.py            DB -> sims2.xml
schema.sql                     schema + pack metadata
data/sims2_catalog.json        extracted catalog (rebuilt by sims2_extract_all.py)
scripts/                       one-shot ingestion scripts (kept for reference)
```

### Schema

`packs`: `id`, `name`, `type` (base / expansion / stuff), `release_year`, `release_date`.

`items`: `id`, `pack_id`, `category`, `subcategory`, `name`, `manufacturer`, `description`, `cost_simoleons`, `motives` (JSON), `skills_increased`, `num_colours`, `source_url`.

Categories are normalized to one of: Comfort, Surfaces, Appliances, Electronics, Plumbing, Decorative, Lighting, Hobbies, Miscellaneous, Pet, Vehicles, Garden Center, Children, Community Lot, Shopping, Other.

### Browsing

Two viewers are bundled, both generated from the DB.

`sims2.html` is a single static HTML file. Open it in any browser, no setup. Regenerate with `python3 sims2_export_html.py`.

`sims2.xml` plus `sims2.xsl` is the same view split into pure data (XML) and presentation (XSLT). The browser applies the XSLT client-side, so the XML stays clean and the XSL holds all CSS / JS / layout. The XSL also adds a live filter box for searching across name, manufacturer, and description. Regenerate the XML with `python3 sims2_export_xml.py`; edit `sims2.xsl` to change the rendering.

Every modern browser blocks XSLT from `file://` URLs (cross-origin restriction), so opening `sims2.xml` by double-clicking won't work in Chrome, Firefox, or Safari. Serve it over HTTP instead:

```
cd ~/htdocs/sims2 && python3 -m http.server 8080
```

Then visit http://localhost:8080/sims2.xml. The XSLT transform runs and the page renders.

Items in either view are grouped by pack then by category, with a top TOC for jumping between packs. The XML view additionally accepts `?q=foo` in the URL to pre-fill the search.

### Querying

```sql
-- Every item by Well Bred and Co.
SELECT name, cost_simoleons FROM items
WHERE manufacturer = 'Well Bred and Co.';

-- Items per pack
SELECT p.name, COUNT(i.id) AS n
FROM packs p LEFT JOIN items i ON p.id = i.pack_id
GROUP BY p.id ORDER BY n DESC;

-- Cheapest Comfort items that also grant a skill
SELECT name, cost_simoleons, skills_increased FROM items
WHERE category = 'Comfort' AND skills_increased IS NOT NULL
ORDER BY cost_simoleons LIMIT 20;
```

### Rebuilding from package files

Requires the Sims 2 Legacy Collection installed at the path hardcoded near the top of `sims2_extract_all.py` (defaults to `~/Downloads/The Sims 2 Legacy Collection`). Pass a different path as `argv[2]` to override.

```
python3 sims2_extract_all.py             # writes data/sims2_catalog.json
python3 sims2_reconcile.py --apply       # phase 1: exact-name match
python3 sims2_reconcile_fuzzy.py --apply # phase 2: fuzzy name match
```

Both reconcilers default to dry-run (no `--apply`).

### How it was built

Two phases.

**Phase 1: web FAQ ingestion.** 19 sub-agents (one per pack) walked GameFAQs, Fandom, and StrategyWiki guides, parsed out items, and inserted rows. Coverage was uneven. Packs with full warfreak or PurpleNightOwl FAQs got everything. Packs sourced from StrategyWiki got prices and motives but no descriptions, because StrategyWiki only carries stat tables. Sub-agents disagreed on category naming, schema choices for motives (dict vs list), and which items belonged in which pack. A reconciliation pass cleaned up category casing (Decoration, Decorative, and Deco merged into one) and removed cross-pack duplicates (the 2005 Holiday Party Pack got most of its content again in the 2006 Happy Holiday Stuff reissue).

**Phase 2: package extraction.** The Legacy Collection's `.package` files use the DBPF binary format with QFS-compressed resources. `sims2_dbpf.py` parses both. The catalog data lives in two resource types per object: CTSS (in-game name and description, per language) and OBJD (price, GUID, motive deltas). `sims2_extract_all.py` walks all 16 catalog packages, deduplicates objects by GUID, and writes `data/sims2_catalog.json` (3,073 unique objects). `sims2_reconcile.py` matches catalog entries to DB rows by normalized name and backfills `description`. `sims2_reconcile_fuzzy.py` handles typo-level mismatches via `difflib` similarity plus a price tiebreaker. The final handful got manual mappings.

Final field coverage: 100% descriptions, 99.6% cost (the 6 NULLs are reward / unlock items with no Simoleon price, which is correct), 72% motives, 34% manufacturer, 25% num_colours.

### Known gaps

- `num_colours` is mostly NULL. The DBPF parser counts MMAT and GZPS resources per object as a heuristic, but the FourCC ID I used for MMAT is probably wrong, so most counts came out as zero. The few non-NULL values came from FAQ sources. A future pass could fix the ID against the Sims wiki reference and bring coverage up.
- Four Kitchen & Bath items have FAQ-sourced descriptions instead of catalog-sourced ones. The Legacy Collection doesn't bundle Kitchen & Bath, IKEA Home Stuff, Celebration! Stuff, or H&M Fashion Stuff. Items from those packs were ingested only via web FAQs and aren't reachable from the package extraction path.
- A handful of items (mostly the Pets pack) have `motives` stored as a JSON list of names without values (`["Comfort", "Energy"]`) instead of a dict (`{"Comfort": 5, "Energy": 1}`). The HTML viewer handles both shapes, but any custom query that parses the JSON needs to handle both.
- The Legacy Collection's 16 pack directories (Base, EP1-EP9, SP1-SP7) don't map cleanly to the 18 historical Sims 2 packs. SP1-SP7 catalog files add zero new GUIDs over the EP files. The EP folders carry stuff pack content directly. SP3 (Happy Holiday), SP8 (IKEA), and SP9 (Mansion & Garden) numbering exists, but the content of each is either bundled into an EP or absent.

### Sources

In-game catalog text and prices come from the Legacy Collection install. FAQ-sourced data uses guides linked per row in `items.source_url`. The main sources are GameFAQs item lists by warfreak and PurpleNightOwl, Fandom's `List_of_buy_mode_objects_in_The_Sims_2:_<Pack>` wiki pages, and StrategyWiki category pages.

### Coverage by pack

```
                                              items  with_desc  with_price
The Sims 2                                    310    310        310
The Sims 2: University                        93     93         93
The Sims 2: Nightlife                         117    117        117
The Sims 2: Holiday Party Pack                39     39         39
The Sims 2: Open for Business                 92     92         92
The Sims 2: Family Fun Stuff                  38     38         38
The Sims 2: Glamour Life Stuff                31     31         31
The Sims 2: Pets                              105    105        105
The Sims 2: Happy Holiday Stuff               24     24         24
The Sims 2: Seasons                           118    118        118
The Sims 2: Celebration! Stuff                35     35         35
The Sims 2: H&M Fashion Stuff                 15     15         15
The Sims 2: Bon Voyage                        104    104        104
The Sims 2: Teen Style Stuff                  39     39         39
The Sims 2: FreeTime                          21     21         21
The Sims 2: Kitchen & Bath                    40     40         40
The Sims 2: IKEA Home Stuff                   66     66         66
The Sims 2: Apartment Life                    96     96         96
The Sims 2: Mansion & Garden Stuff            36     36         36
```

---

## Career toolkit

Build custom careers for The Sims 2. The toolkit extracts every EA career as a JSON spec, then builds new `.package` files from spec folders. Start from any of the 51 extracted careers, tweak the spec, rebuild.

A career is a folder with one `spec.json` plus optional PNG icons. The builder overlays the spec onto a baseline EA template; anything the spec omits keeps the template's value.

### Files

```
sims2_make_career.py           build .package from a career folder
sims2_extract_careers.py       extract every EA career to data/extracted_careers/
sims2_pick_guid.py             pick a collision-free 32-bit GUID
CAREERS.md                     full authoring guide
data/templates/                EA-derived baseline templates
  adult.package                  Law Enforcement adult
  teen_elder.package             Law Enforcement teen/elder
  pet.package                    Pets Security
data/halloween_career/         reference career: a third-party Halloween mod
data/extracted_careers/        all 51 EA careers extracted as folders
data/known_guids.txt           cache of 11,649 EA OBJD GUIDs (collision check)
```

### Quick start

Build the Halloween reference career:

```bash
python3 sims2_make_career.py data/halloween_career
# -> data/halloween_career.package
```

Build any of the 51 extracted EA careers:

```bash
python3 sims2_make_career.py data/extracted_careers/base_athletic_adult
# -> data/extracted_careers/base_athletic_adult.package
```

Author a new career:

```bash
mkdir my_career
$EDITOR my_career/spec.json    # see CAREERS.md for the schema
python3 sims2_make_career.py my_career
# -> my_career.package
```

Install by dropping the `.package` into `~/Documents/EA Games/The Sims 2 Legacy Collection/Downloads/` and restarting the game.

### Inventory

EA shipped 51 careers across 6 expansions:

| Pack | Adult | Teen/Elder | Pet |
|---|---:|---:|---:|
| Base | 10 | 10 | — |
| University (EP1) | 4 | — | — |
| Open for Business (EP3) | 2 | — | — |
| Pets (EP4) | — | — | 3 |
| Seasons (EP5) | 6 | 6 | — |
| FreeTime (EP7) | 5 | 5 | — |

Nightlife (EP2), Bon Voyage (EP6), Apartment Life (EP8), Mansion & Garden (EP9), and the seven stuff packs ship no new careers; they re-distribute earlier packs' GUIDs.

The shorter (5-level) career ladder is shared between teens and elders in Sims 2's age model. We label it `TeenElder`.

### Auto-selected template

The builder picks a baseline from `data/templates/` based on `spec.age_range`:

| `age_range` | template |
|---|---|
| `Adult` | `adult.package` |
| `TeenElder` (or unset / anything else) | `teen_elder.package` |
| `Pet` | `pet.package` |

Templates ship the correct BCON names and structure per career type, which matters because the game reads BCONs by name. Override with `--template <path.package>` if you need a different baseline.

### Full guide

[CAREERS.md](CAREERS.md) covers the full `spec.json` schema, pet-career schema differences, the vehicle/outfit GUID reference, and the gotchas list.
