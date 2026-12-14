"""Scrape the first 20 countries from Scrape This Site's simple countries page."""
import requests
from bs4 import BeautifulSoup

URL = "https://www.scrapethissite.com/pages/simple/"
LIMIT = 20

def scrape_countries(limit: int = LIMIT) -> list[dict]:
    response = requests.get(
        URL,
        headers={"User-Agent": "Mozilla/5.0 (compatible; CountryDataPipeline/1.0)"},
        timeout=20,
    )
    response.raise_for_status()
    soup = BeautifulSoup(response.text, "html.parser")

    countries = []
    for card in soup.select(".country"):
        name_el = card.select_one(".country-name")
        capital_el = card.select_one(".country-capital")
        population_el = card.select_one(".country-population")
        area_el = card.select_one(".country-area")

        if not all((name_el, capital_el, population_el, area_el)):
            continue

        name = name_el.get_text(" ", strip=True)
        capital = capital_el.get_text(" ", strip=True)
        population_text = population_el.get_text(" ", strip=True).replace(",", "")
        area_text = area_el.get_text(" ", strip=True).replace(",", "")

        try:
            population = int(float(population_text))
            area = float(area_text)
        except ValueError:
            continue

        countries.append({
            "name": name,
            "capital": capital,
            "population": population,
            "area": area,
        })
        if len(countries) == limit:
            break

    if len(countries) < limit:
        raise RuntimeError(
            f"Expected {limit} countries, but scraped only {len(countries)}. "
            "Check the website structure or your internet connection."
        )
    return countries

if __name__ == "__main__":
    data = scrape_countries()
    print(f"Scraped {len(data)} countries:")
    for country in data:
        print(country)
