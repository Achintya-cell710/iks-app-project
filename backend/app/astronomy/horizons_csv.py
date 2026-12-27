"""Strict parser for JPL Horizons observer quantity 31 CSV output."""
import csv
import math
import re

def parse_quantity_31(payload: dict) -> tuple[float, float]:
    if payload.get("error"):
        raise RuntimeError(f"Horizons API error: {payload['error']}")
    result = payload.get("result", "")
    match = re.search(r"\$\$SOE\s*(.*?)\s*\$\$EOE", result, re.S)
    if not match:
        raise RuntimeError("Horizons response did not contain an ephemeris data block")
    header_lines = [line for line in result[:match.start()].splitlines() if line.strip()]
    header = next((line for line in reversed(header_lines)
                   if "ObsEcLon" in line and "ObsEcLat" in line), None)
    if header is None:
        raise RuntimeError("Horizons response is missing named ObsEcLon/ObsEcLat CSV columns")
    columns = [value.strip() for value in next(csv.reader([header]))]
    try:
        lon_index = next(i for i, value in enumerate(columns) if "ObsEcLon" in value)
        lat_index = next(i for i, value in enumerate(columns) if "ObsEcLat" in value)
    except StopIteration as exc:
        raise RuntimeError("Horizons CSV header does not identify ecliptic coordinates") from exc
    rows = [line for line in match.group(1).splitlines() if line.strip()]
    if not rows:
        raise RuntimeError("Horizons response contained no ephemeris rows")
    values = next(csv.reader([rows[0]]))
    if max(lon_index, lat_index) >= len(values):
        raise RuntimeError("Horizons CSV row does not match its header")
    try:
        longitude, latitude = float(values[lon_index].strip()), float(values[lat_index].strip())
    except ValueError as exc:
        raise RuntimeError("Horizons CSV ecliptic coordinates are not numeric") from exc
    if not math.isfinite(longitude) or not math.isfinite(latitude):
        raise RuntimeError("Horizons CSV ecliptic coordinates are not finite")
    return longitude % 360.0, latitude
