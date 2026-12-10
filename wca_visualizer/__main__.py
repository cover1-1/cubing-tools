"""Command-line entry point for the WCA scramble visualizer."""

import argparse

from .visualizer import display_all_scrambles


def main() -> None:
    parser = argparse.ArgumentParser(description="Draw a visual scramble sheet for all WCA events.")
    parser.add_argument("-o", "--output", default="wca_scrambles.png", help="PNG file to create")
    parser.add_argument("--multi-blind-cubes", type=int, default=3, help="Number of 3x3 scrambles in Multi-Blind")
    parser.add_argument("--no-show", action="store_true", help="Create the PNG without opening it")
    args = parser.parse_args()
    output = display_all_scrambles(args.output, multi_blind_cubes=args.multi_blind_cubes, show=not args.no_show)
    print(f"Saved visual scramble sheet to {output.resolve()}")


if __name__ == "__main__":
    main()
