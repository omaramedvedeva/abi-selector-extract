# Command line interface for ABI extraction.
import argparse
import json
import sys

from . import __version__
from .abi import extract, load_abi

def build_parser():
    parser = argparse.ArgumentParser(prog='abiextract', description='Extract function selectors and event topics from an ABI JSON file.')
    parser.add_argument('path', help='path to an ABI JSON file')
    parser.add_argument('--selectors', action='store_true', help='print function selectors only')
    parser.add_argument('--events', action='store_true', help='print event topics only')
    parser.add_argument('--json', action='store_true', help='emit JSON output')
    parser.add_argument('--version', action='version', version='%(prog)s ' + __version__)
    return parser

def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        rows = extract(load_abi(args.path))
    except (OSError, json.JSONDecodeError, ValueError) as exc:
        print('abiextract: ' + str(exc), file=sys.stderr)
        return 2
    if args.selectors and not args.events:
        rows = [row for row in rows if row['kind'] == 'function']
    elif args.events and not args.selectors:
        rows = [row for row in rows if row['kind'] == 'event']
    if args.json:
        print(json.dumps(rows, indent=2))
        return 0
    for row in rows:
        print('{:8} {}  {}'.format(row['kind'], row['hash'], row['signature']))
    return 0

if __name__ == '__main__':
    raise SystemExit(main())
