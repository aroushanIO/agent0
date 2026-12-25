"""Verify the saved Agent0 experiments and unpack a selected run locally."""
import argparse
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def verify():
    lines = (HERE / "SHA256SUMS").read_text(encoding="utf-8").splitlines()
    for line in lines:
        digest, name = line.split("  ", 1)
        path = ROOT / name
        if sha256(path.read_bytes()).hexdigest() != digest:
            raise SystemExit(f"Checksum mismatch for {name}")
    print(f"Verified {len(lines)} files")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    archives = {p.stem.removeprefix("Agent0-"): p for p in (HERE / "archives").glob("*.zip")}
    parser.add_argument("--unpack", choices=sorted(archives))
    parser.add_argument("--out", type=Path, default=HERE / "work")
    args = parser.parse_args()
    verify()
    if args.unpack:
        folder = args.out / args.unpack
        if folder.exists():
            parser.error(f"{folder} exists. Choose a different --out directory.")
        with ZipFile(archives[args.unpack]) as bundle:
            for member in bundle.namelist():
                if not (folder / member).resolve().is_relative_to(folder.resolve()):
                    parser.error("Unsafe archive path")
            folder.mkdir(parents=True)
            bundle.extractall(folder)
        print(folder)


if __name__ == "__main__":
    main()
