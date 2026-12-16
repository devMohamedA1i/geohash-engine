import json

from geo_geohash_engine import cells_covering, decode, encode, neighbors
from geo_geohash_engine.cli import main


def test_known_geohash():
    # Wikipedia example: 57.64911, 10.40744 -> u4pruydqqvj
    assert encode(57.64911, 10.40744, precision=11) == "u4pruydqqvj"
    decoded = decode("u4pruydqqvj")
    assert abs(decoded["lat"] - 57.64911) < 0.001
    assert abs(decoded["lon"] - 10.40744) < 0.001


def test_neighbors_and_covering():
    center = encode(48.85, 2.35, precision=6)
    nbrs = neighbors(center)
    assert set(nbrs) == {"n", "ne", "e", "se", "s", "sw", "w", "nw"}
    assert all(len(v) == 6 for v in nbrs.values())
    cells = cells_covering(
        {"min_lat": 48.8, "min_lon": 2.3, "max_lat": 48.9, "max_lon": 2.4}, precision=5
    )
    assert cells and all(len(c) == 5 for c in cells)


def test_cli(capsys):
    assert main(["encode", "57.64911,10.40744", "--precision", "11", "--json"]) == 0
    assert json.loads(capsys.readouterr().out)["geohash"] == "u4pruydqqvj"
