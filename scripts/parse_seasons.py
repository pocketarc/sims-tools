"""Parse Sims 2 Seasons GameFAQs HTML and extract buy-mode items."""
import json
import re
import sys
from pathlib import Path
from bs4 import BeautifulSoup

BASE_URL = "https://gamefaqs.gamespot.com/pc/936904-the-sims-2-seasons/faqs/79415/"

# (file, category, subsections_dict_or_None)
# category = top-level Buy Mode category
# If subsections is None, use the in-page h3/h4 for tracing
PAGES = [
    ("/tmp/seasons_comfort_html.html", "Comfort", "comfort"),
    ("/tmp/seasons_surfaces_html.html", "Surfaces", "surfaces"),
    ("/tmp/seasons_decorative_html.html", "Decorative", "decorative"),
    ("/tmp/seasons_plumbing_html.html", "Plumbing", "plumbing"),
    ("/tmp/seasons_appliances_html.html", "Appliances", "appliances"),
    ("/tmp/seasons_lighting_html.html", "Lighting", "lighting"),
    ("/tmp/seasons_hobbies_html.html", "Hobbies", "hobbies"),
    ("/tmp/seasons_misc_html.html", "Miscellaneous", "miscellaneous-buy-mode"),
    ("/tmp/seasons_garden_html.html", "Garden Center", "garden-center"),
    ("/tmp/seasons_community_html.html", "Community Lot Objects", "community-lot-objects"),
]


def parse_price(text):
    m = re.search(r"§\s*([\d,]+)", text)
    if not m:
        return None
    return int(m.group(1).replace(",", ""))


def parse_motives(text):
    """Pull motive/need lines from a string like 'Comfort: 8\nEnergy: 2'."""
    motives = {}
    # Match Name: value (value can be negative)
    for m in re.finditer(r"([A-Za-z+]+(?:\s+[A-Za-z+]+)?)\s*:\s*(-?\d+)", text):
        key = m.group(1).strip()
        val = int(m.group(2))
        # Filter to only known motive/need names
        if key in {
            "Hunger", "Comfort", "Hygiene", "Bladder", "Energy",
            "Fun", "Social", "Environment",
        }:
            motives[key] = val
    return motives or None


SKILL_NAMES = {
    "Cooking", "Mechanical", "Charisma", "Body", "Logic", "Creativity",
    "Cleaning",
}


def parse_skills(text):
    """Pull skill increases. Matches '+Body' or 'Body skill' patterns."""
    skills = []
    for m in re.finditer(r"\+\s*([A-Z][a-zA-Z]+)", text):
        name = m.group(1)
        if name in SKILL_NAMES:
            skills.append(name)
    if not skills:
        return None
    return ", ".join(skills)


def count_colours(item_html):
    """Count unique image variations under the table. Tighten by counting
    distinct img tags inside the imagery <td>."""
    soup = BeautifulSoup(item_html, "html.parser")
    imgs = soup.find_all("img")
    return len(imgs) if imgs else 1


def parse_manufacturer(name):
    """If name contains 'by X' or 'from X', return (clean_name, mfr).
    Otherwise (name, None)."""
    # 'X by Y'  or 'X from Y'
    m = re.search(r"\s+by\s+(.+)$", name)
    if m:
        return name, m.group(1).strip()
    m = re.search(r"\s+from\s+(.+)$", name)
    if m:
        return name, m.group(1).strip()
    return name, None


def parse_page(filepath, category):
    """Yield item dicts from a single page HTML file."""
    html = Path(filepath).read_text()
    soup = BeautifulSoup(html, "html.parser")

    # Find the content area containing the tables
    tables = soup.find_all("table", class_="ffaq")

    # We don't track subcategory (per task)
    for table in tables:
        rows = table.find_all("tr")
        if len(rows) < 4:
            continue

        # Row 0: name in <strong>
        name_strong = rows[0].find("strong")
        if not name_strong:
            continue
        name_raw = name_strong.get_text(strip=True)

        # Row 1: price like §XXX
        price_text = rows[1].get_text(strip=True)
        cost = parse_price(price_text)

        # Row 2: images (count them)
        imgs = rows[2].find_all("img")
        num_colours = len(imgs) if imgs else 1

        # Row 3: description (verbatim)
        desc = rows[3].get_text(strip=True)

        # Row 4 (optional): motives/skills (in bold)
        motives = None
        skills = None
        if len(rows) >= 5:
            motive_text = rows[4].get_text(separator="\n", strip=True)
            motives = parse_motives(motive_text)
            skills = parse_skills(motive_text)

        name, mfr = parse_manufacturer(name_raw)

        yield {
            "category": category,
            "subcategory": None,
            "name": name,
            "manufacturer": mfr,
            "description": desc,
            "cost_simoleons": cost,
            "motives": motives,
            "skills_increased": skills,
            "num_colours": num_colours,
        }


def main():
    all_items = []
    for path, category, slug in PAGES:
        url = BASE_URL + slug
        for item in parse_page(path, category):
            item["source_url"] = url
            all_items.append(item)

    # Filter: must be buy mode
    # We've already excluded doors/windows/walls/floors pages.
    # In Garden Center, exclude greenhouse walls/roofs/doors and dirt patches.
    BUILD_KEYWORDS = (
        "Greenhouse Wall", "Greenhouse Roof", "Greenhouse Door",
        "Failed Fence",
    )
    filtered = [i for i in all_items if not any(kw in i["name"] for kw in BUILD_KEYWORDS)]

    print(json.dumps(filtered, indent=2, ensure_ascii=False))
    print(f"\n=== TOTAL: {len(filtered)} items ===", file=sys.stderr)


if __name__ == "__main__":
    main()
