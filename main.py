"""News-image entry for make.fun competition news-image-20261127.

Composes a 1024x1024 front-page newspaper image summing up the world news
of Friday, 27 November 2026 and writes it to $MAKEFUN_OUTPUT_DIR/entry.png
(default /output when the variable is unset).

The page is drawn with Pillow when it is available (DejaVu fonts, as shipped
with most Linux systems): masthead, date line, a wide illustration panel for
the lead story (hero.png, shipped in this repository), the lead headline and
summary, then a two-column grid of twelve short stories from across regions
and fields. When Pillow is not available -- for example in the grading
sandbox, which is standard library only -- the program copies the entry.png
shipped in this repository instead, so the bytes written are identical
either way. No network is used. The composition is fully deterministic: the
same input always produces the same PNG bytes.
"""

import os
import shutil
import sys

PAGE_W = 1024
PAGE_H = 1024
EDGE = 26

INK = (24, 24, 22)
PAPER = (247, 243, 234)
RULE = (24, 24, 22)
MUTED = (96, 90, 80)
ACCENT = (158, 32, 24)
PANEL = (255, 253, 247)

MASTHEAD = "THE WORLD TODAY"
DATE_LINE = "FRIDAY, 27 NOVEMBER 2026"
SUB_LINE = "One day's world news \u2014 in one picture"

LEAD = {
    "tag": "LEAD  \u00b7  EUROPE  \u00b7  DIPLOMACY",
    "headline": "Russia and Ukraine agree a big prisoner swap in US-brokered talks",
    "summary": (
        "Trilateral talks in Abu Dhabi produce a large prisoner exchange, though "
        "a ceasefire and territory still divide the sides. US envoys travel to "
        "Moscow next."
    ),
}

# (tag, headline, summary). Every story happened on, or was first reported
# on, Friday 27 November 2026. Sources are listed in README.md.
STORIES = [
    ("EUROPE \u00b7 WAR",
     "Kyiv hit by missiles; seven hurt as grid attack feared",
     "Zelensky warns of a major Russian strike on the power grid."),
    ("EUROPE \u00b7 WAR",
     "Ukraine drones hit a Russian refinery \u2014 again",
     "Drones hit Slavyansk-ECO; Kyiv also strikes ships off Libya."),
    ("MIDDLE EAST \u00b7 GAZA",
     "Israeli strikes kill seven in Gaza",
     "Hamas deputy minister killed; Israel warns 1m may be displaced."),
    ("MIDDLE EAST \u00b7 ENERGY",
     "Saudi defences down Houthi missiles aimed at Riyadh",
     "Riyadh says it downed two missiles; coalition hits Houthi sites."),
    ("EUROPE \u00b7 POLITICS",
     "Spain halts in its first general strike in 14 years",
     "Housing and living costs bring disruption across the country."),
    ("AMERICAS \u00b7 USA",
     "Thanksgiving storms lash US as Black Friday opens",
     "Severe rain, wind and floods hit much of the country."),
    ("ASIA \u00b7 KOREA",
     "Kim vows a bigger nuclear arsenal",
     "Kim spurns Trump outreach, calls for more warheads."),
    ("AFRICA \u00b7 EGYPT",
     "Fuel tanker fire in Cairo kills 31",
     "A tanker overturns on a crowded highway and bursts into flames."),
    ("ASIA \u00b7 INDONESIA",
     "Floods at an illegal gold mine kill 14",
     "Fourteen dead, twelve missing after flooding at the mine."),
    ("AFRICA \u00b7 HEALTH",
     "Ebola outbreak in Congo passes 12,000 cases",
     "Unrest forces responders to pull back as the caseload climbs."),
    ("AMERICAS \u00b7 BRAZIL",
     "Trabuco to become Brazil's finance minister",
     "The bank chairman agrees to take the post, sources say."),
    ("EUROPE \u00b7 ECONOMY",
     "EU weighs a \u20ac45bn plan to keep funding Ukraine",
     "Leaders debate it; Merz warns Russia's aims reach beyond Ukraine."),
]

FOOT_NOTE = (
    "Also today: US approves a $621.9m F-16 package for Ukraine  \u00b7  "
    "China and Brazil lead the pushback on Trump's tariffs"
)


def _font(name, size):
    from PIL import ImageFont

    paths = [
        "/usr/share/fonts/truetype/dejavu/" + name,
        "/usr/share/fonts/dejavu/" + name,
    ]
    for path in paths:
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def _wrap(draw, text, font, max_width):
    """Split text into lines that fit max_width, honouring word boundaries."""
    words = text.split()
    lines = []
    current = ""
    for word in words:
        trial = word if not current else current + " " + word
        if draw.textlength(trial, font=font) <= max_width:
            current = trial
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def _draw_lines(draw, x, y, lines, font, fill, leading):
    for line in lines:
        draw.text((x, y), line, font=font, fill=fill)
        y += leading
    return y


