
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from database import CountryDatabaseManager

# Initialize database manager
db = CountryDatabaseManager()

# Initialize FastAPI
app = FastAPI(
    title="Country Data Pipeline API",
    description="API for managing country information",
    version="1.0.0"
)


# Request model
class Country(BaseModel):
    name: str = Field(min_length=1)
    capital: str = Field(min_length=1)
    population: int = Field(ge=0)
    area: float = Field(ge=0)


class CountryUpdate(BaseModel):
    capital: str | None = None
    population: int | None = Field(default=None, ge=0)
    area: float | None = Field(default=None, ge=0)


# 1. GET all countries
@app.get("/countries")
def get_countries():
    return db.get_all_countries()


# 2. GET country by name
@app.get("/countries/{country_name}")
def get_country(country_name: str):
    country = db.get_country(country_name)

    if country is None:
        raise HTTPException(
            status_code=404,
            detail="Country not found"
        )

    return country


# 3. POST new country
@app.post("/countries", status_code=201)
def create_country(country: Country):
    try:
        return db.create_country(country.model_dump())
    except Exception as e:
        if "UNIQUE constraint failed" in str(e):
            raise HTTPException(
                status_code=409,
                detail="Country already exists"
            )
        raise


# 4. PUT update country
@app.put("/countries/{country_name}")
def update_country(country_name: str, country: CountryUpdate):
    updated = db.update_country(
        country_name,
        country.model_dump(exclude_unset=True)
    )

    if updated is None:
        raise HTTPException(
            status_code=404,
            detail="Country not found"
        )

    return updated


# 5. DELETE country
@app.delete("/countries/{country_name}")
def delete_country(country_name: str):
    deleted = db.delete_country(country_name)

    if not deleted:
        raise HTTPException(
            status_code=404,
            detail="Country not found"
        )

    return {"message": "Country deleted successfully"}
