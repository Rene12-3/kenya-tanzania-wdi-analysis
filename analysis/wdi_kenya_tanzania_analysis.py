"""
Simple WDI analysis for Kenya and Tanzania.

What this script does:
1. Tries to download selected World Development Indicators from the World Bank API.
2. Falls back to a small source-backed dataset if the API is unavailable.
3. Creates clean CSV outputs.
4. Fits a simple linear model for electricity access and forecasts 2030 access.

The assignment says the WDI database, all series, and all time are available.
In practice, we still need to choose a small set of meaningful indicators to analyze.
Here I choose indicators that tell a connected development story:
energy access, life expectancy, GDP growth, internet use, and GDP per capita.
"""

from __future__ import annotations

import json
import math
import urllib.request
from pathlib import Path

import numpy as np
import pandas as pd


OUTPUT_DIR = Path(__file__).resolve().parent.parent / "data"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

COUNTRIES = {
    "KEN": "Kenya",
    "TZA": "Tanzania",
}

INDICATORS = {
    "EG.ELC.ACCS.ZS": "Access to electricity (% of population)",
    "SP.DYN.LE00.IN": "Life expectancy at birth, total (years)",
    "NY.GDP.MKTP.KD.ZG": "GDP growth (annual %)",
    "IT.NET.USER.ZS": "Individuals using the Internet (% of population)",
    "NY.GDP.PCAP.CD": "GDP per capita (current US$)",
}


def fetch_world_bank_indicator(country_code: str, indicator_code: str) -> pd.DataFrame:
    """Download one country-indicator time series from the World Bank API."""
    url = (
        "https://api.worldbank.org/v2/country/"
        f"{country_code}/indicator/{indicator_code}"
        "?format=json&per_page=20000"
    )

    with urllib.request.urlopen(url, timeout=8) as response:
        payload = json.loads(response.read().decode("utf-8"))

    if not isinstance(payload, list) or len(payload) < 2:
        return pd.DataFrame()

    rows = []
    for item in payload[1]:
        value = item.get("value")
        if value is None:
            continue

        rows.append(
            {
                "country_code": country_code,
                "country": COUNTRIES[country_code],
                "indicator_code": indicator_code,
                "indicator": INDICATORS[indicator_code],
                "year": int(item["date"]),
                "value": float(value),
                "source": "World Bank API",
            }
        )

    return pd.DataFrame(rows)


def fallback_data() -> pd.DataFrame:
    """
    Small fallback dataset used when live API access is blocked.

    Values are selected from WDI/DataBank-derived country tables and related
    World Bank indicator tables used during the research pass. They are enough
    to demonstrate the workflow, trends, and model, but the live API path above
    is preferred when internet access works.
    """
    rows = [
        # Access to electricity (% of population)
        ("KEN", "EG.ELC.ACCS.ZS", 1995, 4.5),
        ("KEN", "EG.ELC.ACCS.ZS", 2000, 15.4),
        ("KEN", "EG.ELC.ACCS.ZS", 2005, 26.0),
        ("KEN", "EG.ELC.ACCS.ZS", 2010, 19.2),
        ("KEN", "EG.ELC.ACCS.ZS", 2015, 41.6),
        ("KEN", "EG.ELC.ACCS.ZS", 2020, 71.5),
        ("KEN", "EG.ELC.ACCS.ZS", 2023, 76.2),
        ("TZA", "EG.ELC.ACCS.ZS", 1995, 7.2),
        ("TZA", "EG.ELC.ACCS.ZS", 2000, 8.7),
        ("TZA", "EG.ELC.ACCS.ZS", 2005, 13.8),
        ("TZA", "EG.ELC.ACCS.ZS", 2010, 14.8),
        ("TZA", "EG.ELC.ACCS.ZS", 2015, 26.2),
        ("TZA", "EG.ELC.ACCS.ZS", 2020, 39.9),
        ("TZA", "EG.ELC.ACCS.ZS", 2021, 42.7),
        # Life expectancy at birth, total (years)
        ("KEN", "SP.DYN.LE00.IN", 2014, 61.99),
        ("KEN", "SP.DYN.LE00.IN", 2019, 62.94),
        ("KEN", "SP.DYN.LE00.IN", 2020, 61.60),
        ("KEN", "SP.DYN.LE00.IN", 2021, 61.23),
        ("KEN", "SP.DYN.LE00.IN", 2022, 63.55),
        ("KEN", "SP.DYN.LE00.IN", 2023, 63.65),
        ("KEN", "SP.DYN.LE00.IN", 2024, 63.83),
        ("TZA", "SP.DYN.LE00.IN", 2014, 63.36),
        ("TZA", "SP.DYN.LE00.IN", 2019, 66.01),
        ("TZA", "SP.DYN.LE00.IN", 2020, 66.77),
        ("TZA", "SP.DYN.LE00.IN", 2021, 66.13),
        ("TZA", "SP.DYN.LE00.IN", 2022, 66.88),
        ("TZA", "SP.DYN.LE00.IN", 2023, 67.00),
        ("TZA", "SP.DYN.LE00.IN", 2024, 67.21),
        # GDP growth (annual %)
        ("KEN", "NY.GDP.MKTP.KD.ZG", 2019, 5.1),
        ("KEN", "NY.GDP.MKTP.KD.ZG", 2020, -0.3),
        ("KEN", "NY.GDP.MKTP.KD.ZG", 2021, 7.6),
        ("KEN", "NY.GDP.MKTP.KD.ZG", 2022, 4.9),
        ("KEN", "NY.GDP.MKTP.KD.ZG", 2023, 5.7),
        ("KEN", "NY.GDP.MKTP.KD.ZG", 2024, 4.7),
        ("TZA", "NY.GDP.MKTP.KD.ZG", 2019, 7.0),
        ("TZA", "NY.GDP.MKTP.KD.ZG", 2020, 4.8),
        ("TZA", "NY.GDP.MKTP.KD.ZG", 2021, 4.9),
        ("TZA", "NY.GDP.MKTP.KD.ZG", 2022, 4.7),
        ("TZA", "NY.GDP.MKTP.KD.ZG", 2023, 5.2),
        ("TZA", "NY.GDP.MKTP.KD.ZG", 2024, 5.5),
        # Internet use (% of population), latest available research values
        ("KEN", "IT.NET.USER.ZS", 2024, 40.8),
        ("TZA", "IT.NET.USER.ZS", 2024, 31.2),
    ]

    clean_rows = []
    for country_code, indicator_code, year, value in rows:
        clean_rows.append(
            {
                "country_code": country_code,
                "country": COUNTRIES[country_code],
                "indicator_code": indicator_code,
                "indicator": INDICATORS[indicator_code],
                "year": year,
                "value": float(value),
                "source": "Fallback WDI-derived research dataset",
            }
        )

    return pd.DataFrame(clean_rows)


