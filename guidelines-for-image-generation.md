# Guidelines for Image Generation

How to generate career icon assets for the Sims 2 mod, matching the base game's visual style.

## Asset structure

Each career directory needs these PNGs:

| File | Size | Use |
|------|------|-----|
| `small_a.png` | 14×14 | Small icon with frame |
| `small_b.png` | 14×14 | Small icon without frame |
| `medium.png` | 36×36 | Standard career UI icon |
| `white.png` | 24×24 | White silhouette (adult only) |
| `banner.png` | 120×27 (adult) / 120×31 (pet) | Four colour variants tiled horizontally |

Pet careers (`*_pet` directories) skip `white.png` and use the taller 120×31 banner.

## PNG format

Always save as TrueColorAlpha (DirectClass), not PaletteAlpha (PseudoClass). Palette PNGs render with a black background in-game.

```bash
magick input.png -define png:color-type=6 PNG32:output.png
```

Verify with:

```bash
magick identify -verbose output.png | grep -E "Class|Base type"
# Should show: Class: DirectClass, Base type: TrueColorAlpha
```

## Colour palette

Sampled from base game career icons:

| Use | Hex |
|-----|-----|
| Main navy (icon colour) | `#050671` |
| Frame border (small_a) | `#30399B` |
| Frame interior (small_a) | `#72A7DC` |
| Banner slot 2 fill (light blue) | `#AEBDFF` |
| Banner slot 3 fill (bright green) | `#43FF32` |
| Banner slot 3 outline (dark green) | `#029232` |
| Banner slot 4 fill (lighter blue) | `#CCD6FF` |

## Step 1: Clean the source image

Generated source images typically come on a cream background (`~#f5edE0`) with a Gemini sparkle watermark in the bottom-right corner.

```bash
SRC="input.png"
OUT="input-clean.png"
magick "$SRC" -alpha set -fuzz 18% -transparent "#f5edE0" \
  -fill "#050671" -colorize 100 \
  \( +clone -alpha extract -threshold 1% \
     -define connected-components:area-threshold=1000 \
     -define connected-components:mean-color=true \
     -connected-components 8 \) \
  -alpha off -compose CopyOpacity -composite \
  "$OUT"
```

This:
1. Makes cream pixels transparent (fuzz 18% catches slight variations).
2. Recolours visible pixels to the standard navy.
3. Drops connected components smaller than 1000 px, which removes the sparkle watermark and stray noise.

### When the source has interior cream fills

If the cream INSIDE the icon represents fills (e.g., line drawings where the cream peeks through the outline), don't blanket-transparent it. Flood fill from the four corners instead so only the exterior cream becomes transparent:

```bash
magick "$SRC" -alpha set -fuzz 18% \
  -fill none -draw "alpha 0,0 floodfill" \
  -draw "alpha 2047,0 floodfill" \
  -draw "alpha 0,2047 floodfill" \
  -draw "alpha 2047,2047 floodfill" \
  "$OUT"
```

For colour variants later, swap cream → slot fill colour with `-fuzz N -fill "#TARGET" -opaque "#CREAM"`.

## Step 2: medium.png (36×36)

```bash
magick clean.png -trim +repage -resize 36x36 \
  -background none -gravity center -extent 36x36 \
  -define png:color-type=6 PNG32:medium.png
```

The `-extent 36x36` pads to the standard canvas size. Without it, trimmed icons often end up non-square (e.g., 33×36), which causes visual inconsistency across careers.

If thin lines disappear at 36×36, dilate the alpha first:

```bash
magick clean.png -trim +repage \
  -channel A -morphology Dilate Disk:5 +channel \
  -fill "#050671" -colorize 100 \
  -resize 36x36 \
  -background none -gravity center -extent 36x36 \
  -define png:color-type=6 PNG32:medium.png
```

## Step 3: white.png (24×24, adult only)

The white icon is the medium with all RGB replaced by white. Alpha carries the shape:

```bash
magick medium.png -resize 24x24 -fill white -colorize 100 \
  -define png:color-type=6 PNG32:white.png
```

## Step 4: small_a.png and small_b.png (14×14)

### Frame template

The 14×14 frame is identical across every base game career:
- 12×12 frame box at (0,0)-(11,11)
- 1px navy border (`#30399B`), 10×10 light blue interior (`#72A7DC`)
- 2px drop shadow at the bottom-right (rows/cols 12-13)
- Icon area: 10×10 at (2,2)-(11,11)

Extract a clean template from any base game career:

```bash
magick base_law_enforcement_adult/small_a.png \
  -fill "#72A7DC" -draw "rectangle 2,2 11,11" \
  frame_template.png
```

### Icon at 10×10

Thin lines don't survive a raw downscale to 10×10. Dilate first:

```bash
magick clean.png -trim +repage \
  -channel A -morphology Dilate Disk:30 +channel \
  -fill "#050671" -colorize 100 \
  -resize 10x10 icon_10.png
```

For very detailed shapes (lots of thin lines packed close), you may need to simplify by removing entire features. See "Reducing detail for tiny icons" below.

### Composite

```bash
# small_a: frame + icon
magick frame_template.png icon_10.png \
  -gravity center -compose over -composite \
  -define png:color-type=6 PNG32:small_a.png

# small_b: icon on 14×14 transparent
magick -size 14x14 xc:none icon_10.png \
  -gravity center -compose over -composite \
  -define png:color-type=6 PNG32:small_b.png
```

## Step 5: banner.png

Layout: 4 slots × 30px wide. Icons at x = 3, 33, 63, 93 with 1px top padding.

