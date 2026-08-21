import re
from pathlib import Path


def load_numbers(filename: Path) -> list[float]:
    """Return decimal values found in a text file."""
    numbers = []
    with filename.open(encoding="utf-8") as file:
        for line in file:
            numbers.extend(float(value) for value in re.findall(r"\b\d+\.\d+\b", line))
    return numbers


def main() -> None:
    numbers = load_numbers(Path(__file__).with_name("data.txt"))
    results = sorted(number for number in numbers if number <= 2.15)
    duplicate_count = sum(
        current == previous for previous, current in zip(results, results[1:])
    )

    print("Total numbers found:", len(numbers))
    print(duplicate_count, len(results), results)


if __name__ == "__main__":
    main()