def get_data() -> pd.DataFrame:
    """Try the live API first; use the fallback if the API is unreachable."""
    pieces = []

    try:
        # One real attempt is enough to know whether this environment can reach the API.
        test = fetch_world_bank_indicator("KEN", "EG.ELC.ACCS.ZS")
        if test.empty:
            raise RuntimeError("World Bank API returned no rows.")
        pieces.append(test)

        for country_code in COUNTRIES:
            for indicator_code in INDICATORS:
                if country_code == "KEN" and indicator_code == "EG.ELC.ACCS.ZS":
                    continue
                pieces.append(fetch_world_bank_indicator(country_code, indicator_code))

        data = pd.concat(pieces, ignore_index=True)
        return data.sort_values(["indicator", "country", "year"])

    except Exception as error:
        print(f"Using fallback data because live API access failed: {error}")
        return fallback_data().sort_values(["indicator", "country", "year"])


def latest_values(data: pd.DataFrame) -> pd.DataFrame:
    """Return the most recent value for each country and indicator."""
    ordered = data.dropna(subset=["value"]).sort_values("year")
    return ordered.groupby(["country", "indicator"], as_index=False).tail(1)


def electricity_model(data: pd.DataFrame) -> pd.DataFrame:
    """
    Fit a simple linear trend model:

        electricity_access = intercept + slope * year

    This is intentionally simple. It is useful for communicating trend direction,
    but it should not be treated as a causal model.
    """
    electricity = data[data["indicator_code"] == "EG.ELC.ACCS.ZS"].copy()
    results = []

    for country, group in electricity.groupby("country"):
        group = group.sort_values("year")
        x = group["year"].to_numpy(dtype=float)
        y = group["value"].to_numpy(dtype=float)

        slope, intercept = np.polyfit(x, y, 1)
        fitted = intercept + slope * x
        ss_res = float(((y - fitted) ** 2).sum())
        ss_tot = float(((y - y.mean()) ** 2).sum())
        r_squared = 1 - ss_res / ss_tot if ss_tot else math.nan
        forecast_2030 = intercept + slope * 2030

        results.append(
            {
                "country": country,
                "model": "Linear trend: electricity access ~ year",
                "intercept": intercept,
                "slope_percentage_points_per_year": slope,
                "r_squared": r_squared,
                "forecast_2030_percent": max(0, min(100, forecast_2030)),
            }
        )

    return pd.DataFrame(results)


def write_summary(data: pd.DataFrame, latest: pd.DataFrame, model: pd.DataFrame) -> None:
    """Write a short readable summary for the presentation/report."""
    lines = []
    lines.append("WDI Kenya vs Tanzania analysis summary")
    lines.append("=" * 42)
    lines.append("")
    lines.append("Research question:")
    lines.append("Does faster infrastructure access translate into stronger development outcomes?")
    lines.append("")
    lines.append("Indicators analyzed:")
    for indicator in sorted(data["indicator"].unique()):
        lines.append(f"- {indicator}")
    lines.append("")
    lines.append("Latest values:")
    for row in latest.sort_values(["indicator", "country"]).itertuples():
        lines.append(f"- {row.country}: {row.indicator} = {row.value:.2f} ({row.year})")
    lines.append("")
    lines.append("Model result:")
    for row in model.itertuples():
        lines.append(
            f"- {row.country}: electricity access rises by about "
            f"{row.slope_percentage_points_per_year:.2f} percentage points per year; "
            f"2030 forecast = {row.forecast_2030_percent:.1f}% "
            f"(R-squared {row.r_squared:.2f})."
        )
    lines.append("")
    lines.append("Interpretation:")
    lines.append(
        "Kenya shows a stronger infrastructure-access trajectory, while Tanzania's "
        "available health and growth signals are steadier. The model supports the "
        "trend story, but not causality."
    )

    (OUTPUT_DIR / "wdi_summary.txt").write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    data = get_data()
    latest = latest_values(data)
    model = electricity_model(data)

    data.to_csv(OUTPUT_DIR / "wdi_clean_data.csv", index=False)
    latest.to_csv(OUTPUT_DIR / "wdi_latest_values.csv", index=False)
    model.to_csv(OUTPUT_DIR / "wdi_model_results.csv", index=False)
    write_summary(data, latest, model)

    print("Analysis complete.")
    print(f"Rows analyzed: {len(data)}")
    print(f"Files written to: {OUTPUT_DIR}")


if __name__ == "__main__":
    main()
