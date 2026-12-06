"""Synchronize the standalone skills' copies of the research knowledge contract."""

import argparse
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "shared" / "knowledge-contract.md"
SKILLS = ("research-knowledge", "research-experiment", "research-assets")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="report stale or missing copies without writing")
    args = parser.parse_args()
    content = SOURCE.read_bytes()
    stale = []
    for skill in SKILLS:
        target = ROOT / skill / "references" / SOURCE.name
        if target.is_file() and target.read_bytes() == content:
            continue
        if args.check:
            stale.append(target.relative_to(ROOT))
        else:
            target.write_bytes(content)
            print(f"Updated {target.relative_to(ROOT)}")
    for path in stale:
        print(f"Out of sync: {path}")
    return int(bool(stale))


if __name__ == "__main__":
    raise SystemExit(main())
