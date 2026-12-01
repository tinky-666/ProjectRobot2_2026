"""Print SHA-256 of a camera-exported sample file without copying it."""

import argparse
import hashlib
from pathlib import Path


def file_digest(path):
    with path.open("rb") as sample:
        return hashlib.file_digest(sample, "sha256").hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("sample", type=Path)
    args = parser.parse_args()
    try:
        print("SHA-256=" + file_digest(args.sample))
    except OSError as error:
        parser.exit(1, f"Could not read the sample: {error}\n")


if __name__ == "__main__":
    main()
