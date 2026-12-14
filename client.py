"""Fetch countries from FastAPI, display a DataFrame, export CSV and plot."""
from pathlib import Path
import requests
import pandas as pd
import matplotlib.pyplot as plt

API_URL = "http://127.0.0.1:8000/countries"
CSV_FILE = "exported_countries.csv"
PLOT_FILE = "population_vs_area.png"

def main():
    try:
        response = requests.get(API_URL, timeout=15)
        response.raise_for_status()
    except requests.RequestException as exc:
        raise SystemExit(
            f"Could not reach the API at {API_URL}.\n"
            "Start the server first with: uvicorn main:app --reload\n"
            f"Details: {exc}"
        )

    payload = response.json()
    if not payload:
        raise SystemExit("The API returned no country records. Run scraper.py first.")

    dataframe = pd.DataFrame(payload)
    dataframe = dataframe[["name", "capital", "population", "area"]]
    dataframe["population"] = pd.to_numeric(dataframe["population"], errors="raise").astype("int64")
    dataframe["area"] = pd.to_numeric(dataframe["area"], errors="raise")

    print("\nCountry data received from FastAPI:\n")
    print(dataframe.to_string(index=False))

    dataframe.to_csv(CSV_FILE, index=False, encoding="utf-8")
    print(f"\nCSV exported: {Path(CSV_FILE).resolve()}")

    plt.figure(figsize=(10, 6))
    plt.scatter(dataframe["population"], dataframe["area"], alpha=0.75)
    plt.title("Population vs Area of Countries")
    plt.xlabel("Population")
    plt.ylabel("Area (sq. km)")
    plt.grid(True, linestyle="--", alpha=0.5)
    plt.tight_layout()
    plt.savefig(PLOT_FILE, dpi=150)
    plt.close()
    print(f"Scatter plot saved: {Path(PLOT_FILE).resolve()}")

if __name__ == "__main__":
    main()
