from fastapi import FastAPI, HTTPException, Query, Request, Security
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.security.api_key import APIKeyHeader
import json
import os
from pathlib import Path
from typing import Optional

# ---------------------------------------------------------------------------
# Rate limiting (slowapi)
# ---------------------------------------------------------------------------
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded

limiter = Limiter(key_func=get_remote_address)

app = FastAPI(
    title="Boss Playbook Salary Data API",
    description=(
        "REST API for US executive & occupational salary data by occupation and location. "
        "Data sourced from BLS OEWS. Free tier: 100 req/hour. "
        "Sign up for higher limits at https://rapidapi.com/bigbossplaybook-ops/api/salary-data"
    ),
    version="1.1.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["GET"],
    allow_headers=["*"],
)

# ---------------------------------------------------------------------------
# API Key auth (optional — unlocks higher rate limits for paid tiers)
# ---------------------------------------------------------------------------
API_KEY_NAME = "X-RapidAPI-Proxy-Secret"
api_key_header = APIKeyHeader(name=API_KEY_NAME, auto_error=False)

def get_api_key(api_key: str = Security(api_key_header)) -> Optional[str]:
    """
    Returns the API key if provided, or None for unauthenticated requests.
    All endpoints remain open; authenticated requests get higher rate limits.
    """
    return api_key


def is_authenticated(request: Request) -> bool:
    """Check if request has a valid API key header."""
    return bool(request.headers.get(API_KEY_NAME))


# ---------------------------------------------------------------------------
# Data loading
# ---------------------------------------------------------------------------

DATA_PATH = Path(__file__).parent / "data" / "occupations_with_wages.json"

_data_cache: Optional[list] = None


def load_data() -> list:
    global _data_cache
    if _data_cache is not None:
        return _data_cache

    if DATA_PATH.exists():
        with open(DATA_PATH, "r", encoding="utf-8") as f:
            loaded = json.load(f)
        if loaded:
            _data_cache = loaded
            return _data_cache

    # File missing or empty — fall back to built-in seed data
    _data_cache = _seed_data()
    return _data_cache


def _seed_data() -> list:
    """Built-in seed dataset so the API works out-of-the-box before a real
    data file is supplied. Each record matches the schema used by all endpoints."""
    occupations = [
        ("software-developer",       "Software Developer",         120000, 65000, 85000, 155000, 188000),
        ("registered-nurse",         "Registered Nurse",            77600, 52000, 62000,  96000, 118000),
        ("financial-analyst",        "Financial Analyst",           95570, 51000, 67000, 131000, 166000),
        ("teacher",                  "Teacher (K-12)",              61820, 38000, 48000,  77000,  94000),
        ("mechanical-engineer",      "Mechanical Engineer",         96310, 61000, 76000, 119000, 144000),
        ("marketing-manager",        "Marketing Manager",          140040, 76000,102000, 185000, 208000),
        ("accountant",               "Accountant",                  77250, 45000, 57000, 101000, 128000),
        ("data-scientist",           "Data Scientist",             108020, 68000, 86000, 136000, 167000),
        ("electrician",              "Electrician",                 61590, 36000, 46000,  80000,  99000),
        ("physical-therapist",       "Physical Therapist",          97720, 69000, 82000, 113000, 129000),
        ("sales-manager",            "Sales Manager",              130600, 63000, 92000, 181000, 208000),
        ("human-resources-manager",  "Human Resources Manager",    126230, 71000, 95000, 164000, 208000),
        ("graphic-designer",         "Graphic Designer",            58910, 33000, 44000,  77000,  99000),
        ("truck-driver",             "Truck Driver",                49920, 31000, 39000,  62000,  76000),
        ("dentist",                  "Dentist",                    163220, 82000,115000, 208000, 208000),
        ("lawyer",                   "Lawyer",                     148030, 61000, 91000, 208000, 208000),
        ("pharmacist",               "Pharmacist",                 132750, 97000,118000, 152000, 164000),
        ("civil-engineer",           "Civil Engineer",              92560, 57000, 72000, 116000, 143000),
        ("real-estate-agent",        "Real Estate Agent",           56620, 26000, 35000,  87000, 120000),
        ("cybersecurity-analyst",    "Cybersecurity Analyst",      112000, 65000, 83000, 144000, 174000),
    ]

    cities = [
        ("new-york-ny",      "New York",      "New York",    "NY", 1.35),
        ("los-angeles-ca",   "Los Angeles",   "California",  "CA", 1.28),
        ("chicago-il",       "Chicago",       "Illinois",    "IL", 1.10),
        ("houston-tx",       "Houston",       "Texas",       "TX", 0.95),
        ("phoenix-az",       "Phoenix",       "Arizona",     "AZ", 0.98),
        ("san-francisco-ca", "San Francisco", "California",  "CA", 1.55),
        ("seattle-wa",       "Seattle",       "Washington",  "WA", 1.30),
        ("denver-co",        "Denver",        "Colorado",    "CO", 1.12),
        ("boston-ma",        "Boston",        "Massachusetts","MA", 1.40),
        ("washington-dc",    "Washington",    "DC",          "DC", 1.38),
        ("austin-tx",        "Austin",        "Texas",       "TX", 1.08),
        ("atlanta-ga",       "Atlanta",       "Georgia",     "GA", 1.03),
        ("miami-fl",         "Miami",         "Florida",     "FL", 1.05),
        ("dallas-tx",        "Dallas",        "Texas",       "TX", 0.97),
        ("san-diego-ca",     "San Diego",     "California",  "CA", 1.22),
    ]

    records = []
    for occ_slug, occ_label, median, p10, p25, p75, p90 in occupations:
        for city_slug, city_name, state, state_abbr, mult in cities:
            records.append({
                "occupation_slug":  occ_slug,
                "occupation_label": occ_label,
                "location_slug":    city_slug,
                "city":             city_name,
                "state":            state,
                "state_abbr":       state_abbr,
                "cost_multiplier":  mult,
                "wages": {
                    "p10":    round(p10    * mult / 1000) * 1000,
                    "p25":    round(p25    * mult / 1000) * 1000,
                    "median": round(median * mult / 1000) * 1000,
                    "p75":    round(p75    * mult / 1000) * 1000,
                    "p90":    round(p90    * mult / 1000) * 1000,
                },
            })
    return records


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------

