"""Pillow-based visual scramble sheets for current WCA events.

The renderer intentionally draws compact puzzle diagrams rather than attempting
to model every puzzle's physical state.  It is useful in apps, printable
reference sheets, and practice tools that need a clear scramble display.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import Final

from PIL import Image, ImageDraw, ImageFont


BACKGROUND: Final = "#f7f5f0"
INK: Final = "#202124"
MUTED: Final = "#6b7280"
ACCENT: Final = "#2563eb"
FACE_COLORS: Final = ("#ffffff", "#facc15", "#ef4444", "#f97316", "#22c55e", "#3b82f6")


@dataclass(frozen=True)
class EventSpec:
    """A WCA event and the puzzle used to generate its scramble."""

    key: str
    title: str
    puzzle: str
    icon: str


WCA_EVENTS: Final[tuple[EventSpec, ...]] = (
    EventSpec("2x2", "2x2 Cube", "2x2", "cube"),
    EventSpec("3x3", "3x3 Cube", "3x3", "cube"),
    EventSpec("4x4", "4x4 Cube", "4x4", "cube"),
    EventSpec("5x5", "5x5 Cube", "5x5", "cube"),
    EventSpec("6x6", "6x6 Cube", "6x6", "cube"),
    EventSpec("7x7", "7x7 Cube", "7x7", "cube"),
    EventSpec("3bld", "3x3 Blindfolded", "3x3", "cube"),
    EventSpec("3oh", "3x3 One-Handed", "3x3", "cube"),
    EventSpec("fmc", "3x3 Fewest Moves", "3x3", "cube"),
    EventSpec("clock", "Clock", "clock", "clock"),
    EventSpec("megaminx", "Megaminx", "megaminx", "megaminx"),
    EventSpec("pyraminx", "Pyraminx", "pyraminx", "pyraminx"),
    EventSpec("skewb", "Skewb", "skewb", "skewb"),
    EventSpec("sq1", "Square-1", "sq1", "square1"),
    EventSpec("4bld", "4x4 Blindfolded", "4x4", "cube"),
    EventSpec("5bld", "5x5 Blindfolded", "5x5", "cube"),
    EventSpec("mbld", "Multi-Blind", "3x3", "cube"),
)

EVENT_BY_KEY: Final = {event.key: event for event in WCA_EVENTS}


def _font(size: int, *, bold: bool = False) -> ImageFont.ImageFont:
    names = ("arialbd.ttf", "DejaVuSans-Bold.ttf") if bold else ("arial.ttf", "DejaVuSans.ttf")
    for name in names:
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            continue
    return ImageFont.load_default()


def _wrap(draw: ImageDraw.ImageDraw, text: str, font: ImageFont.ImageFont, width: int) -> list[str]:
    """Wrap text at spaces without splitting individual moves."""
    lines: list[str] = []
    for source_line in text.splitlines() or [""]:
        words = source_line.split()
        line = ""
        for word in words:
            candidate = f"{line} {word}".strip()
            if line and draw.textlength(candidate, font=font) > width:
                lines.append(line)
                line = word
            else:
                line = candidate
        lines.append(line)
    return lines


def _polygon_points(cx: int, cy: int, radius: int, sides: int, rotation: float = -1.5708) -> list[tuple[int, int]]:
    from math import cos, pi, sin

    return [
        (int(cx + radius * cos(rotation + 2 * pi * index / sides)), int(cy + radius * sin(rotation + 2 * pi * index / sides)))
        for index in range(sides)
    ]


def _draw_cube(draw: ImageDraw.ImageDraw, box: tuple[int, int, int, int], size: int) -> None:
    left, top, right, bottom = box
    # The visible net is three faces wide by three faces tall.
    cell = min((right - left) // (size * 3), (bottom - top) // (size * 3))
    offset_x = left + (right - left - cell * size * 3) // 2
    offset_y = top + (bottom - top - cell * size * 3) // 2
    faces = ((1, 0, FACE_COLORS[0]), (0, 1, FACE_COLORS[4]), (1, 1, FACE_COLORS[2]), (1, 2, FACE_COLORS[1]))
    for grid_x, grid_y, color in faces:
        for row in range(size):
            for col in range(size):
                x0 = offset_x + (grid_x * size + col) * cell
                y0 = offset_y + (grid_y * size + row) * cell
                draw.rectangle((x0, y0, x0 + cell - 2, y0 + cell - 2), fill=color, outline=INK)


def _draw_clock(draw: ImageDraw.ImageDraw, box: tuple[int, int, int, int]) -> None:
    left, top, right, bottom = box
    cx, cy = (left + right) // 2, (top + bottom) // 2
    radius = min(right - left, bottom - top) // 2 - 8
    draw.ellipse((cx - radius, cy - radius, cx + radius, cy + radius), fill="#e5e7eb", outline=INK, width=3)
    for row in range(3):
        for col in range(3):
            x, y = cx + (col - 1) * radius // 2, cy + (row - 1) * radius // 2
            draw.ellipse((x - 11, y - 11, x + 11, y + 11), fill="#fef3c7", outline=INK, width=2)
    for dx, dy in ((-radius + 8, -radius + 8), (radius - 8, -radius + 8), (-radius + 8, radius - 8), (radius - 8, radius - 8)):
        draw.ellipse((cx + dx - 5, cy + dy - 5, cx + dx + 5, cy + dy + 5), fill=ACCENT)


def _draw_megaminx(draw: ImageDraw.ImageDraw, box: tuple[int, int, int, int]) -> None:
    left, top, right, bottom = box
    cx, cy = (left + right) // 2, (top + bottom) // 2
    radius = min(right - left, bottom - top) // 2 - 8
    draw.polygon(_polygon_points(cx, cy, radius, 10), fill="#e0f2fe", outline=INK)
    draw.polygon(_polygon_points(cx, cy, radius // 2, 5), fill="#facc15", outline=INK)
    for index, color in enumerate(FACE_COLORS):
        points = _polygon_points(cx, cy, radius - 16, 10, -1.5708 + index * 0.55)
        draw.ellipse((points[0][0] - 6, points[0][1] - 6, points[0][0] + 6, points[0][1] + 6), fill=color, outline=INK)


def _draw_pyraminx(draw: ImageDraw.ImageDraw, box: tuple[int, int, int, int]) -> None:
    left, top, right, bottom = box
    cx, cy = (left + right) // 2, (top + bottom) // 2
    radius = min(right - left, bottom - top) // 2 - 10
    points = [(cx, cy - radius), (cx - radius, cy + radius), (cx + radius, cy + radius)]
    draw.polygon(points, fill="#22c55e", outline=INK)
    draw.line((points[0], (cx, cy + radius)), fill=INK, width=3)
    draw.line((points[1], (cx + radius // 2, cy)), fill=INK, width=3)
    draw.line((points[2], (cx - radius // 2, cy)), fill=INK, width=3)
    draw.polygon([(cx, cy - radius), (cx - radius // 3, cy - radius // 3), (cx + radius // 3, cy - radius // 3)], fill="#facc15", outline=INK)


def _draw_skewb(draw: ImageDraw.ImageDraw, box: tuple[int, int, int, int]) -> None:
    left, top, right, bottom = box
    cx, cy = (left + right) // 2, (top + bottom) // 2
    radius = min(right - left, bottom - top) // 2 - 12
    diamond = [(cx, cy - radius), (cx + radius, cy), (cx, cy + radius), (cx - radius, cy)]
    draw.polygon(diamond, fill="#ef4444", outline=INK)
    draw.line((cx, cy - radius, cx, cy + radius), fill=INK, width=3)
    draw.line((cx - radius, cy, cx + radius, cy), fill=INK, width=3)
    draw.polygon([(cx, cy - radius), (cx + radius, cy), (cx, cy)], fill="#3b82f6", outline=INK)
    draw.polygon([(cx, cy), (cx, cy + radius), (cx - radius, cy)], fill="#facc15", outline=INK)


def _draw_square1(draw: ImageDraw.ImageDraw, box: tuple[int, int, int, int]) -> None:
    left, top, right, bottom = box
    cx, cy = (left + right) // 2, (top + bottom) // 2
    radius = min(right - left, bottom - top) // 2 - 12
    draw.ellipse((cx - radius, cy - radius, cx + radius, cy + radius), fill="#f8fafc", outline=INK, width=3)
    for index, color in enumerate(("#facc15", "#ef4444", "#22c55e", "#3b82f6")):
        draw.pieslice((cx - radius + 5, cy - radius + 5, cx + radius - 5, cy + radius - 5), index * 90, (index + 1) * 90, fill=color, outline=INK)
    draw.rectangle((cx - radius - 4, cy - 5, cx + radius + 4, cy + 5), fill=INK)


def _draw_icon(draw: ImageDraw.ImageDraw, icon: str, box: tuple[int, int, int, int], cube_size: int) -> None:
    if icon == "cube":
        _draw_cube(draw, box, cube_size)
    elif icon == "clock":
        _draw_clock(draw, box)
    elif icon == "megaminx":
        _draw_megaminx(draw, box)
    elif icon == "pyraminx":
        _draw_pyraminx(draw, box)
    elif icon == "skewb":
        _draw_skewb(draw, box)
    else:
        _draw_square1(draw, box)


def render_event_card(event: EventSpec | str, scramble: str, width: int = 820) -> Image.Image:
    """Return a Pillow image card containing a puzzle diagram and scramble."""
    spec = EVENT_BY_KEY[event] if isinstance(event, str) else event
    if width < 460:
        raise ValueError("Card width must be at least 460 pixels.")

    text_font = _font(22)
    title_font = _font(28, bold=True)
    label_font = _font(15, bold=True)
    scratch = Image.new("RGB", (width, 10), BACKGROUND)
    text_draw = ImageDraw.Draw(scratch)
    lines = _wrap(text_draw, scramble, text_font, width - 250)
    line_height = 30
    height = max(210, 95 + len(lines) * line_height + 40)
    image = Image.new("RGB", (width, height), BACKGROUND)
    draw = ImageDraw.Draw(image)
    draw.rounded_rectangle((0, 0, width - 1, height - 1), radius=18, fill="#ffffff", outline="#d1d5db", width=2)
    draw.text((32, 25), spec.title, fill=INK, font=title_font)
    draw.text((32, 62), "WCA SCRAMBLE", fill=ACCENT, font=label_font)
    cube_size = int(spec.puzzle[0]) if spec.icon == "cube" else 3
    _draw_icon(draw, spec.icon, (30, 95, 205, height - 28), cube_size)
    y = 100
    for line in lines:
        draw.text((235, y), line, fill=INK, font=text_font)
        y += line_height
    return image


def render_wca_overview(scrambles: Mapping[str, str], columns: int = 2) -> Image.Image:
    """Render supplied scrambles as one card for every WCA event.

    Missing event keys are shown as "No scramble supplied", which makes this
    convenient for partially completed practice sheets too.
    """
    if columns < 1:
        raise ValueError("columns must be at least 1.")

    card_width, gap, margin, title_height = 820, 28, 42, 105
    cards = [render_event_card(event, scrambles.get(event.key, "No scramble supplied"), card_width) for event in WCA_EVENTS]
    rows = [cards[index:index + columns] for index in range(0, len(cards), columns)]
    row_heights = [max(card.height for card in row) for row in rows]
    canvas_width = margin * 2 + columns * card_width + (columns - 1) * gap
    canvas_height = title_height + margin + sum(row_heights) + gap * (len(rows) - 1) + margin
    canvas = Image.new("RGB", (canvas_width, canvas_height), BACKGROUND)
    draw = ImageDraw.Draw(canvas)
    draw.text((margin, 32), "WCA scramble visualizer", fill=INK, font=_font(38, bold=True))
    draw.text((margin, 77), "A generated reference sheet for all current WCA events", fill=MUTED, font=_font(18))
    y = title_height
    for row, row_height in zip(rows, row_heights):
        for column, card in enumerate(row):
            x = margin + column * (card_width + gap)
            canvas.paste(card, (x, y))
        y += row_height + gap
    return canvas


def generate_wca_scrambles(multi_blind_cubes: int = 3) -> dict[str, str]:
    """Generate a scramble for every WCA event using the sibling relay module."""
    if multi_blind_cubes < 1:
        raise ValueError("multi_blind_cubes must be at least 1.")

    try:
        from relay_scrambler.scramblers import generate
    except ModuleNotFoundError as error:
        raise ModuleNotFoundError(
            "Could not import relay_scrambler.scramblers. Run from the repository root "
            "or provide your own scramble mapping to render_wca_overview()."
        ) from error

    scrambles = {event.key: generate(event.puzzle)[0] for event in WCA_EVENTS if event.key != "mbld"}
    scrambles["mbld"] = "\n".join(
        f"Cube {number}: {generate('3x3')[0]}" for number in range(1, multi_blind_cubes + 1)
    )
    return scrambles


def display_all_scrambles(output_path: str | Path = "wca_scrambles.png", *, multi_blind_cubes: int = 3, show: bool = True) -> Path:
    """Generate, save, and optionally open a visual scramble sheet."""
    path = Path(output_path)
    image = render_wca_overview(generate_wca_scrambles(multi_blind_cubes))
    image.save(path)
    if show:
        image.show()
    return path
