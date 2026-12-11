import argparse
from pathlib import Path
from . import LANGUAGES, encode, decode


def main():
    parser = argparse.ArgumentParser(description='Experimental LACE v1 / UTF-8 file conversion')
    sub = parser.add_subparsers(dest='operation', required=True)
    enc = sub.add_parser('encode', help='UTF-8 -> framed LACE')
    enc.add_argument('--lang', choices=tuple(LANGUAGES.values()), required=True)
    dec = sub.add_parser('decode', help='framed LACE -> UTF-8 (auto profile)')
    for p in (enc, dec):
        p.add_argument('input', type=Path)
        p.add_argument('output', type=Path)
    args = parser.parse_args()
    if args.input.resolve() == args.output.resolve():
        parser.error('input and output must be different files')
    try:
        data = args.input.read_bytes()
        result = encode(data.decode('utf-8'), args.lang) if args.operation == 'encode' else decode(data).encode('utf-8')
        args.output.write_bytes(result)
    except (OSError, UnicodeError, ValueError) as exc:
        parser.exit(1, f'lace: {exc}\n')
