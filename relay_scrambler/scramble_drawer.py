"""State-based, csTimer-inspired 2D scramble drawings.

Each renderer applies the moves to the puzzle's real state and draws the
result: a flat U/L/F/R/B/D net for cubes and side-event diagrams from
``side_drawers``.  It is intentionally dependency-light: Pillow is the only
external package, and the returned ``Image`` can be used anywhere.
"""

from __future__ import annotations

import re
from collections.abc import Iterable

from PIL import Image, ImageDraw

try:  # Supports both package imports and `python app.py`.
    from .side_drawers import SIDE_EVENT_RENDERERS
except ImportError:
    from side_drawers import SIDE_EVENT_RENDERERS


Color = str
Vector = tuple[int, int, int]
Sticker = tuple[Vector, Vector, Color]

# Same conventional scheme as csTimer's default cube palette: U/R/F/D/L/B.
COLORS: dict[str, Color] = {
    "U": "#ffef00",
    "R": "#ff8000",
    "F": "#00a651",
    "D": "#ffffff",
    "L": "#ed1c24",
    "B": "#0051ba",
}
FACE_NORMALS: dict[str, Vector] = {
    "U": (0, 1, 0), "R": (1, 0, 0), "F": (0, 0, 1),
    "D": (0, -1, 0), "L": (-1, 0, 0), "B": (0, 0, -1),
}
FACE_POSITIONS: dict[str, tuple[int, int]] = {
    "U": (1, 0), "L": (0, 1), "F": (1, 1), "R": (2, 1), "B": (3, 1), "D": (1, 2),
}
MOVE_RE = re.compile(r"^(?:(\d+))?([URFDLB])([wW]?)(2|')?$")


def _rotate(vector: Vector, axis: int, direction: int) -> Vector:
    """Rotate a coordinate vector 90 degrees around x/y/z, repeatedly if needed."""
    x, y, z = vector
    for _ in range(direction % 4):
        if axis == 0:
            x, y, z = x, -z, y
        elif axis == 1:
            x, y, z = z, y, -x
        else:
            x, y, z = -y, x, z
    return x, y, z


def _solved_stickers(size: int) -> list[Sticker]:
    maximum = size - 1
    values = range(-maximum, maximum + 1, 2)
    stickers: list[Sticker] = []
    for face, normal in FACE_NORMALS.items():
        for row in values:
            for col in values:
                if face in "UD":
                    position = (col, maximum if face == "U" else -maximum, row)
                elif face in "RL":
                    position = (maximum if face == "R" else -maximum, row, col)
                else:
                    position = (col, row, maximum if face == "F" else -maximum)
                stickers.append((position, normal, face))
    return stickers


def _move_layers(token: str, size: int) -> tuple[str, list[int], int] | None:
    match = MOVE_RE.match(token)
    if not match:
        return None
    amount, face, wide, suffix = match.groups()
    amount_value = int(amount) if amount else 1
    if wide:
        layers = list(range(min(amount_value, size)))
    elif amount:
        # `2R` on 6x6/7x7 refers to the second inner slice, not 2Rw.
        layers = [amount_value - 1]
    else:
        layers = [0]
    if any(layer >= size for layer in layers):
        return None
    turns = 2 if suffix == "2" else 3 if suffix == "'" else 1
    return face, layers, turns


def apply_cube_scramble(scramble: str, size: int) -> list[Sticker]:
    """Apply standard outer, wide, and inner-slice cube moves to a sticker state."""
    if size < 2:
        raise ValueError("Cube size must be at least 2.")
    stickers = _solved_stickers(size)
    maximum = size - 1

    for token in scramble.replace("\n", " ").split():
        parsed = _move_layers(token, size)
        if parsed is None:
            continue
        face, layers, turns = parsed
        normal = FACE_NORMALS[face]
        axis = next(index for index, value in enumerate(normal) if value)
        axis_sign = normal[axis]
        # Clockwise direction while looking directly at the named face.
        clockwise = {"U": 3, "D": 1, "R": 1, "L": 3, "F": 3, "B": 1}[face]
        target_values = {axis_sign * (maximum - 2 * layer) for layer in layers}
        next_state: list[Sticker] = []
        for position, sticker_normal, color in stickers:
            if position[axis] in target_values:
                next_state.append((_rotate(position, axis, clockwise * turns), _rotate(sticker_normal, axis, clockwise * turns), color))
            else:
                next_state.append((position, sticker_normal, color))
        stickers = next_state
    return stickers