Slot meaning (matches base game):
- Slot 0: faded outline (icon at 60% alpha)
- Slot 1: light blue `#AEBDFF` interior + navy outline
- Slot 2: bright green `#43FF32` interior + dark green `#029232` outline
- Slot 3: lighter blue `#CCD6FF` interior + navy outline

### For line-art icons (no obvious fill region)

Draw a filled disc behind the icon in the slot's fill colour, then composite the navy icon on top. For the pentagram example (circle center at scaled coords 18,18, radius 12 on a 36×36):

```bash
magick -size 36x36 xc:none -fill "#AEBDFF" -draw "circle 18,18 18,6" \
  medium.png -compose over -composite slot_lightblue.png
```

### For source images with cream fills preserved (step 1b)

Swap cream → slot colour:

```bash
magick clean.png -fuzz 30% -fill "#AEBDFF" -opaque "#f3edDD" \
  -fuzz 20% -fill "#050671" -opaque "#332757" \
  slot_lightblue.png
```

The second `-opaque` normalises the navy (which may be slightly different from `#050671` due to JPEG-like compression in the source).

### Slot 0 (outline)

```bash
magick medium.png -channel A -evaluate multiply 0.6 +channel slot_outline.png
```

### Tile into the banner

```bash
magick -size 120x27 xc:none \
  slot_outline.png -geometry +3+1 -composite \
  slot_lightblue.png -geometry +33+1 -composite \
  slot_green.png -geometry +63+1 -composite \
  slot_lighterblue.png -geometry +93+1 -composite \
  -define png:color-type=6 PNG32:banner.png
```

Pet banner is 120×31 with everything else identical. Change canvas size and resize slot images to 28×30 instead of 28×26.

## Pet career variants

Pet careers add a paw stamp at the bottom-right of every icon.

### Extracting the paw stamp

Cleanest extraction is from `pets_service_pet/medium.png` (snowflake icon, paw well-separated):

```bash
magick pets_service_pet/medium.png -crop 14x14+22+21 +repage paw_36.png
```

The paw is 12×11 within the 14×14 crop, anchored at (0,0).

### Composite with a transparent cut

Both the paw and the underlying icon are navy, so they blend together without separation. Apply a 2px transparent stroke around the paw by dilating its alpha and subtracting from the base icon's alpha:

```bash
PAW="paw_36.png"
PAWX=22
PAWY=24

magick "$PAW" -alpha extract -morphology Dilate Disk:2 paw_dil.png
magick -size 36x36 xc:black paw_dil.png -geometry +${PAWX}+${PAWY} -composite \
  -negate keep_mask.png

magick base.png \
  \( +clone -alpha extract keep_mask.png -compose multiply -composite \) \
  -alpha off -compose CopyOpacity -composite cut.png

magick cut.png "$PAW" -geometry +${PAWX}+${PAWY} -composite final.png
```

For 14×14 icons, scale the paw to 5×5 (threshold for crisp pixels) and place at (8, 9) with 1px dilate:

```bash
magick paw_36.png -resize 5x5 -channel A -threshold 40% +channel paw_5.png
```

## Reducing detail for tiny icons

Some source illustrations have too much detail for 10×10. The original pentagram (circle + star + flame) became an unrecognisable blob; removing the outer circle isolated the star, which read clearly.

To intersect the source alpha with a smaller geometric mask:

```bash
# Keep only pixels inside a circle smaller than the pentagram's outer ring
# Source center (1024, 1044), mask radius 640
magick clean.png \
  \( -size 2048x2048 xc:black -fill white -draw "circle 1024,1044 1024,404" -alpha off \) \
  \( -clone 0 -alpha extract \) \
  -delete 0 \
  -compose multiply -composite \
  \( clean.png \) +swap \
  -compose CopyOpacity -composite \
  inner_only.png
```

Adjust the circle radius until the unwanted detail (outer ring, flame, etc.) is gone but the inner detail is still complete.

## Workflow tips

- Preview against a colour background. Default viewers may show a neutral bg that hides alpha problems. Flatten onto green/red/white to verify:
  ```bash
  magick output.png -background "#00FF00" -alpha remove preview.png
  ```
- Save iterations to `/tmp` and only copy to the project dir when confirmed. Avoid in-place overwrites of files that took several steps to produce.
- Compare against base game equivalents. `data/extracted_careers/base_law_enforcement_adult/` is the canonical reference.
- Test dilate amounts. Small (5–15 px) preserves shape but may lose thin lines; larger (60–100 px) creates chunky blobs. The right value depends on stroke width in the source.
- The Read tool's preview can mislead. It renders alpha against an arbitrary background that may match cream/white. Always flatten onto a known colour when verifying.

## Common pitfalls

| Problem | Cause | Fix |
|---------|-------|-----|
| Black background in-game | PaletteAlpha PNG | Use `PNG32:` prefix on save |
| Icon barely visible at 10×10 | Source detail too fine | Dilate alpha before resize, or simplify the shape |
| Mask intersection produces a solid blob | Alpha got replaced instead of multiplied | Multiply on alpha channels, not on the full RGBA image |
| Light-coloured banner slot invisible | Line-art recolour loses outline hierarchy | Add a filled disc behind in the slot colour, keep navy outline on top |
| Frame breaks where the paw is | Paw alpha cut overlaps frame area | Expected for pet variants; matches base game pets |
| Medium is 33×36 instead of 36×36 | Trim removed transparent padding | Add `-background none -gravity center -extent 36x36` after resize |
