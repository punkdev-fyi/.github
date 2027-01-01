"""Draws a neon banner and a link preview for each tool, as SVG.

Usage: python tools/draw-banners.py JetBrainsMono-Regular.ttf OUTPUT_FOLDER [NAME ...]

Draws every tool, or only the ones named.

Needs fonttools. Writes NAME-banner.svg (1200 x 360, for a README) and
NAME-preview.svg (1280 x 640, for a repository's social preview).
"""
import hashlib
import json
import sys
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

# thyme.json is an exact copy from release v1.1.0 of punkdev-fyi/thyme-theme. To move to
# a newer release, replace the file and this digest, which is in its SHA256SUMS.
THEME = Path(__file__).resolve().parent / "thyme.json"
THEME_DIGEST = "b4044e0fa40fe2f25b95ebe333184c0ca1eed330245d2274e7a6b066668918ad"
if hashlib.sha256(THEME.read_bytes()).hexdigest() != THEME_DIGEST:
    sys.exit(f"{THEME} is not the release's copy")
TOKENS = json.loads(THEME.read_text())["tokens"]
PANEL, TEXT, OUTLINE, DIMMER = (
    TOKENS[name] for name in ("panel_fill", "primary_text", "outline_colour", "secondary_text"))

# Each icon is drawn in a 100 x 100 box, from the tool's own icon where it has one.
LINE = f'fill="none" stroke="{TEXT}" stroke-linecap="round" stroke-linejoin="round"'
SOLID = f'fill="{TEXT}" stroke="{TEXT}" stroke-linejoin="round"'
CLOCK = (f'<circle cx="50" cy="50" r="27" {LINE} stroke-width="8"/>'
         f'<path d="M50 37V50H58" {LINE} stroke-width="8"/>')
CLOUD = "M52 78a9 9 0 0 1 1-18a13 13 0 0 1 24-3a10.5 10.5 0 0 1 3 21z"
PIN = (f'<g transform="translate(43 52.3) rotate(-58) scale(0.207)" stroke="{TEXT}">'
       '<path d="M110-36H-120" fill="none" stroke-width="24"/>'
       '<circle cx="-120" cy="0" r="36" fill="none" stroke-width="24"/>'
       '<path d="M84-36H116A37 37 0 0 1 116 38H84" fill="none" stroke-width="34" stroke-linecap="round"/>'
       f'<path d="M-140.4 43.5L-130.2 21.7L41.9 102.3L102.1 143.7L31.7 124.1Z" fill="{TEXT}" stroke="none"/></g>')
KEYS = "".join(
    f'<rect x="{17 + 24 * column}" y="{17 + 24 * row}" width="18" height="18" rx="4" stroke="{TEXT}" '
    f'stroke-width="4" fill="{TEXT if (column, row) in ((1, 0), (2, 1), (0, 2)) else "none"}"/>'
    for row in range(3) for column in range(3))
ICONS = {
    "punkdev-fyi": PIN,
    "tfii": (f'<path d="M23.95 44A27 19 0 1 1 73.44 48.43L64.76 43.47A17 9 0 1 0 35.87 44Z" fill="{TEXT}"/>'
             f'<path d="M69.1 45.95L50 58" fill="none" stroke="{TEXT}" stroke-width="10" stroke-linecap="round"/>'
             f'<path d="M45 15H55V70H45ZM45 75H55V85H45Z" fill="{TEXT}"/>'),
    "JFN": f'<path transform="translate(-28 -29) scale(1.5)" d="M54 35L68 69L54 62L40 69Z" {SOLID} stroke-width="5"/>',
    "JFC": (f'<g transform="translate(-31 -31) scale(1.5)"><path d="M43 59H39V37H59V42" {LINE} stroke-width="4.5"/>'
            f'<path d="M49 48H69V71H49Z" {SOLID} stroke-width="4.5"/></g>'),
    "Thyme": CLOCK,
    "the-front-buttons": KEYS,
    "Punchline": (f'<circle cx="44" cy="44" r="19" {LINE} stroke-width="8"/>'
                  f'<path d="M61.3 61.3L73 73" {LINE} stroke-width="11"/>'),
    # Its app icon is Thyme's clock. The cloud tells the two banners apart.
    "Thymian": (f'<g transform="translate(-6 -6)">{CLOCK}</g>'
                f'<path d="{CLOUD}" fill="{PANEL}" stroke="{PANEL}" stroke-width="12" stroke-linejoin="round"/>'
                f'<path d="{CLOUD}" {SOLID} stroke-width="2"/>'),
    # A sprig of thyme: a stem, three pairs of leaves and one at the tip.
    "thyme-theme": (f'<path d="M50 86V30" {LINE} stroke-width="5"/>'
                    f'<ellipse cx="50" cy="20" rx="6.5" ry="10" fill="{TEXT}"/>'
                    + "".join(f'<ellipse cx="{50 + side * 15}" cy="{y}" rx="12" ry="6.5" '
                              f'transform="rotate({-32 * side} {50 + side * 15} {y})" fill="{TEXT}"/>'
                              for y in (34, 50, 66) for side in (-1, 1))),
}
TAGLINES = {
    "punkdev-fyi": ("I am possibly the only one bothered", "by these very specific issues"),
    "tfii": ("The fuck is it? I know it's open,", "I just can't find it"),
    "JFN": ("Just Fucking Navigate. Google Maps", "straight to a Wahoo ELEMNT"),
    "JFC": ("Just Fucking Copy. Phone numbers", "without the spaces"),
    "Thyme": ("A very small desktop clock", "with up to four world clocks"),
    "the-front-buttons": ("A Stream Deck XL,", "without Elgato's software"),
    "Punchline": ("An unannounced webcam close-up,", "one key, mid-call"),
    "Thymian": ("The see-through clock and weather", "widget an update took away"),
    "thyme-theme": ("The neon pink look these tools", "share, kept in one place"),
}


