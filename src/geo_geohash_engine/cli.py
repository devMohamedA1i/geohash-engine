"""CLI for geo-geohash-engine."""

from __future__ import annotations

import argparse
import json

from . import __version__
from .core import cells_covering, decode, encode, neighbors


def build_parser():
    p = argparse.ArgumentParser(
        prog="geo-geohash-engine", description="Geohash encode/decode/neighbors."
    )
    sub = p.add_subparsers(dest="command", required=True)
    enc = sub.add_parser("encode", help="encode lat,lon")
    enc.add_argument("point")
    enc.add_argument("--precision", type=int, default=12)
    dec = sub.add_parser("decode", help="decode a geohash")
    dec.add_argument("geohash")
    nb = sub.add_parser("neighbors", help="8 neighboring cells")
    nb.add_argument("geohash")
    cover = sub.add_parser("covering", help="cells covering a bbox")
    cover.add_argument("--bbox", required=True, help="min_lat,min_lon,max_lat,max_lon")
    cover.add_argument("--precision", type=int, default=5)
    for cmd in (enc, dec, nb, cover):
        cmd.add_argument("--json", action="store_true")
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    if args.command == "encode":
        lat_text, _, lon_text = args.point.partition(",")
        result = {"geohash": encode(float(lat_text), float(lon_text), precision=args.precision)}
    elif args.command == "decode":
        result = decode(args.geohash)
    elif args.command == "neighbors":
        result = neighbors(args.geohash)
    else:
        parts = [float(x) for x in args.bbox.split(",")]
        bbox = {"min_lat": parts[0], "min_lon": parts[1], "max_lat": parts[2], "max_lon": parts[3]}
        result = {"cells": cells_covering(bbox, args.precision)}
    print(json.dumps(result, indent=2) if args.json else result)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
