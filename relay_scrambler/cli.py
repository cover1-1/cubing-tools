try:  # Supports both `python cli.py` and package imports.
    from .scramblers import PUZZLES
except ImportError:
    from scramblers import PUZZLES

EVENTS = {
    2: ("2x2", PUZZLES["2x2"]), 3: ("3x3", PUZZLES["3x3"]),
    4: ("4x4", PUZZLES["4x4"]), 5: ("5x5", PUZZLES["5x5"]),
    6: ("6x6", PUZZLES["6x6"]), 7: ("7x7", PUZZLES["7x7"]),
    8: ("Pyraminx", PUZZLES["pyraminx"]), 9: ("Clock", PUZZLES["clock"]),
    10: ("Skewb", PUZZLES["skewb"]), 11: ("Megaminx", PUZZLES["megaminx"]),
    12: ("3x3 OH", PUZZLES["3x3"]), 13: ("Square-1", PUZZLES["sq1"]),
}


def main() -> None:
    while True:
        answer = input("Generate a relay? (y/n): ").lower().strip()
        if answer == "n":
            break
        if answer != "y":
            print("Please enter y or n.")
            continue

        print({number: name for number, (name, _) in EVENTS.items()})
        selections = input("Pick event numbers, separated by spaces: ").split()
        for position, selection in enumerate(selections, start=1):
            try:
                name, generator = EVENTS[int(selection)]
            except (KeyError, ValueError):
                print(f"Skipping invalid event: {selection}")
                continue
            print(f"{position}. {name}: {generator()}")


if __name__ == "__main__":
    main()
