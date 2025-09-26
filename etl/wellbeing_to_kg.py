#!/usr/bin/env python3
import pandas as pd
from pathlib import Path
import re

# Adjusted INPUT paths for your layout
INPUTS = [
    ("data/raw/life-expectancy.csv",          "life_expectancy",          "OWID"),
    ("data/raw/gdp-per-capita-worldbank.csv", "gdp_per_capita_worldbank", "WorldBank/OWID"),
    ("data/raw/human-development-index.csv",  "hdi",                      "UNDP/OWID"),
]

# Known/likely value column names per file (case-insensitive comparison)
VALUE_HINTS = {
    "life-expectancy.csv": [
        "Life expectancy",
        "life expectancy",
    ],
    "gdp-per-capita-worldbank.csv": [
        "GDP per capita, PPP (constant 2017 international $)",
        "GDP per capita (constant 2015 US$)",
        "GDP per capita (current US$)",
        "GDP per capita, PPP (current international $)",
        "GDP per capita",
    ],
    "human-development-index.csv": [
        "Human Development Index",
        "human development index",
        "hdi",
    ],
}

OUT = Path("neo4j/import/wellbeing.csv")

def pick_value_column(df: pd.DataFrame, file_name: str) -> str:
    std = {"Entity","Code","Year","entity","code","year"}
    # Try hints first (case-insensitive)
    hints = VALUE_HINTS.get(file_name, [])
    for h in hints:
        for c in df.columns:
            if c.strip().lower() == h.strip().lower():
                return c
    # Fallback: first non-standard column
    candidates = [c for c in df.columns if c not in std]
    if len(candidates) == 1:
        return candidates[0]
    # As a last resort, try a substring match for common patterns
    for c in df.columns:
        if re.search(r"(life).*expect", c, re.I):
            return c
        if re.search(r"gdp.*capita", c, re.I):
            return c
        if re.search(r"human.*development.*index|^hdi$", c, re.I):
            return c
    raise ValueError(f"{file_name}: couldn't determine a single value column. Found: {candidates or list(df.columns)}")

def normalize_one(path_str: str, indicator: str, source: str) -> pd.DataFrame:
    path = Path(path_str)
    if not path.exists():
        raise FileNotFoundError(f"Missing file: {path}")
    df = pd.read_csv(path)
    # Normalize header case for detection
    df.rename(columns={"entity":"Entity","code":"Code","year":"Year"}, inplace=True)
    for req in ["Entity","Code","Year"]:
        if req not in df.columns:
            raise ValueError(f"{path.name}: missing required column '{req}'. Columns: {list(df.columns)}")

    vcol = pick_value_column(df, path.name)

    # Keep only ISO3 (drop aggregates like OWID_WRL)
    df = df[df["Code"].astype(str).str.fullmatch(r"[A-Z]{3}")].copy()

    out = df[["Code","Year",vcol]].copy()
    out.columns = ["iso3","year","value"]
    out["iso3"] = out["iso3"].str.upper().str.strip()
    out["year"] = pd.to_numeric(out["year"], errors="coerce").astype("Int64")
    out["value"] = pd.to_numeric(out["value"], errors="coerce")
    out = out.dropna(subset=["iso3","year","value"])
    out["indicator"] = indicator
    out["source"] = source
    return out

def main():
    frames = []
    for path, ind, src in INPUTS:
        print(f"→ Normalizing {path} as {ind}")
        frames.append(normalize_one(path, ind, src))
    final = pd.concat(frames, ignore_index=True)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    final.to_csv(OUT, index=False)
    print(f"✅ wrote {OUT} with {len(final)} rows and columns {list(final.columns)}")

if __name__ == "__main__":
    main()