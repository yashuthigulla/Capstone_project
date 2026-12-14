"""SQLite persistence layer using country name as the natural primary key."""
import sqlite3
from pathlib import Path
from typing import Optional

class CountryDatabaseManager:
    def __init__(self, db_path: str = "countries.db"):
        self.db_path = db_path
        self.create_table()

    def _connect(self):
        connection = sqlite3.connect(self.db_path)
        connection.row_factory = sqlite3.Row
        return connection

    def create_table(self) -> None:
        with self._connect() as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS countries (
                    name TEXT PRIMARY KEY,
                    capital TEXT NOT NULL,
                    population INTEGER NOT NULL CHECK(population >= 0),
                    area REAL NOT NULL CHECK(area >= 0)
                )
            """)

    @staticmethod
    def _to_dict(row):
        return dict(row) if row else None

    def create_country(self, country: dict) -> dict:
        with self._connect() as conn:
            conn.execute(
                "INSERT INTO countries (name, capital, population, area) VALUES (?, ?, ?, ?)",
                (country["name"], country["capital"], country["population"], country["area"]),
            )
        return self.get_country(country["name"])

    def create_or_replace_country(self, country: dict) -> dict:
        """Used by the scraper to make repeated runs safe and refresh scraped values."""
        with self._connect() as conn:
            conn.execute("""
                INSERT INTO countries (name, capital, population, area)
                VALUES (?, ?, ?, ?)
                ON CONFLICT(name) DO UPDATE SET
                    capital=excluded.capital,
                    population=excluded.population,
                    area=excluded.area
            """, (country["name"], country["capital"], country["population"], country["area"]))
        return self.get_country(country["name"])

    def get_all_countries(self) -> list[dict]:
        with self._connect() as conn:
            rows = conn.execute("SELECT name, capital, population, area FROM countries ORDER BY name").fetchall()
        return [dict(row) for row in rows]

    def get_country(self, country_name: str) -> Optional[dict]:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT name, capital, population, area FROM countries WHERE name = ?",
                (country_name,),
            ).fetchone()
        return self._to_dict(row)

    def update_country(self, country_name: str, updates: dict) -> Optional[dict]:
        allowed = {"name", "capital", "population", "area"}
        values = {key: value for key, value in updates.items() if key in allowed and value is not None}
        if not values:
            return self.get_country(country_name)

        # The primary key is intentionally not changed through this endpoint.
        values.pop("name", None)
        if not values:
            return self.get_country(country_name)

        assignments = ", ".join(f"{column} = ?" for column in values)
        parameters = list(values.values()) + [country_name]
        with self._connect() as conn:
            cursor = conn.execute(
                f"UPDATE countries SET {assignments} WHERE name = ?",
                parameters,
            )
            if cursor.rowcount == 0:
                return None
        return self.get_country(country_name)

    def delete_country(self, country_name: str) -> bool:
        with self._connect() as conn:
            cursor = conn.execute("DELETE FROM countries WHERE name = ?", (country_name,))
        return cursor.rowcount > 0

    def upsert_many(self, countries: list[dict]) -> None:
        with self._connect() as conn:
            conn.executemany("""
                INSERT INTO countries (name, capital, population, area)
                VALUES (?, ?, ?, ?)
                ON CONFLICT(name) DO UPDATE SET
                    capital=excluded.capital,
                    population=excluded.population,
                    area=excluded.area
            """, [(c["name"], c["capital"], c["population"], c["area"]) for c in countries])

if __name__ == "__main__":
    db = CountryDatabaseManager()

    print("Database created successfully!")

    countries = db.get_all_countries()
    print(countries)