from dataclasses import dataclass
from collections import Counter
import argparse
import json
from pathlib import Path
import sys

@dataclass
class Result:
    top: list[tuple[str, int]]
    skipped: int


def top_speakers(
    path: str | Path,
    case: str | None = None,
    house: str | None = None,
    n: int = 5
) -> Result:
    """
    Returns the top speakers in a JSON Lines file.

    Args:
        path: Path to the JSONL file.
        case: Optional case to filter by.
        house: Optional house to filter by (case-insensitive).
        n: Maximum number of speakers to return.

    Returns:
        Result containing:
            top: List of (speaker, count) pairs.
            skipped: Number of malformed lines.
    """

    if n <= 0:
        raise ValueError("n must be greater than 0")

    counts: Counter[str] = Counter()
    skipped = 0

    with open(path, "r", encoding="utf-8", errors='replace') as file:
        for line in file:

            # Ignore blank lines
            if not line.strip():
                continue

            # Parse each line independently
            try:
                speech = json.loads(line)
            except json.JSONDecodeError:
                skipped += 1
                continue

            # Only JSON objects are valid
            if not isinstance(speech, dict):
                skipped += 1
                continue

            # Extract and validate speaker
            speaker = speech.get("speaker")

            if not isinstance(speaker, str):
                continue

            speaker = speaker.strip()

            if not speaker:
                continue

            # Filter by case
            if case is not None:
                cases = speech.get("cases", [])

                if not isinstance(cases, list) or case not in cases:
                    continue

            # Filter by house
            if house is not None:
                speech_house = speech.get("house")

                if not isinstance(speech_house, str):
                    continue

                if speech_house.lower() != house.lower():
                    continue

            # Count valid speeches
            counts[speaker] += 1

    # Sort by count descending, then name ascending
    sorted_speakers = sorted(
        counts.items(),
        key=lambda item: (-item[1], item[0])
    )

    return Result(
        top=sorted_speakers[:n],
        skipped=skipped
    )


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Find the most frequent speakers in a JSONL file."
    )

    parser.add_argument("path", type=str)
    parser.add_argument("--case", type=str, default=None)
    parser.add_argument("--house", type=str, default=None)
    parser.add_argument("--n", type=int, default=5)

    args = parser.parse_args()

    if args.n <= 0:
        sys.stderr.write("n cannot be 0 or negative, please try again.\n")
        sys.exit(2)

    results = top_speakers(
        path=args.path,
        case=args.case,
        house=args.house,
        n=args.n
    )

    for speaker, count in results.top:
        print(f"{count}\t{speaker}")

    if results.skipped > 0:
        print(f"skipped: {results.skipped}")


if __name__ == "__main__":
    main()
