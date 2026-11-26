"""CLI entry point for the Variant 16 configuration language."""
import argparse
import sys
from pathlib import Path

from parser import ConfigurationError, parse_and_convert


def build_parser():
    parser = argparse.ArgumentParser(
        description="Translate Variant 16 configuration language to YAML."
    )
    parser.add_argument(
        "-o", "--output", required=True,
        help="Path to the YAML output file."
    )
    return parser


def main():
    args = build_parser().parse_args()
    source = sys.stdin.read()

    try:
        yaml_text = parse_and_convert(source)
        Path(args.output).write_text(yaml_text, encoding="utf-8")
    except (ConfigurationError, OSError) as error:
        print(f"Ошибка: {error}", file=sys.stderr)
        return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