def _face_coordinates(face: str, position: Vector, size: int) -> tuple[int, int]:
    """Map a 3D sticker position to row/column in a readable conventional net."""
    x, y, z = position
    maximum = size - 1
    to_index = lambda value: (value + maximum) // 2
    if face == "U":
        return to_index(z), to_index(x)
    if face == "D":
        return to_index(-z), to_index(x)
    if face == "F":
        return to_index(-y), to_index(x)
    if face == "B":
        return to_index(-y), to_index(-x)
    if face == "R":
        return to_index(-y), to_index(-z)
    return to_index(-y), to_index(z)


def _as_face_grids(stickers: Iterable[Sticker], size: int) -> dict[str, list[list[Color]]]:
    grids = {face: [["#444444"] * size for _ in range(size)] for face in FACE_NORMALS}
    normal_to_face = {normal: face for face, normal in FACE_NORMALS.items()}
    for position, normal, color in stickers:
        face = normal_to_face[normal]
        row, col = _face_coordinates(face, position, size)
        grids[face][row][col] = COLORS[color]
    return grids


def draw_cube_scramble(scramble: str, size: int = 3, sticker_size: int = 32) -> Image.Image:
    """Return a clean, state-based flat net for an NxN cube scramble.

    Args:
        scramble: Standard cube notation, including wide moves such as ``3Rw``.
        size: Cube dimension from 2 through 7.
        sticker_size: Pixel width/height of one sticker.
    """
    if sticker_size < 8:
        raise ValueError("sticker_size must be at least 8 pixels.")
    grids = _as_face_grids(apply_cube_scramble(scramble, size), size)
    gap = max(2, sticker_size // 14)
    padding = sticker_size // 2
    face_width = size * sticker_size + (size - 1) * gap
    image = Image.new("RGB", (padding * 2 + face_width * 4, padding * 2 + face_width * 3), "#f8f8f8")
    draw = ImageDraw.Draw(image)
    for face, (face_x, face_y) in FACE_POSITIONS.items():
        start_x = padding + face_x * face_width
        start_y = padding + face_y * face_width
        for row, colors in enumerate(grids[face]):
            for column, color in enumerate(colors):
                x0 = start_x + column * (sticker_size + gap)
                y0 = start_y + row * (sticker_size + gap)
                draw.rectangle((x0, y0, x0 + sticker_size - 1, y0 + sticker_size - 1), fill=color, outline="#202020", width=1)
    return image


def draw_scramble(event: str, scramble: str, sticker_size: int = 32) -> Image.Image:
    """Draw a WCA event scramble as a flat net or side-event diagram.

    Supports the 2x2 through 7x7 cubes (including BLD/OH/FMC aliases) plus
    Pyraminx, Skewb, Clock, Megaminx, and Square-1.
    """
    normalized = event.lower().replace(" ", "").replace("-", "").replace("_", "")
    side_renderer = SIDE_EVENT_RENDERERS.get(normalized)
    if side_renderer is not None:
        return side_renderer(scramble, sticker_size)
    sizes = {
        "2x2": 2, "22": 2, "3x3": 3, "33": 3, "3bld": 3, "3oh": 3, "3x3oh": 3, "fmc": 3,
        "4x4": 4, "44": 4, "4bld": 4, "5x5": 5, "55": 5, "5bld": 5,
        "6x6": 6, "66": 6, "7x7": 7, "77": 7,
    }
    try:
        return draw_cube_scramble(scramble, sizes[normalized], sticker_size)
    except KeyError as error:
        raise ValueError(f"No state renderer is implemented for '{event}'.") from error
