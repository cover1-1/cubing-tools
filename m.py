'''
from cubescrambler import scrambler222, scrambler333, scrambler444, scrambler555, scrambler666, scrambler777, skewbScrambler, pyraminxScrambler, megaminxScrambler, clockScrambler, squareOneScrambler



i =0
c = {2:scrambler222.get_WCA_scramble, 3:scrambler333.get_WCA_scramble, 4:scrambler444.get_WCA_scramble, 5:scrambler555.get_WCA_scramble, 6:scrambler666.get_WCA_scramble,
    7:scrambler777.get_WCA_scramble,8:pyraminxScrambler.get_WCA_scramble, 9:clockScrambler.get_WCA_scramble, 10:skewbScrambler.get_WCA_scramble, 11:lambda:megaminxScrambler.get_WCA_scramble(70),
    12:scrambler333.get_WCA_scramble, 13:squareOneScrambler.get_WCA_scramble
    }    


f = open("scrams.txt", 'w')
ls=[]
for j in range(2, 13):
    i=0
    while i < 25:
        ls.append(c[int(j)]())
        i+=1


for l in ls:
    #print(l)
    f.write(l)
    f.write('\n')
f.close()

'''

#!/usr/bin/env python3
"""
Scramble Generator for WCA Puzzles
Supports: 2x2, 3x3, 4x4, 5x5, 6x6, 7x7, Megaminx, Pyraminx, Skewb, Clock, Square-1
"""

import random
import argparse


# ─────────────────────────────────────────────
#  NxN Cube Scramblers (2x2 – 7x7)
# ─────────────────────────────────────────────

def _cube_scramble(size: int, length: int) -> str:
    """Generic NxN cube scramble generator."""
    faces = ["U", "D", "L", "R", "F", "B"]
    opposites = {"U": "D", "D": "U", "L": "R", "R": "L", "F": "B", "B": "F"}
    modifiers = ["", "'", "2"]

    # For bigger cubes we have inner slice moves too
    # e.g. 4x4 has 2w moves, 5x5 has 2w and 3w, etc.
    def get_move_pool(face):
        moves = [face]  # outer layer
        if size >= 4:
            moves.append(f"2{face}w")  # second layer wide
        if size >= 5:
            moves.append(f"3{face}w")  # third layer wide (center on 5x5)
        if size >= 6:
            moves.append(f"2{face}")   # inner slice (non-wide notation for 6x6+)
        if size >= 7:
            moves.append(f"3{face}")   # another inner slice for 7x7
        return moves

    scramble = []
    last_face = None
    second_last_face = None

    while len(scramble) < length:
        face = random.choice(faces)
        # Avoid same face or opposite face back-to-back on the same axis
        if face == last_face:
            continue
        if second_last_face and face == second_last_face and opposites[face] == last_face:
            continue

        pool = get_move_pool(face)
        move = random.choice(pool)
        mod = random.choice(modifiers)
        scramble.append(move + mod)

        second_last_face = last_face
        last_face = face

    return " ".join(scramble)


def scramble_2x2(length: int = 11) -> str:
    """2x2 scramble – only R, U, F moves (standard practice)."""
    faces = ["R", "U", "F"]
    opposites = {"R": "L", "U": "D", "F": "B"}
    modifiers = ["", "'", "2"]
    scramble = []
    last_face = None

    while len(scramble) < length:
        face = random.choice(faces)
        if face == last_face:
            continue
        scramble.append(face + random.choice(modifiers))
        last_face = face

    return " ".join(scramble)


def scramble_3x3(length: int = 20) -> str:
    return _cube_scramble(3, length)

def scramble_4x4(length: int = 40) -> str:
    return _cube_scramble(4, length)

def scramble_5x5(length: int = 60) -> str:
    return _cube_scramble(5, length)

def scramble_6x6(length: int = 80) -> str:
    return _cube_scramble(6, length)

def scramble_7x7(length: int = 100) -> str:
    return _cube_scramble(7, length)


# ─────────────────────────────────────────────
#  Megaminx
# ─────────────────────────────────────────────

def scramble_megaminx(length: int = 70) -> str:
    """
    WCA-style Megaminx scramble.
    Uses the standard notation: R++/R--, D++/D-- repeated in 7-move rows,
    with a U move at the end of each row.
    """
    lines = []
    total_rows = length // 7  # typically 10 rows of 7 = 70 moves
    for _ in range(total_rows):
        row = []
        for _ in range(3):
            row.append(random.choice(["R++", "R--"]))
            row.append(random.choice(["D++", "D--"]))
        row.append(random.choice(["R++", "R--"]))
        row.append(random.choice(["U", "U'"]))
        lines.append(" ".join(row))
    return "\n".join(lines)


# ─────────────────────────────────────────────
#  Pyraminx
# ─────────────────────────────────────────────

def scramble_pyraminx(length: int = 11) -> str:
    """
    Pyraminx scramble.
    Outer moves: U, L, R, B (with ' modifier)
    Tip moves: u, l, r, b (with ' modifier)
    Tips are appended at the start (1-4 random tip moves).
    """
    outer = ["U", "L", "R", "B"]
    tips = ["u", "l", "r", "b"]
    modifiers = ["", "'"]

    scramble = []
    last_move = None

    while len(scramble) < length:
        move = random.choice(outer)
        if move == last_move:
            continue
        scramble.append(move + random.choice(modifiers))
        last_move = move

    # Add 0-4 random tip moves at the beginning
    tip_moves = []
    for tip in random.sample(tips, random.randint(0, 4)):
        tip_moves.append(tip + random.choice(modifiers))

    return " ".join(tip_moves + scramble)


