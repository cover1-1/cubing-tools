"""State-based 2D scramble drawings for the non-cube WCA side events.

Each renderer applies the scramble to a real sticker state (Pyraminx, Skewb,
Megaminx), dial state (Clock) or piece layout (Square-1) before drawing it.
Like the cube drawer, Pillow is the only external dependency.
"""

from __future__ import annotations

import math
import re
from collections.abc import Iterable, Sequence

from PIL import Image, ImageDraw


Color = str
Point = tuple[float, float]

BACKGROUND = "#f8f8f8"
OUTLINE = "#202020"


# ─────────────────────────────────────────────
#  Shared helpers
# ─────────────────────────────────────────────

def _det(a: float, b: float, c: float, d: float) -> float:
    return a * d - b * c


def _line_intersection(
    x1: float, y1: float, x2: float, y2: float,
    x3: float, y3: float, x4: float, y4: float,
) -> Point:
    denominator = _det(x1 - x2, y1 - y2, x3 - x4, y3 - y4)
    return (
        _det(_det(x1, y1, x2, y2), x1 - x2, _det(x3, y3, x4, y4), x3 - x4) / denominator,
        _det(_det(x1, y1, x2, y2), y1 - y2, _det(x3, y3, x4, y4), y3 - y4) / denominator,
    )


def _fill_polygon(draw: ImageDraw.ImageDraw, points: Sequence[Point], fill: Color, width: int = 1) -> None:
    draw.polygon(points, fill=fill)
    draw.line(list(points) + [points[0]], fill=OUTLINE, width=width, joint="curve")


def _cycle_swaps(state: list[list[int]], swaps: Iterable[tuple[tuple[int, int], tuple[int, int], tuple[int, int]]]) -> None:
    """Apply 3-cycles: each value moves from the first cell to the last cell."""
    for (f1, s1), (f2, s2), (f3, s3) in swaps:
        state[f1][s1], state[f2][s2], state[f3][s3] = state[f2][s2], state[f3][s3], state[f1][s1]


# ─────────────────────────────────────────────
#  Pyraminx
# ─────────────────────────────────────────────

# Faces (and solved colors) in the conventional F/D/L/R order.
PYRAMINX_COLORS = ("#00a651", "#ffef00", "#ed1c24", "#0051ba")

_PYRAMINX_FULL_TURNS: dict[int, tuple[tuple[tuple[int, int], tuple[int, int], tuple[int, int]], ...]] = {
    0: (((0, 8), (3, 8), (2, 2)), ((0, 1), (3, 1), (2, 4)), ((0, 2), (3, 2), (2, 5))),
    1: (((2, 8), (1, 2), (0, 8)), ((2, 7), (1, 1), (0, 7)), ((2, 5), (1, 8), (0, 5))),
    2: (((3, 8), (0, 5), (1, 5)), ((3, 7), (0, 4), (1, 4)), ((3, 5), (0, 2), (1, 2))),
    3: (((1, 8), (2, 2), (3, 5)), ((1, 7), (2, 1), (3, 4)), ((1, 5), (2, 8), (3, 2))),
}
_PYRAMINX_TIP_TURNS: dict[int, tuple[tuple[tuple[int, int], tuple[int, int], tuple[int, int]], ...]] = {
    0: (((0, 0), (3, 0), (2, 3)),),
    1: (((0, 6), (2, 6), (1, 0)),),
    2: (((0, 3), (1, 3), (3, 6)),),
    3: (((1, 6), (2, 0), (3, 3)),),
}
_PYRAMINX_MOVE_RE = re.compile(r"^([ULRBulrb])(2|'|’)?$")


def apply_pyraminx_scramble(scramble: str) -> list[list[int]]:
    """Return a 4-face x 9-sticker Pyraminx state after applying ``scramble``."""
    state = [[face] * 9 for face in range(4)]
    for token in scramble.replace("\n", " ").split():
        match = _PYRAMINX_MOVE_RE.match(token)
        if not match:
            continue
        letter, suffix = match.groups()
        axis = "ulrb".index(letter.lower())
        turns = 2 if suffix else 1
        tip_only = letter.islower()
        for _ in range(turns):
            if not tip_only:
                _cycle_swaps(state, _PYRAMINX_FULL_TURNS[axis])
            _cycle_swaps(state, _PYRAMINX_TIP_TURNS[axis])
    return state


