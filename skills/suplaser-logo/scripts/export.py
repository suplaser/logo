"""Export selected assets from the bundle, a local checkout, or GitHub Pages."""
import argparse
import hashlib
import json
from pathlib import Path
from urllib.parse import quote
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parents[1]
BUNDLE = ROOT / "assets"
INDEX = json.loads((BUNDLE / "catalog.json").read_text(encoding="utf-8"))
SITE = "https://suplaser.github.io/logo/"


def read_asset(name, source=None):
    path, expected = INDEX[name]
    if source:
        data = (source / path).read_bytes()
    elif (BUNDLE / name).is_file():
        data = (BUNDLE / name).read_bytes()
    elif (ROOT.parent.parent / path).is_file():
        data = (ROOT.parent.parent / path).read_bytes()
    else:
        with urlopen(SITE + quote(path) + "?h=" + expected[:10], timeout=25) as response:
            data = response.read()
    if hashlib.sha256(data).hexdigest() != expected:
        raise ValueError(f"{name} checksum mismatch. Check the source or update the skill.")
    return data


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("files", nargs="*", help="asset names as shown by --list")
    parser.add_argument("--list", nargs="?", const="", metavar="FILTER", help="list matching names and sources")
    parser.add_argument("--source", type=Path, help="local suplaser/logo repository root (offline)")
    parser.add_argument("--out", type=Path, help="destination directory")
    args = parser.parse_args()
    if args.list is not None:
        for name, (path, _) in INDEX.items():
            if args.list.casefold() in (name + " " + path).casefold():
                print(name, path, sep="\t")
        return
    if not args.files or args.out is None:
        parser.error("Supply one or more asset names and --out DIR, or use --list.")
    unknown = set(args.files).difference(INDEX)
    if unknown:
        parser.error("Unknown asset(s): " + ", ".join(sorted(unknown)) + ". Use --list.")
    try:
        pending = {}
        for name in dict.fromkeys(args.files):
            dest = args.out / name
            if dest.exists() or dest.is_symlink():
                if not dest.is_symlink() and dest.is_file() and hashlib.sha256(dest.read_bytes()).hexdigest() == INDEX[name][1]:
                    print("Unchanged", dest)
                    continue
                parser.error(f"{dest} already exists. Select a new output directory.")
            pending[dest] = read_asset(name, args.source)
        args.out.mkdir(parents=True, exist_ok=True)
        for dest, data in pending.items():
            with dest.open("xb") as f:
                f.write(data)
            print("Saved", dest)
    except (OSError, ValueError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