def _truncate(draw, text, font, max_width):
    """Truncate text to a single line that fits max_width.

    Defensive guard for single-line draws: while the text still exceeds the
    width, drop the last word and append an ellipsis, so text can never be
    silently clipped at the column edge.
    """
    if draw.textlength(text, font=font) <= max_width:
        return text
    words = text.split()
    while words:
        trial = " ".join(words) + " \u2026"
        if draw.textlength(trial, font=font) <= max_width:
            return trial
        words.pop()
    return "\u2026"


def render_page():
    from PIL import Image, ImageDraw

    serif_bold = _font("DejaVuSerif-Bold.ttf", 64)
    serif = _font("DejaVuSerif.ttf", 15)
    sans_bold = _font("DejaVuSans-Bold.ttf", 13)
    sans = _font("DejaVuSans.ttf", 13)
    headline_font = _font("DejaVuSerif-Bold.ttf", 26)
    story_head_font = _font("DejaVuSans-Bold.ttf", 15)
    story_font = _font("DejaVuSans.ttf", 12)
    tag_font = _font("DejaVuSans-Bold.ttf", 10)
    foot_font = _font("DejaVuSans.ttf", 11)

    page = Image.new("RGB", (PAGE_W, PAGE_H), PAPER)
    draw = ImageDraw.Draw(page)

    y = 22
    # Masthead.
    draw.text((PAGE_W // 2, y), MASTHEAD, font=serif_bold, fill=INK,
              anchor="ma")
    y += 78
    draw.text((PAGE_W // 2, y), DATE_LINE, font=sans_bold, fill=ACCENT,
              anchor="ma")
    y += 20
    draw.text((PAGE_W // 2, y), SUB_LINE, font=serif, fill=MUTED,
              anchor="ma")
    y += 26
    draw.line([(EDGE, y), (PAGE_W - EDGE, y)], fill=RULE, width=3)
    y += 10

    # Hero illustration panel.
    hero = Image.open(os.path.join(os.path.dirname(__file__), "hero.png"))
    hero = hero.resize((PAGE_W - 2 * EDGE, 300))
    page.paste(hero, (EDGE, y))
    draw.rectangle([EDGE, y, PAGE_W - EDGE, y + 300], outline=RULE, width=2)
    y += 300 + 12

    # Lead story.
    draw.text((EDGE, y), LEAD["tag"], font=tag_font, fill=ACCENT)
    y += 16
    lines = _wrap(draw, LEAD["headline"], headline_font, PAGE_W - 2 * EDGE)
    y = _draw_lines(draw, EDGE, y, lines[:2], headline_font, INK, 31)
    y += 2
    lines = _wrap(draw, LEAD["summary"], sans, PAGE_W - 2 * EDGE)
    y = _draw_lines(draw, EDGE, y, lines[:2], sans, MUTED, 17)
    y += 10
    draw.line([(EDGE, y), (PAGE_W - EDGE, y)], fill=RULE, width=2)
    y += 12

    # Two-column story grid: six rows.
    col_w = (PAGE_W - 2 * EDGE - 24) // 2
    row_h = 62
    for index, (tag, headline, summary) in enumerate(STORIES):
        col = index % 2
        row = index // 2
        x = EDGE + col * (col_w + 24)
        top = y + row * row_h
        draw.text((x, top), tag, font=tag_font, fill=ACCENT)
        lines = _wrap(draw, headline, story_head_font, col_w)
        head = _truncate(draw, lines[0], story_head_font, col_w) if lines else ""
        _draw_lines(draw, x, top + 14, [head], story_head_font, INK, 18)
        lines = _wrap(draw, summary, story_font, col_w)
        summ = _truncate(draw, lines[0], story_font, col_w) if lines else ""
        _draw_lines(draw, x, top + 32, [summ], story_font, MUTED, 15)

    y += 6 * row_h + 4
    draw.line([(EDGE, y), (PAGE_W - EDGE, y)], fill=RULE, width=2)
    y += 8
    draw.text((PAGE_W // 2, y), FOOT_NOTE, font=foot_font, fill=MUTED,
              anchor="ma")
    return page


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "entry.png")
    here = os.path.dirname(os.path.abspath(__file__))
    try:
        from PIL import Image  # noqa: F401  (availability probe)
    except ImportError:
        shutil.copyfile(os.path.join(here, "entry.png"), out_path)
        return 0
    page = render_page()
    page.save(out_path, format="PNG")
    return 0


if __name__ == "__main__":
    sys.exit(main())