# ─────────────────────────────────────────────
#  Skewb
# ─────────────────────────────────────────────

def scramble_skewb(length: int = 11) -> str:
    """
    Skewb scramble.
    Moves: R, L, U, B (and their inverses).
    No two consecutive moves can be the same.
    """
    moves = ["R", "L", "U", "B"]
    modifiers = ["", "'"]
    scramble = []
    last_move = None

    while len(scramble) < length:
        move = random.choice(moves)
        if move == last_move:
            continue
        scramble.append(move + random.choice(modifiers))
        last_move = move

    return " ".join(scramble)


# ─────────────────────────────────────────────
#  Clock
# ─────────────────────────────────────────────

def scramble_clock(length: int = 12) -> str:
    """
    WCA-style Clock scramble.
    Format: pin states (UR, DR, DL, UL) followed by clock-face rotations,
    then a final y2 flip with more rotations.
    """
    pins = ["UR", "DR", "DL", "UL"]
    clock_names = ["UR", "DR", "DL", "UL", "U", "R", "D", "L", "ALL"]

    def clock_turn():
        val = random.randint(-5, 6)
        if val >= 0:
            return f"{val}+"
        else:
            return f"{abs(val)}-"

    # Pin configuration: each pin is either pressed (x) or not
    pin_state = " ".join(
        f"{p}{'x' if random.random() > 0.5 else ''}" for p in pins
    )

    # Front face moves
    front = " ".join(f"{name}{clock_turn()}" for name in clock_names[:4])

    # y2 then back face
    back_pins = " ".join(
        f"{p}{'x' if random.random() > 0.5 else ''}" for p in pins
    )
    back = " ".join(f"{name}{clock_turn()}" for name in clock_names[:4])

    return f"{pin_state} {front} y2 {back_pins} {back}"


# ─────────────────────────────────────────────
#  Square-1
# ─────────────────────────────────────────────

def scramble_sq1(length: int = 11) -> str:
    """
    Square-1 scramble.
    Format: alternating (top, bottom) slice moves and / slice cuts.
    Top/bottom values range from -5 to 6.
    """
    def layer_val():
        return random.randint(-5, 6)

    moves = []
    for _ in range(length):
        top = layer_val()
        bot = layer_val()
        moves.append(f"({top},{bot})")
        if random.random() > 0.3:
            moves.append("/")

    # Ensure it ends properly
    if moves and moves[-1] == "/":
        moves.pop()

    return " ".join(moves)


# ─────────────────────────────────────────────
#  Dispatcher
# ─────────────────────────────────────────────

PUZZLES = {
    "2x2":      scramble_2x2,
    "3x3":      scramble_3x3,
    "4x4":      scramble_4x4,
    "5x5":      scramble_5x5,
    "6x6":      scramble_6x6,
    "7x7":      scramble_7x7,
    "megaminx": scramble_megaminx,
    "pyraminx": scramble_pyraminx,
    "skewb":    scramble_skewb,
    "clock":    scramble_clock,
    "sq1":      scramble_sq1,
}


def generate(puzzle: str, count: int = 1) -> list[str]:
    """Generate `count` scrambles for the given puzzle."""
    key = puzzle.lower().replace("-", "").replace("_", "").replace("x", "x")
    # Normalise common aliases
    aliases = {
        "squareminx": "megaminx",
        "square1":    "sq1",
        "square-1":   "sq1",
        "22":         "2x2",
        "33":         "3x3",
        "44":         "4x4",
        "55":         "5x5",
        "66":         "6x6",
        "77":         "7x7",
    }
    key = aliases.get(key, key)

    if key not in PUZZLES:
        raise ValueError(
            f"Unknown puzzle '{puzzle}'. "
            f"Available: {', '.join(PUZZLES.keys())}"
        )

    return [PUZZLES[key]() for _ in range(count)]


# ─────────────────────────────────────────────
#  CLI
# ─────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(
        description="WCA puzzle scramble generator",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=f"Available puzzles: {', '.join(PUZZLES.keys())}"
    )
    parser.add_argument(
        "puzzle",
        nargs="?",
        default=None,
        help="Puzzle to scramble (default: show all)"
    )
    parser.add_argument(
        "-n", "--count",
        type=int,
        default=1,
        help="Number of scrambles to generate (default: 1)"
    )
    args = parser.parse_args()

    if args.puzzle is None:
        # Print one scramble for every puzzle
        width = max(len(k) for k in PUZZLES)
        print("─" * 60)
        for name in PUZZLES:
            scramble = generate(name)[0]
            print(f"{name.upper():<{width + 2}} {scramble}")
        print("─" * 60)
    else:
        scrambles = generate(args.puzzle, args.count)
        for i, s in enumerate(scrambles, 1):
            if args.count > 1:
                print(f"#{i}: {s}")
            else:
                print(s)


if __name__ == "__main__":
    main()