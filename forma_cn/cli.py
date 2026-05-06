"""Command-line interface for FormaCN.

Usage
-----
    formacn file.docx ...
    formacn "*.docx"
    formacn file.docx --suffix _v2 --out-dir ./formatted
"""

import argparse
import glob
import sys
import os

from . import __version__
from .formatter import FormatEngine


def build_parser():
    p = argparse.ArgumentParser(
        prog="formacn",
        description="Format Chinese legal / contract documents per GB/T 9704—2012.",
    )
    p.add_argument(
        "files",
        metavar="FILE",
        nargs="+",
        help="One or more .docx file paths (globs supported)",
    )
    p.add_argument(
        "--suffix",
        default="_格式化",
        help="Suffix inserted before .docx extension (default: _格式化)",
    )
    p.add_argument(
        "--out-dir",
        default=None,
        help="Output directory (default: same as input file)",
    )
    p.add_argument(
        "--version",
        action="version",
        version=f"%(prog)s {__version__}",
    )
    return p


def expand_paths(patterns):
    """Resolve glob patterns into real file paths."""
    files = []
    for p in patterns:
        expanded = glob.glob(p, recursive=False)
        if expanded:
            files.extend(expanded)
        elif os.path.isfile(p):
            files.append(p)
        else:
            print(f"⚠  no matches for: {p}", file=sys.stderr)
    return files


def main(argv=None):
    args = build_parser().parse_args(argv)
    files = expand_paths(args.files)

    if not files:
        print("✗  no .docx files found", file=sys.stderr)
        sys.exit(1)

    successes = 0
    for fp in files:
        if not fp.lower().endswith(".docx"):
            print(f"⏭  skipping non-docx: {fp}", file=sys.stderr)
            continue

        print(f"  formatting: {fp}")
        try:
            engine = FormatEngine(fp)
            engine.run()

            out_dir = args.out_dir or os.path.dirname(fp) or "."
            os.makedirs(out_dir, exist_ok=True)

            base = os.path.basename(fp)
            name, ext = os.path.splitext(base)
            out_path = os.path.join(out_dir, f"{name}{args.suffix}{ext}")

            engine.save(out_path)
            print(f"  ✓  → {out_path}")
            successes += 1
        except Exception as e:
            print(f"  ✗  {e}", file=sys.stderr)

    print(f"\nDone: {successes}/{len(files)} files formatted.")
    return 0 if successes == len(files) else 1


if __name__ == "__main__":
    sys.exit(main())