class Lettering:
    """Turns text into shapes, so it needs no font where it is shown."""

    def __init__(self, font_path):
        font = TTFont(font_path)
        self.characters, self.glyphs = font.getBestCmap(), font.getGlyphSet()
        self.units = font["head"].unitsPerEm
        self.advance = self.glyphs[self.characters[ord("0")]].width / self.units

    def size_to_fit(self, text, width, largest):
        return min(largest, width / (len(text) * self.advance))

    def draw(self, text, x, y, size, colour):
        scale = size / self.units
        pen = SVGPathPen(self.glyphs, ntos=lambda value: f"{value:.1f}".removesuffix(".0"))
        for character in text:
            glyph = self.glyphs[self.characters[ord(character)]]
            glyph.draw(TransformPen(pen, (scale, 0, 0, -scale, x, y)))
            x += glyph.width * scale
        return f'<path fill="{colour}" d="{pen.getCommands()}"/>'


def draw(lettering, name, width, height, inset, backdrop, layout):
    """One picture. `layout` holds the positions that differ between the two sizes."""
    title = f"{name}: {' '.join(TAGLINES[name])}"
    frame = f'x="{inset}" y="{inset}" width="{width - 2 * inset}" height="{height - 2 * inset}" rx="18"'
    left, divider = layout["left"], layout["divider"]
    name_size = lettering.size_to_fit(name, layout["name_width"], layout["name_size"])
    icon_x = (divider + width - inset) / 2 - layout["icon"] / 2
    icon_y = height / 2 - layout["icon"] / 2
    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        f"<title>{title}</title>",
        "<desc>The lettering is JetBrains Mono, drawn as shapes so it looks the same everywhere.</desc>",
        f'<defs><filter id="glow" filterUnits="userSpaceOnUse" x="0" y="0" width="{width}" height="{height}">'
        '<feGaussianBlur stdDeviation="11"/></filter></defs>',
    ]
    if backdrop:
        lines.append(f'<rect width="{width}" height="{height}" fill="{PANEL}"/>')
    lines += [
        f'<rect {frame} fill="none" stroke="{OUTLINE}" stroke-width="8" opacity="0.6" filter="url(#glow)"/>',
        f'<rect {frame} fill="{PANEL}" stroke="{OUTLINE}" stroke-width="3"/>',
        lettering.draw(name, left, layout["name_y"], name_size, TEXT),
    ]
    lines += [lettering.draw(line, left + 4, y, layout["line_size"], DIMMER)
              for line, y in zip(TAGLINES[name], layout["line_ys"])]
    lines += [
        f'<path d="M{divider} {inset + 44}V{height - inset - 44}" stroke="{OUTLINE}" stroke-width="2"/>',
        f'<g transform="translate({icon_x:g} {icon_y:g}) scale({layout["icon"] / 100:g})">{ICONS[name]}</g>',
        "</svg>",
    ]
    return "\n".join(lines) + "\n"


BANNER = dict(left=88, divider=868, name_width=690, name_size=104, name_y=164, line_size=33,
              line_ys=(230, 276), icon=270)
PREVIEW = dict(left=92, divider=900, name_width=750, name_size=150, name_y=316, line_size=35.5,
               line_ys=(398, 450), icon=300)


def main():
    font_path, folder = sys.argv[1], Path(sys.argv[2])
    lettering = Lettering(font_path)
    folder.mkdir(parents=True, exist_ok=True)
    for name in sys.argv[3:] or ICONS:
        (folder / f"{name}-banner.svg").write_text(draw(lettering, name, 1200, 360, 32, False, BANNER))
        (folder / f"{name}-preview.svg").write_text(draw(lettering, name, 1280, 640, 40, True, PREVIEW))


if __name__ == "__main__":
    main()