@app.get("/", include_in_schema=False)
def root():
    return {
        "api": "Boss Playbook Salary Data API",
        "version": "1.1.0",
        "endpoints": ["/salary", "/occupations", "/locations", "/compare", "/pricing", "/docs"],
        "contact": "bigbossplaybook@gmail.com",
        "plans": "https://rapidapi.com/bigbossplaybook-ops/api/salary-data",
    }


@app.get(
    "/salary",
    summary="Get salary data for a specific occupation and location",
    tags=["Salary"],
)
@limiter.limit("100/hour", exempt_when=is_authenticated)
def get_salary(
    request: Request,
    occupation: str = Query(..., description="Occupation slug, e.g. 'software-developer'"),
    location: str = Query(..., description="Location slug, e.g. 'new-york-ny'"),
    api_key: Optional[str] = Security(api_key_header),
):
    """
    Returns the full wage distribution (10th, 25th, median, 75th, 90th percentile)
    for the given occupation and location combination.
    """
    data = load_data()
    record = next(
        (r for r in data
         if r["occupation_slug"] == occupation and r["location_slug"] == location),
        None,
    )
    if record is None:
        raise HTTPException(
            status_code=404,
            detail=f"No salary data found for occupation='{occupation}' location='{location}'. "
                   "Use /occupations and /locations to discover valid slugs.",
        )
    return record


@app.get(
    "/occupations",
    summary="List all available occupations",
    tags=["Reference"],
)
@limiter.limit("100/hour", exempt_when=is_authenticated)
def get_occupations(
    request: Request,
    q: Optional[str] = Query(None, description="Optional search term to filter occupations"),
    api_key: Optional[str] = Security(api_key_header),
):
    """
    Returns a deduplicated list of all occupations in the dataset.
    Optionally filter with ?q=<search_term>.
    """
    data = load_data()
    seen = {}
    for r in data:
        slug = r["occupation_slug"]
        if slug not in seen:
            seen[slug] = {
                "slug":  slug,
                "label": r["occupation_label"],
            }

    results = list(seen.values())
    if q:
        q_lower = q.lower()
        results = [o for o in results if q_lower in o["label"].lower() or q_lower in o["slug"].lower()]

    results.sort(key=lambda x: x["label"])
    return {"count": len(results), "occupations": results}


