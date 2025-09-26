#!/usr/bin/env python3
"""
ReliefWeb -> KG normalizer

Input:
  neo4j/import/reliefweb-disasters-list.csv  (as uploaded from HDX/ReliefWeb)

Outputs (to neo4j/import/):
  - places.csv          (Place nodes)
  - events.csv          (CrisisEvent nodes)
  - events_places.csv   (OCCURRED_IN edges)

Notes:
  - Skips the first metadata row (#meta+id etc.)
  - Handles primary country (one per row). If your file includes multi-country
    columns separately, we can extend to parse those too.
  - Trims dates to YYYY-MM-DD. Leaves empty end dates as "" (Neo4j will set NULL).
"""

import os
import sys
import csv
import pandas as pd

RAW_PATH = "neo4j/import/reliefweb-disasters-list.csv"
OUT_DIR  = "neo4j/import"

PLACES_PATH = os.path.join(OUT_DIR, "places.csv")
EVENTS_PATH = os.path.join(OUT_DIR, "events.csv")
EDGES_PATH  = os.path.join(OUT_DIR, "events_places.csv")

REQUIRED_COLS = [
    "id",
    "name",
    "status",
    "glide",
    "primary_type-name",
    "date-event",
    "date-created",
    "date-changed",
    "url_alias",
    "primary_country-iso3",
    "primary_country-name",
]

def trim_date(val: str) -> str:
    if pd.isna(val) or not str(val).strip():
        return ""
    # keep only YYYY-MM-DD
    return str(val).strip()[:10]

def main() -> int:
    if not os.path.exists(RAW_PATH):
        print(f"!! Input not found: {RAW_PATH}")
        return 1

    df = pd.read_csv(RAW_PATH, dtype=str).fillna("")

    # Drop the metadata row (first row has "#meta+id" etc.)
    if not df.empty and df.iloc[0]["id"].startswith("#meta+"):
        df = df.iloc[1:].copy()

    # Verify required columns exist (case-sensitive for this export)
    missing = [c for c in REQUIRED_COLS if c not in df.columns]
    if missing:
        print("!! Missing columns:", missing)
        print("   Found columns:", list(df.columns))
        return 2

    # --- EVENTS ---
    events = df[[
        "id",
        "name",
        "status",
        "glide",
        "primary_type-name",
        "date-event",
        "date-created",
        "date-changed",
        "url_alias",
    ]].copy()

    events.rename(columns={
        "primary_type-name": "type",
        "date-event": "eventDate",
        "date-created": "created",
        "date-changed": "changed",
        "url_alias": "url",
    }, inplace=True)

    # sanitize dates
    for col in ["eventDate", "created", "changed"]:
        events[col] = events[col].apply(trim_date)

    # add a consistent source field
    events["source"] = "ReliefWeb"

    # keep only rows with id, type, and eventDate (min viable)
    events = events[(events["id"].str.strip() != "") &
                    (events["type"].str.strip() != "") &
                    (events["eventDate"].str.strip() != "")]
    events.drop_duplicates(subset=["id"], inplace=True)

    # --- PLACES ---
    places = df[["primary_country-iso3", "primary_country-name"]].copy()
    places.rename(columns={
        "primary_country-iso3": "iso3",
        "primary_country-name": "country",
    }, inplace=True)
    places["iso3"] = places["iso3"].str.upper().str.strip()
    places["country"] = places["country"].str.strip()
    places = places[(places["iso3"] != "")]
    places.drop_duplicates(subset=["iso3"], inplace=True)

    # --- EDGES (Event -> Place) ---
    edges = df[["id", "primary_country-iso3"]].copy()
    edges.rename(columns={"id": "rid", "primary_country-iso3": "iso3"}, inplace=True)
    edges["rid"] = edges["rid"].str.strip()
    edges["iso3"] = edges["iso3"].str.upper().str.strip()
    edges = edges[(edges["rid"] != "") & (edges["iso3"] != "")]
    edges.drop_duplicates(subset=["rid", "iso3"], inplace=True)

    # --- Write outputs ---
    os.makedirs(OUT_DIR, exist_ok=True)
    events.to_csv(EVENTS_PATH, index=False, quoting=csv.QUOTE_MINIMAL)
    places.to_csv(PLACES_PATH, index=False, quoting=csv.QUOTE_MINIMAL)
    edges.to_csv(EDGES_PATH,  index=False, quoting=csv.QUOTE_MINIMAL)

    # quick stats
    print("✅ Wrote:")
    print(f"  {EVENTS_PATH}    rows={len(events)}")
    print(f"  {PLACES_PATH}     rows={len(places)}")
    print(f"  {EDGES_PATH}   rows={len(edges)}")

    # small sanity checks
    missing_places = set(edges["iso3"]) - set(places["iso3"])
    if missing_places:
        print(f"⚠️ edges reference {len(missing_places)} iso3 not in places: {sorted(list(missing_places))[:10]} ...")

    missing_events = set(edges["rid"]) - set(events["id"])
    if missing_events:
        print(f"⚠️ edges reference {len(missing_events)} event ids not in events: {list(sorted(missing_events))[:10]} ...")

    return 0

if __name__ == "__main__":
    sys.exit(main())