def _pyraminx_face_polygons(cx: float, cy: float, point_up: bool, size: float) -> list[list[Point]]:
    radius = math.sqrt(3) * size
    offset = 1 / 3 if point_up else 0
    verts: list[Point] = [
        (
            cx + radius * math.cos(angle * math.pi),
            cy + radius * math.sin(angle * math.pi),
        )
        for angle in (7 / 6 + offset, 11 / 6 + offset, 0.5 + offset)
    ]
    xs, ys = [0.0] * 6, [0.0] * 6
    for i in range(3):
        nxt_x, nxt_y = verts[(i + 1) % 3]
        xs[i] = (2 * verts[i][0] + nxt_x) / 3
        ys[i] = (2 * verts[i][1] + nxt_y) / 3
        xs[i + 3] = (verts[i][0] + 2 * nxt_x) / 3
        ys[i + 3] = (verts[i][1] + 2 * nxt_y) / 3
    center = _line_intersection(xs[0], ys[0], xs[4], ys[4], xs[2], ys[2], xs[3], ys[3])
    polygons: list[list[Point]] = [[] for _ in range(9)]
    for i in range(3):
        polygons[3 * i] = [verts[i], (xs[i], ys[i]), (xs[3 + (2 + i) % 3], ys[3 + (2 + i) % 3])]
        polygons[3 * i + 1] = [(xs[i], ys[i]), (xs[3 + (i + 2) % 3], ys[3 + (i + 2) % 3]), center]
        polygons[3 * i + 2] = [(xs[i], ys[i]), (xs[i + 3], ys[i + 3]), center]
    return polygons