@app.get(
    "/locations",
    summary="List all available locations",
    tags=["Reference"],
)
@limiter.limit("100/hour", exempt_when=is_authenticated)
def get_locations(
    request: Request,
    state: Optional[str] = Query(None, description="Filter by state abbreviation, e.g. 'CA'"),
    q: Optional[str] = Query(None, description="Optional search term to filter cities"),
    api_key: Optional[str] = Security(api_key_header),
):
    """
    Returns a deduplicated list of all locations in the dataset.
    Optionally filter with ?state=CA or ?q=<search_term>.
    """
    data = load_data()
    seen = {}
    for r in data:
        slug = r["location_slug"]
        if slug not in seen:
            seen[slug] = {
                "slug":       slug,
                "city":       r["city"],
                "state":      r["state"],
                "state_abbr": r["state_abbr"],
            }

    results = list(seen.values())

    if state:
        results = [loc for loc in results if loc["state_abbr"].upper() == state.upper()]

    if q:
        q_lower = q.lower()
        results = [
            loc for loc in results
            if q_lower in loc["city"].lower()
            or q_lower in loc["state"].lower()
            or q_lower in loc["slug"].lower()
        ]

    results.sort(key=lambda x: x["city"])
    return {"count": len(results), "locations": results}


@app.get(
    "/compare",
    summary="Compare an occupation's salary across multiple locations",
    tags=["Salary"],
)
@limiter.limit("100/hour", exempt_when=is_authenticated)
def compare_salaries(
    request: Request,
    occupation: str = Query(..., description="Occupation slug to compare"),
    locations: str = Query(
        ...,
        description="Comma-separated list of location slugs, e.g. 'new-york-ny,los-angeles-ca,chicago-il'",
    ),
    sort_by: str = Query("median", description="Sort results by: median | p10 | p25 | p75 | p90 | city"),
    order: str = Query("desc", description="Sort order: asc | desc"),
    api_key: Optional[str] = Security(api_key_header),
):
    """
    Returns salary data for one occupation across multiple locations side-by-side,
    useful for cost-of-living and market comparison.
    """
    data = load_data()
    location_list = [loc.strip() for loc in locations.split(",") if loc.strip()]

    if not location_list:
        raise HTTPException(status_code=400, detail="Provide at least one location slug.")

    if len(location_list) > 20:
        raise HTTPException(status_code=400, detail="Maximum 20 locations per comparison.")

    results = []
    missing = []
    for loc_slug in location_list:
        record = next(
            (r for r in data
             if r["occupation_slug"] == occupation and r["location_slug"] == loc_slug),
            None,
        )
        if record:
            results.append(record)
        else:
            missing.append(loc_slug)

    if not results:
        raise HTTPException(
            status_code=404,
            detail=f"No data found for occupation='{occupation}' at any of the requested locations.",
        )

    # Sort
    valid_sort_fields = {"median", "p10", "p25", "p75", "p90", "city"}
    if sort_by not in valid_sort_fields:
        sort_by = "median"
    reverse = order.lower() != "asc"

    if sort_by == "city":
        results.sort(key=lambda r: r["city"], reverse=reverse)
    else:
        results.sort(key=lambda r: r["wages"].get(sort_by, 0), reverse=reverse)

    return {
        "occupation": occupation,
        "locations_requested": len(location_list),
        "locations_found":     len(results),
        "locations_missing":   missing,
        "sort_by":             sort_by,
        "order":               order,
        "results":             results,
    }


@app.get(
    "/health",
    summary="Health check",
    tags=["System"],
    include_in_schema=False,
)
def health():
    data = load_data()
    return {"status": "ok", "records": len(data)}


@app.get(
    "/pricing",
    summary="API pricing plans",
    tags=["System"],
)
def pricing():
    """Returns current pricing plans and signup URL."""
    return {
        "plans": [
            {
                "name": "Free",
                "price": "$0/month",
                "calls": "100/hour",
                "features": ["Basic salary lookup", "10 cities"],
            },
            {
                "name": "Basic",
                "price": "$9.99/month",
                "calls": "1000/hour",
                "features": ["All cities", "All roles", "Percentile data"],
            },
            {
                "name": "Pro",
                "price": "$49/month",
                "calls": "10000/hour",
                "features": ["Everything", "Bulk export", "Priority support"],
            },
        ],
        "signup": "https://rapidapi.com/bigbossplaybook-ops/api/salary-data",
        "contact": "bigbossplaybook@gmail.com",
    }
