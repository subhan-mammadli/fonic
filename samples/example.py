"""Small sample file used in the Fonic demo."""

import re


def process(data: str) -> str:
    """Turn arbitrary text into a URL-friendly slug."""
    text = data.strip().lower()
    text = re.sub(r"[^a-z0-9]+", "-", text)
    return text.strip("-")


def total(values: list[float]) -> float:
    """Return the sum of values, or 0 for an empty list."""
    return sum(values)


def main() -> None:
    print(process("Hello, CS50P World!"))
    print(total([1, 2, 3]))


if __name__ == "__main__":
    main()