def draw_pyraminx_scramble(scramble: str, sticker_size: int = 32) -> Image.Image:
    """Draw the Pyraminx state as the standard four-triangle net."""
    if sticker_size < 8:
        raise ValueError("sticker_size must be at least 8 pixels.")
    state = apply_pyraminx_scramble(scramble)
    size = float(sticker_size)
    gap = max(3.0, round(size / 5))
    width = math.ceil(6 * size + 4 * gap)
    height = math.ceil(3 * math.sqrt(3) * size + 3 * gap)
    image = Image.new("RGB", (width + 2, height + 2), BACKGROUND)
    draw = ImageDraw.Draw(image)
    faces = (
        (0, 2 * gap + 3 * size, gap + math.sqrt(3) * size, True),
        (1, 2 * gap + 3 * size, 2 * gap + 2 * math.sqrt(3) * size, False),
        (2, gap + 1.5 * size, gap + math.sqrt(3) / 2 * size, False),
        (3, 3 * gap + 4.5 * size, gap + math.sqrt(3) / 2 * size, False),
    )
    line_width = max(1, sticker_size // 18)
    for face, cx, cy, point_up in faces:
        for index, polygon in enumerate(_pyraminx_face_polygons(cx, cy, point_up, size)):
            _fill_polygon(draw, polygon, PYRAMINX_COLORS[state[face][index]], line_width)
    return image


# ─────────────────────────────────────────────
#  Skewb
# ─────────────────────────────────────────────

SKEWB_COLORS = ("#ffffff", "#0051ba", "#ed1c24", "#ffef00", "#00a651", "#ff8000")  # U R F D L B

_SKEWB_TURNS: dict[int, tuple[tuple[tuple[int, int], tuple[int, int], tuple[int, int]], ...]] = {
    0: (
        ((2, 0), (3, 0), (1, 0)), ((2, 4), (3, 2), (1, 3)), ((2, 2), (3, 1), (1, 4)),
        ((2, 3), (3, 4), (1, 1)), ((4, 4), (5, 3), (0, 4)),
    ),
    1: (
        ((0, 0), (1, 0), (5, 0)), ((0, 2), (1, 2), (5, 1)), ((0, 4), (1, 4), (5, 2)),
        ((0, 1), (1, 1), (5, 3)), ((4, 1), (2, 2), (3, 4)),
    ),
    2: (
        ((4, 0), (5, 0), (3, 0)), ((4, 3), (5, 4), (3, 3)), ((4, 1), (5, 3), (3, 1)),
        ((4, 4), (5, 2), (3, 4)), ((2, 3), (0, 1), (1, 4)),
    ),
    3: (
        ((1, 0), (3, 0), (5, 0)), ((1, 4), (3, 4), (5, 3)), ((1, 3), (3, 3), (5, 1)),
        ((1, 2), (3, 2), (5, 4)), ((0, 2), (2, 4), (4, 3)),
    ),
}
_SKEWB_MOVE_RE = re.compile(r"^([RULB])('|’)?$")


def apply_skewb_scramble(scramble: str) -> list[list[int]]:
    """Return a 6-face x 5-sticker Skewb state (center + four corner stickers)."""
    state = [[face] * 5 for face in range(6)]
    for token in scramble.replace("\n", " ").split():
        match = _SKEWB_MOVE_RE.match(token)
        if not match:
            continue
        axis = "RULB".index(match.group(1))
        for _ in range(2 if match.group(2) else 1):
            _cycle_swaps(state, _SKEWB_TURNS[axis])
    return state


# Unit-face sticker outlines: 0 is the center diamond, 1-4 are the corners.
_SKEWB_FACE_PATHS: tuple[tuple[Point, ...], ...] = (
    ((-1, 0), (0, 1), (1, 0), (0, -1)),
    ((-1, 0), (-1, -1), (0, -1)),
    ((0, -1), (1, -1), (1, 0)),
    ((-1, 0), (-1, 1), (0, 1)),
    ((0, 1), (1, 1), (1, 0)),
)


def draw_skewb_scramble(scramble: str, sticker_size: int = 32) -> Image.Image:
    """Draw the Skewb state as an unfolded six-face net."""
    if sticker_size < 8:
        raise ValueError("sticker_size must be at least 8 pixels.")
    state = apply_skewb_scramble(scramble)
    p = float(sticker_size)
    gap = max(2.0, p / 10)
    sq = math.sqrt(3) / 2
    # Affine face placement (a, b, c, d, e, f): x' = a*x + c*y + e, y' = b*x + d*y + f.
    transforms = (
        (p * sq, -p / 2, p * sq, p / 2, (4 * p + 1.5 * gap) * sq, p),
        (p * sq, -p / 2, 0, p, (7 * p + 3 * gap) * sq, 1.5 * p),
        (p * sq, -p / 2, 0, p, (5 * p + 2 * gap) * sq, 2.5 * p + 0.5 * gap),
        (0, p, -p * sq, -p / 2, (3 * p + gap) * sq, 4.5 * p + 1.5 * gap),
        (p * sq, p / 2, 0, p, (3 * p + gap) * sq, 2.5 * p + 0.5 * gap),
        (p * sq, p / 2, 0, p, p * sq, 1.5 * p),
    )
    face_polygons: list[list[list[Point]]] = []
    for face, (a, b, c, d, e, f) in enumerate(transforms):
        polygons = [
            [(a * x + c * y + e, b * x + d * y + f) for x, y in path]
            for path in _SKEWB_FACE_PATHS
        ]
        face_polygons.append(polygons)
    all_points = [point for polygons in face_polygons for polygon in polygons for point in polygon]
    padding = max(4.0, p / 5)
    min_x = min(x for x, _ in all_points)
    min_y = min(y for _, y in all_points)
    max_x = max(x for x, _ in all_points)
    max_y = max(y for _, y in all_points)
    width = math.ceil(max_x - min_x + 2 * padding)
    height = math.ceil(max_y - min_y + 2 * padding)
    image = Image.new("RGB", (width, height), BACKGROUND)
    draw = ImageDraw.Draw(image)
    line_width = max(1, sticker_size // 18)
    for face, polygons in enumerate(face_polygons):
        for index, polygon in enumerate(polygons):
            shifted = [(x - min_x + padding, y - min_y + padding) for x, y in polygon]
            _fill_polygon(draw, shifted, SKEWB_COLORS[state[face][index]], line_width)
    return image


# ─────────────────────────────────────────────
#  Clock
# ─────────────────────────────────────────────

# Each move's effect on the 18 dials: 9 on the front side, then 9 on the back.
_CLOCK_MOVES: dict[str, tuple[int, ...]] = {
    "UR": (0, 1, 1, 0, 1, 1, 0, 0, 0, -1, 0, 0, 0, 0, 0, 0, 0, 0),
    "DR": (0, 0, 0, 0, 1, 1, 0, 1, 1, 0, 0, 0, 0, 0, 0, -1, 0, 0),
    "DL": (0, 0, 0, 1, 1, 0, 1, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, -1),
    "UL": (1, 1, 0, 1, 1, 0, 0, 0, 0, 0, 0, -1, 0, 0, 0, 0, 0, 0),
    "U": (1, 1, 1, 1, 1, 1, 0, 0, 0, -1, 0, -1, 0, 0, 0, 0, 0, 0),
    "R": (0, 1, 1, 0, 1, 1, 0, 1, 1, -1, 0, 0, 0, 0, 0, -1, 0, 0),
    "D": (0, 0, 0, 1, 1, 1, 1, 1, 1, 0, 0, 0, 0, 0, 0, -1, 0, -1),
    "L": (1, 1, 0, 1, 1, 0, 1, 1, 0, 0, 0, -1, 0, 0, 0, 0, 0, -1),
    "ALL": (1, 1, 1, 1, 1, 1, 1, 1, 1, -1, 0, -1, 0, 0, 0, -1, 0, -1),
}
_CLOCK_MOVE_RE = re.compile(r"^(ALL|UR|DR|DL|UL|U|R|D|L)(\d+)([+-])$", re.IGNORECASE)


def apply_clock_scramble(scramble: str) -> tuple[list[int], bool]:
    """Return (18 dial values, right-side-up flag) after applying a Clock scramble.

    Dial values are hours advanced clockwise (0-11), front dials first.
    """
    dials = [0] * 18
    right_side_up = True
    for token in scramble.replace("\n", " ").split():
        if token.lower() == "y2":
            dials[:9], dials[9:] = dials[9:], dials[:9]
            right_side_up = not right_side_up
            continue
        match = _CLOCK_MOVE_RE.match(token)
        if not match:
            # Pin-state tokens such as "UR" or "DRx" do not move any dial.
            continue
        name, amount, sign = match.groups()
        rotation = int(amount) % 12
        if sign == "-":
            rotation = -rotation
        effect = _CLOCK_MOVES[name.upper()]
        for index in range(18):
            dials[index] = (dials[index] + rotation * effect[index]) % 12
    return dials, right_side_up


def _draw_clock_side(draw: ImageDraw.ImageDraw, left: float, top: float, cell: float, margin: float, dials: Sequence[int], line_width: int) -> None:
    panel = 3 * cell + 2 * margin
    draw.rounded_rectangle((left, top, left + panel, top + panel), radius=cell * 0.28, fill="#ffffff", outline="#c9c9c4", width=max(1, line_width))
    radius = cell * 0.36
    for row in range(3):
        for column in range(3):
            cx = left + margin + cell * (column + 0.5)
            cy = top + margin + cell * (row + 0.5)
            draw.ellipse((cx - radius, cy - radius, cx + radius, cy + radius), fill="#fdf6e3", outline=OUTLINE, width=line_width)
            # Twelve o'clock marker.
            draw.ellipse((cx - line_width, cy - radius * 0.82 - line_width, cx + line_width, cy - radius * 0.82 + line_width), fill=OUTLINE)
            hours = dials[row * 3 + column]
            angle = math.radians(hours * 30)
            dx, dy = math.sin(angle), -math.cos(angle)
            draw.line(
                (cx - dx * radius * 0.15, cy - dy * radius * 0.15, cx + dx * radius * 0.68, cy + dy * radius * 0.68),
                fill=OUTLINE, width=max(2, line_width + 1),
            )
            draw.ellipse((cx - radius * 0.13, cy - radius * 0.13, cx + radius * 0.13, cy + radius * 0.13), fill=OUTLINE)


def draw_clock_scramble(scramble: str, sticker_size: int = 32) -> Image.Image:
    """Draw both Clock faces with their dial hands after the scramble."""
    if sticker_size < 8:
        raise ValueError("sticker_size must be at least 8 pixels.")
    dials, right_side_up = apply_clock_scramble(scramble)
    cell = float(sticker_size)
    margin = cell * 0.28
    panel = 3 * cell + 2 * margin
    gap = cell * 0.45
    padding = max(6.0, cell / 2)
    width = math.ceil(2 * padding + 2 * panel + gap)
    height = math.ceil(2 * padding + panel)
    image = Image.new("RGB", (width, height), BACKGROUND)
    draw = ImageDraw.Draw(image)
    line_width = max(1, sticker_size // 18)
    # posit[0:9] is the front side of the puzzle; it sits on the left while right-side up.
    left_dials = dials[:9] if right_side_up else dials[9:]
    right_dials = dials[9:] if right_side_up else dials[:9]
    _draw_clock_side(draw, padding, padding, cell, margin, left_dials, line_width)
    _draw_clock_side(draw, padding + panel + gap, padding, cell, margin, right_dials, line_width)
    return image


# ─────────────────────────────────────────────
#  Square-1
# ─────────────────────────────────────────────

# 24 slots of 30 degrees: 12 for the top layer, then 12 for the bottom layer.
# Corners own two adjacent slots (the duplicated ids); edges own one.
_SQUARE1_SOLVED = [0, 0, 1, 2, 2, 3, 4, 4, 5, 6, 6, 7, 8, 9, 9, 10, 11, 11, 12, 13, 13, 14, 15, 15]
_SQUARE1_MOVE_RE = re.compile(r"\(\s*(-?\d+)\s*,\s*(-?\d+)\s*\)|/")


def apply_square1_scramble(scramble: str) -> list[int]:
    """Return the 24-slot Square-1 piece layout after applying ``scramble``."""
    pieces = list(_SQUARE1_SOLVED)
    for match in _SQUARE1_MOVE_RE.finditer(scramble):
        if match.group(0) == "/":
            pieces = pieces[:6] + pieces[12:18] + pieces[6:12] + pieces[18:]
            continue
        top_turn = (-int(match.group(1))) % 12
        bottom_turn = (-int(match.group(2))) % 12
        top, bottom = pieces[:12], pieces[12:]
        pieces = (
            [top[(top_turn + i) % 12] for i in range(12)]
            + [bottom[(bottom_turn + i) % 12] for i in range(12)]
        )
    return pieces


def _wedge(cx: float, cy: float, radius: float, start_deg: float, end_deg: float) -> list[Point]:
    points: list[Point] = [(cx, cy)]
    steps = max(2, int(abs(end_deg - start_deg) // 7))
    for step in range(steps + 1):
        angle = math.radians(start_deg + (end_deg - start_deg) * step / steps)
        points.append((cx + radius * math.cos(angle), cy + radius * math.sin(angle)))
    return points


def _draw_square1_layer(draw: ImageDraw.ImageDraw, cx: float, cy: float, radius: float, layer: Sequence[int], top: bool, line_width: int) -> None:
    def bounds(slot: int) -> tuple[float, float]:
        # The bottom layer is drawn mirrored, as if the puzzle was turned over.
        if top:
            return 105 + 30 * slot, 135 + 30 * slot
        return -135 + 30 * slot, -105 + 30 * slot

    slot = 0
    while slot < 12:
        last = slot
        if slot % 2 == 0 and slot + 1 < 12 and layer[slot + 1] == layer[slot]:
            last = slot + 1
        start = bounds(slot)[0]
        end = bounds(last)[1]
        fill = "#ffef00" if layer[slot] < 8 else "#ffffff"
        _fill_polygon(draw, _wedge(cx, cy, radius, start, end), fill, line_width)
        slot = last + 1
    draw.ellipse((cx - radius, cy - radius, cx + radius, cy + radius), outline=OUTLINE, width=max(2, line_width + 1))


def draw_square1_scramble(scramble: str, sticker_size: int = 32) -> Image.Image:
    """Draw the Square-1 as its top and bottom layers (yellow and white)."""
    if sticker_size < 8:
        raise ValueError("sticker_size must be at least 8 pixels.")
    pieces = apply_square1_scramble(scramble)
    radius = sticker_size * 1.9
    padding = max(6.0, sticker_size / 2)
    gap = sticker_size * 0.5
    width = math.ceil(2 * radius + 2 * padding)
    height = math.ceil(4 * radius + 2 * padding + gap)
    image = Image.new("RGB", (width, height), BACKGROUND)
    draw = ImageDraw.Draw(image)
    line_width = max(1, sticker_size // 18)
    cx = width / 2
    _draw_square1_layer(draw, cx, padding + radius, radius, pieces[:12], True, line_width)
    _draw_square1_layer(draw, cx, padding + 3 * radius + gap, radius, pieces[12:], False, line_width)
    return image


# ─────────────────────────────────────────────
#  Megaminx
# ─────────────────────────────────────────────

MEGAMINX_FACES = ("U", "BL", "BR", "R", "F", "L", "D", "DR", "DBR", "B", "DBL", "DL")
MEGAMINX_COLORS = (
    "#ffffff", "#ffd500", "#1e3a8a", "#d32f2f", "#2e7d32", "#7b1fa2",
    "#9ca3af", "#fff3b0", "#ff69b4", "#7cb342", "#ff8c1a", "#29b6f6",
)
_MEGAMINX_FACE_INDEX = {name: index for index, name in enumerate(MEGAMINX_FACES)}
_MEGAMINX_MOVE_RE = re.compile(r"^([A-Z]+)(\+\+|--|2'|2|\+|-|')?$")

# Five-sticker cycles along the sides of a face, as (face, sticker) pairs.
_MEGAMINX_TURN_CELLS = (
    ((1, 6), (5, 4), (4, 2), (3, 0), (2, 8)),
    ((0, 0), (2, 0), (9, 6), (10, 6), (5, 2)),
    ((0, 2), (3, 2), (8, 4), (9, 4), (1, 4)),
    ((0, 4), (4, 4), (7, 2), (8, 2), (2, 6)),
    ((0, 6), (5, 6), (11, 0), (7, 0), (3, 8)),
    ((0, 8), (1, 8), (10, 8), (11, 8), (4, 0)),
)


def _cycle_five(image: list[list[int]], cells: tuple[tuple[int, int], ...]) -> None:
    values = [image[face][sticker] for face, sticker in cells]
    for index, (face, sticker) in enumerate(cells):
        image[face][sticker] = values[(index + 1) % 5]


def _minx_rotate_face(image: list[list[int]], face: int) -> None:
    _cycle_five(image, tuple((face, sticker) for sticker in (0, 8, 6, 4, 2)))
    _cycle_five(image, tuple((face, sticker) for sticker in (1, 9, 7, 5, 3)))


def _minx_turn(image: list[list[int]], face: int, times: int) -> None:
    for _ in range(times % 5):
        base = 6 if face >= 6 else 0
        cells = tuple(((f + base) % 12, s) for f, s in _MEGAMINX_TURN_CELLS[face % 6])
        for offset in range(3):
            _cycle_five(image, tuple((f, (s + offset) % 10) for f, s in cells))
        _minx_rotate_face(image, face)


def _minx_swap_whole_face(image: list[list[int]], cells: tuple[tuple[int, int], ...]) -> None:
    for offset in range(10):
        _cycle_five(image, tuple((f, (s + offset) % 10) for f, s in cells))
    _cycle_five(image, tuple((f, 10) for f, _ in cells))


def _minx_big_turn(image: list[list[int]], face: int, times: int) -> None:
    """Apply the wide two-layer R/D turns used by WCA Megaminx scrambles."""
    for _ in range(times % 5):
        if face == _MEGAMINX_FACE_INDEX["DBR"]:
            for offset in range(7):
                _cycle_five(image, (
                    (0, (1 + offset) % 10), (4, (3 + offset) % 10), (11, (1 + offset) % 10),
                    (10, (1 + offset) % 10), (1, (1 + offset) % 10),
                ))
            _cycle_five(image, tuple((f, 10) for f in (0, 4, 11, 10, 1)))
            _minx_swap_whole_face(image, ((2, 0), (3, 0), (7, 0), (6, 8), (9, 8)))
            _minx_rotate_face(image, _MEGAMINX_FACE_INDEX["DBR"])
        else:
            for offset in range(7):
                _cycle_five(image, (
                    (1, (9 + offset) % 10), (2, (1 + offset) % 10), (3, (3 + offset) % 10),
                    (4, (5 + offset) % 10), (5, (7 + offset) % 10),
                ))
            _cycle_five(image, tuple((f, 10) for f in (1, 2, 3, 4, 5)))
            _minx_swap_whole_face(image, ((11, 0), (10, 8), (9, 6), (8, 4), (7, 2)))
            _minx_rotate_face(image, _MEGAMINX_FACE_INDEX["D"])


def apply_megaminx_scramble(scramble: str) -> list[list[int]]:
    """Return a 12-face x 11-sticker Megaminx state after applying ``scramble``."""
    image = [[face] * 11 for face in range(12)]
    for token in scramble.replace("\n", " ").split():
        match = _MEGAMINX_MOVE_RE.match(token.upper())
        if not match or match.group(1) not in _MEGAMINX_FACE_INDEX:
            continue
        face = _MEGAMINX_FACE_INDEX[match.group(1)]
        suffix = match.group(2) or ""
        turns = {"": 1, "+": 1, "++": 2, "2": 2, "2'": 3, "--": 3, "'": 4, "-": 4}[suffix]
        if match.group(1) == "R" and suffix:
            _minx_big_turn(image, _MEGAMINX_FACE_INDEX["DBR"], turns)
        elif match.group(1) == "D" and suffix:
            _minx_big_turn(image, _MEGAMINX_FACE_INDEX["D"], turns)
        else:
            _minx_turn(image, face, turns)
    return image


def _megaminx_face_geometry() -> tuple[list[list[list[Point]]], float, float]:
    """Build the 12-face, 11-sticker-per-face net used by the WCA visualizer."""
    center_radius = 30.0
    gap = 2.0
    x = center_radius * math.sqrt(2 * (1 - math.cos(0.6 * math.pi)))
    a = center_radius * math.cos(0.1 * math.pi)
    b = x * math.cos(0.1 * math.pi)
    c = x * math.cos(0.3 * math.pi)
    d = x * math.sin(0.1 * math.pi)
    e = x * math.sin(0.3 * math.pi)
    left_cx = gap + a + b + d / 2
    left_cy = gap + x + center_radius - d
    shift = left_cx + d * 0.6 + center_radius * (math.cos(0.1 * math.pi) + math.cos(0.2 * math.pi))

    placements = (
        (left_cx, left_cy, True),
        (left_cx - c, left_cy - e, False),
        (left_cx + c, left_cy - e, False),
        (left_cx + b, left_cy + d, False),
        (left_cx, left_cy + x, False),
        (left_cx - b, left_cy + d, False),
        (shift + gap + a + b, gap + x + center_radius, False),
        (shift + gap + a + b - c, gap + x + e + center_radius, True),
        (shift + gap + a, gap + x - d + center_radius, True),
        (shift + gap + a + b, gap + center_radius, True),
        (shift + gap + a + 2 * b, gap + x - d + center_radius, True),
        (shift + gap + a + b + c, gap + x + e + center_radius, True),
    )
    base_angles = (1.3, 1.7, 0.1, 0.5, 0.9)
    faces: list[list[list[Point]]] = []
    for cx, cy, point_up in placements:
        vertices: list[Point] = []
        for angle in base_angles:
            radians = (angle - (0.2 if point_up else 0.0)) * math.pi
            vertices.append((cx + center_radius * math.cos(radians), cy + center_radius * math.sin(radians)))
        xs, ys = [0.0] * 11, [0.0] * 11
        for i in range(5):
            nxt_x, nxt_y = vertices[(i + 1) % 5]
            xs[i] = 0.4 * nxt_x + 0.6 * vertices[i][0]
            ys[i] = 0.4 * nxt_y + 0.6 * vertices[i][1]
            xs[i + 5] = 0.6 * nxt_x + 0.4 * vertices[i][0]
            ys[i + 5] = 0.6 * nxt_y + 0.4 * vertices[i][1]
        inner: list[Point] = []
        for i in range(5):
            inner.append(_line_intersection(
                xs[i], ys[i], xs[5 + (3 + i) % 5], ys[5 + (3 + i) % 5],
                xs[(i + 1) % 5], ys[(i + 1) % 5], xs[5 + (4 + i) % 5], ys[5 + (4 + i) % 5],
            ))
        polygons: list[list[Point]] = [[] for _ in range(11)]
        polygons[10] = list(inner)
        for i in range(5):
            polygons[2 * i] = [
                vertices[i], (xs[i], ys[i]), inner[i], (xs[5 + (4 + i) % 5], ys[5 + (4 + i) % 5]),
            ]
            polygons[2 * i + 1] = [
                (xs[i], ys[i]), (xs[i + 5], ys[i + 5]), inner[(i + 1) % 5], inner[i],
            ]
        faces.append(polygons)
    unfold_width = 4 * math.cos(0.1 * math.pi) + 2 * math.cos(0.3 * math.pi)
    unfold_height = 2 + 3 * math.sin(0.3 * math.pi) + math.sin(0.1 * math.pi)
    return faces, unfold_width * 2 * center_radius + 3 * gap, unfold_height * center_radius + 2 * gap


_MEGAMINX_FACES, _MEGAMINX_WIDTH, _MEGAMINX_HEIGHT = _megaminx_face_geometry()
_MEGAMINX_UNIT = 30.0  # center_radius used while building the unit net above


def draw_megaminx_scramble(scramble: str, sticker_size: int = 32) -> Image.Image:
    """Draw the Megaminx state as the unfolded 12-pentagon net."""
    if sticker_size < 8:
        raise ValueError("sticker_size must be at least 8 pixels.")
    state = apply_megaminx_scramble(scramble)
    scale = (sticker_size * 1.2) / _MEGAMINX_UNIT
    width = math.ceil(_MEGAMINX_WIDTH * scale)
    height = math.ceil(_MEGAMINX_HEIGHT * scale)
    image = Image.new("RGB", (width, height), BACKGROUND)
    draw = ImageDraw.Draw(image)
    line_width = max(1, sticker_size // 22)
    for face in range(12):
        rotation = 0 if face == 0 else 1 if face <= 5 else 2
        polygons = _MEGAMINX_FACES[face]
        for position, polygon in enumerate(polygons):
            sticker = (position + 2 * rotation) % 10 if position < 10 else 10
            points = [(x * scale, y * scale) for x, y in polygon]
            _fill_polygon(draw, points, MEGAMINX_COLORS[state[face][sticker]], line_width)
    return image


# ─────────────────────────────────────────────
#  Dispatch
# ─────────────────────────────────────────────

SIDE_EVENT_RENDERERS = {
    "pyraminx": draw_pyraminx_scramble,
    "skewb": draw_skewb_scramble,
    "clock": draw_clock_scramble,
    "megaminx": draw_megaminx_scramble,
    "square1": draw_square1_scramble,
    "sq1": draw_square1_scramble,
}
