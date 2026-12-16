# geo-geohash-engine

Geohash encoder/decoder with bounding boxes and 8-neighbor prefix search. A Python package for geospatial geometry, spatial indexing, and routing that runs locally, with a test suite designed to pass completely offline.

## Problem

Geohashes turn coordinates into sortable prefixes — perfect for prefix range queries. This engine encodes/decodes per the standard interleaving and expands neighbor cells.

## Quickstart

1. Install:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

2. Encode a point:

```bash
geo-geohash-engine encode "57.64911,10.40744" --precision 11 --json
```

3. Neighbors of a cell:

```bash
geo-geohash-engine neighbors u4pruydqqvj --json
```

## Architecture

Bits interleave longitude/latitude bisection into the base32 alphabet (no a/i/l/o). Neighbors shift by one cell height/width with dateline wrap and pole clamping; `cells_covering` samples a bbox grid at the requested precision.

## Usage

```python
from geo_geohash_engine import encode, decode

code = encode(48.85, 2.35)
print(decode(code)["lat"])
```

CLI commands: `encode LAT,LON [--precision]`, `decode HASH`, `neighbors HASH`, and `covering --bbox ...`, each with `--json`.

## License

Apache-2.0. See [LICENSE](LICENSE).
