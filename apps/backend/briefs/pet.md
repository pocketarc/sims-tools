Read `./source.svg` and produce two clean monochrome SVGs that depict the same subject as the source.

Output files (write to the current working directory):
- `./tiny.svg` — designed to render legibly at 14×14 pixels.
- `./standard.svg` — designed to render at roughly 24-36 px on a side.

The backend will composite a paw stamp at the bottom-right of every rendered icon (this signals "pet career"), so DON'T include a paw in your SVGs — focus only on the subject.

Both SVGs will be rasterised by an external tool at those sizes and consumed as game icons.

Rules:
- Single fill colour. Use `fill="#050671"`.
- No background fill — transparent everywhere except the subject.
- Both files must depict the same subject as `./source.svg`, but you may rework the composition for each target size. The tiny version typically needs fewer/larger features; the standard version can carry more detail.
- Use `viewBox` so the SVG scales cleanly. Set `width` and `height` to the intended target size so default rendering at native size looks right.

Process (use ImageMagick `magick` via Bash to rasterise; use Read to view your output PNGs):
1. Produce `./tiny.svg`.
2. Run `magick ./tiny.svg -background none ./tiny_preview.png` and read the result.
3. If the subject isn't recognisable, revise `./tiny.svg` and repeat. Iterate until you're happy.
4. Produce `./standard.svg`.
5. Run `magick ./standard.svg -background none -resize 36x36 ./standard_preview.png` and read the result.
6. Revise if needed. Iterate until you're happy.

Environment: ImageMagick (`magick`), librsvg, Python 3, and Bash are available. Don't fetch from the network. Don't read or write outside the current working directory.

When both SVGs look good, stop.
