#!/usr/bin/env python3
import csv
from pathlib import Path

SRC = Path("data/raw/country_centroids.csv")
OUT = Path("neo4j/import/country_points.csv")

# Possible header names in the wild
H_COUNTRY = {"country", "Country", "name", "Name"}
H_ISO3    = {"Alpha-3 code", "alpha-3 code", "alpha3", "Alpha-3", "ISO3", "iso3", "Code", "code", "alpha-3"}
H_LAT     = {"Latitude (average)", "latitude (average)", "Latitude", "latitude", "lat", "Lat"}
H_LON     = {"Longitude (average)", "longitude (average)", "Longitude", "longitude", "lon", "Lon", "lng"}

def to_float(s):
    if s is None:
        return None
    s = str(s).strip().strip('"').strip("'")
    # normalize decimal comma -> dot
    s = s.replace(',', '.') if s.count(',') == 1 and s.count('.') == 0 else s
    try:
        return float(s)
    except ValueError:
        return None

def pick(colnames, candidates):
    for c in colnames:
        if c in candidates:
            return c
    return None

def main():
    if not SRC.exists():
        raise SystemExit(f"❌ Missing file: {SRC}")

    # Read a small sample to sniff delimiter
    sample = SRC.read_text(encoding="utf-8", errors="ignore")[:4096]
    try:
        dialect = csv.Sniffer().sniff(sample, delimiters=";,")
        delimiter = dialect.delimiter
    except Exception:
        delimiter = ';' if ';' in sample and ',' in sample else ','

    rows_out = []
    with SRC.open(newline="", encoding="utf-8", errors="ignore") as f:
        reader = csv.DictReader(f, delimiter=delimiter)
        cols = [c.strip() for c in reader.fieldnames or []]

        # Map headers
        country_col = pick(cols, H_COUNTRY) or "Country"
        iso3_col    = pick(cols, H_ISO3)
        lat_col     = pick(cols, H_LAT)
        lon_col     = pick(cols, H_LON)

        if not iso3_col or not lat_col or not lon_col:
            raise SystemExit(f"❌ Could not find required columns in {cols}\n"
                             f"   Need ISO3 in one of {sorted(H_ISO3)}\n"
                             f"   Need lat in one of  {sorted(H_LAT)}\n"
                             f"   Need lon in one of  {sorted(H_LON)}")

        for rec in reader:
            iso3 = (rec.get(iso3_col) or "").strip().upper().strip('"').strip("'")
            country = (rec.get(country_col) or "").strip().strip('"').strip("'")
            lat = to_float(rec.get(lat_col))
            lon = to_float(rec.get(lon_col))
            if not iso3 or len(iso3) != 3 or lat is None or lon is None:
                continue
            rows_out.append({"iso3": iso3, "country": country, "lat": lat, "lon": lon})

    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["iso3","country","lat","lon"])
        w.writeheader()
        w.writerows(rows_out)

    print(f"✅ wrote {OUT} with {len(rows_out)} rows")

if __name__ == "__main__":
    main()