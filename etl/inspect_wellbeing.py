#!/usr/bin/env python3
import pandas as pd
from pathlib import Path

FILES = {
    "life_expectancy": Path("data/raw/life-expectancy.csv"),
    "gdp_per_capita_worldbank": Path("data/raw/gdp-per-capita-worldbank.csv"),
    "hdi": Path("data/raw/human-development-index.csv"),
}

def peek(df, name, show=3):
    print(f"\n=== {name} ===")
    print("shape:", df.shape)
    print("columns:", list(df.columns))
    print(df.head(show))
    # OWID 'grapher' format typically has Entity, Code, Year, <ValueColumn>
    # find value column programmatically (first non-standard col)
    standard = {"Entity","Code","Year"}
    value_cols = [c for c in df.columns if c not in standard]
    if len(value_cols) != 1:
        print("⚠️  Expected exactly 1 value column, found:", value_cols)
    else:
        vcol = value_cols[0]
        print("value column:", vcol)
        # sanity profile
        print("years:", int(df["Year"].min()), "→", int(df["Year"].max()))
        print("num rows:", len(df))
        print("unique iso3:", df["Code"].nunique())
        bad_iso = df[~df["Code"].str.match(r"^[A-Z]{3}$", na=False)]
        if not bad_iso.empty:
            print("⚠️  non-ISO3 codes (sample):", bad_iso["Code"].drop_duplicates().head(8).tolist())

def main():
    for name, path in FILES.items():
        if not path.exists():
            print(f"❌ Missing file: {path}")
            continue
        df = pd.read_csv(path)
        # rename common OWID headers to consistent casing (just for display)
        df.rename(columns={"entity":"Entity","code":"Code","year":"Year"}, inplace=True)
        peek(df, name)

if __name__ == "__main__":
    main()

