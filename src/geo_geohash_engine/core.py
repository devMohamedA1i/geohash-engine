"""Geohash encoding/decoding, bounding boxes, and neighbor search."""

from __future__ import annotations

BASE32 = "0123456789bcdefghjkmnpqrstuvwxyz"
_BITS = {ch: format(i, "05b") for i, ch in enumerate(BASE32)}


def encode(lat, lon, precision=12):
    lat_range, lon_range = [-90.0, 90.0], [-180.0, 180.0]
    bits = []
    even = True
    while len(bits) < precision * 5:
        if even:
            mid = sum(lon_range) / 2
            if lon >= mid:
                bits.append("1")
                lon_range[0] = mid
            else:
                bits.append("0")
                lon_range[1] = mid
        else:
            mid = sum(lat_range) / 2
            if lat >= mid:
                bits.append("1")
                lat_range[0] = mid
            else:
                bits.append("0")
                lat_range[1] = mid
        even = not even
    out = []
    for i in range(0, len(bits), 5):
        out.append(BASE32[int("".join(bits[i : i + 5]), 2)])
    return "".join(out)


def decode(geohash):
    lat_range, lon_range = [-90.0, 90.0], [-180.0, 180.0]
    even = True
    for ch in str(geohash).lower():
        if ch not in BASE32:
            raise ValueError(f"invalid geohash character: {ch}")
        for bit in _BITS[ch]:
            ranges = lon_range if even else lat_range
            mid = sum(ranges) / 2
            if bit == "1":
                ranges[0] = mid
            else:
                ranges[1] = mid
            even = not even
    lat = sum(lat_range) / 2
    lon = sum(lon_range) / 2
    return {
        "lat": lat,
        "lon": lon,
        "lat_error": (lat_range[1] - lat_range[0]) / 2,
        "lon_error": (lon_range[1] - lon_range[0]) / 2,
        "bbox": {
            "min_lat": lat_range[0],
            "max_lat": lat_range[1],
            "min_lon": lon_range[0],
            "max_lon": lon_range[1],
        },
    }


def neighbors(geohash):
    decoded = decode(geohash)
    lat, lon = decoded["lat"], decoded["lon"]
    height = decoded["bbox"]["max_lat"] - decoded["bbox"]["min_lat"]
    width = decoded["bbox"]["max_lon"] - decoded["bbox"]["min_lon"]
    precision = len(geohash)
    result = {}
    for name, dlat, dlon in [
        ("n", height, 0),
        ("ne", height, width),
        ("e", 0, width),
        ("se", -height, width),
        ("s", -height, 0),
        ("sw", -height, -width),
        ("w", 0, -width),
        ("nw", height, -width),
    ]:
        nlat = max(-90.0, min(90.0, lat + dlat))
        nlon = ((lon + dlon + 540) % 360) - 180
        result[name] = encode(nlat, nlon, precision)
    return result


def cells_covering(bbox, precision):
    """Geohash cells at precision intersecting bbox (sampled grid cover)."""
    min_lat, min_lon = bbox["min_lat"], bbox["min_lon"]
    max_lat, max_lon = bbox["max_lat"], bbox["max_lon"]
    step_lat = max(1e-9, (max_lat - min_lat) / 20)
    step_lon = max(1e-9, (max_lon - min_lon) / 20)
    cells = set()
    lat = min_lat
    while lat <= max_lat:
        lon = min_lon
        while lon <= max_lon:
            cells.add(encode(lat, lon, precision))
            lon += step_lon
        lat += step_lat
    # also include corners exactly
    for la in (min_lat, max_lat):
        for lo in (min_lon, max_lon):
            cells.add(encode(la, lo, precision))
    return sorted(cells)
