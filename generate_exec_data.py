#!/usr/bin/env python3
"""Generate the occupations_with_wages.json data file with:
  - 20 legacy occupations × 15 cities (300 records from seed data)
  - 10 exec titles × 50 metros (500 records from exec-roles.mjs wages)
"""
import json
from pathlib import Path

# ---------------------------------------------------------------------------
# Exec roles — wages taken directly from exec-roles.mjs
# ---------------------------------------------------------------------------
exec_roles = [
    ("general-manager",          "General Manager",           92000, 121000, 158000, 208000, 285000),
    ("vp-of-engineering",        "VP of Engineering",        152000, 185000, 231000, 282000, 342000),
    ("chief-technology-officer", "Chief Technology Officer", 148000, 192000, 247000, 318000, 415000),
    ("director-of-operations",   "Director of Operations",    84000, 105000, 133000, 168000, 214000),
    ("chief-of-staff",           "Chief of Staff",            88000, 112000, 142000, 178000, 224000),
    ("head-of-product",          "Head of Product",          118000, 148000, 184000, 228000, 284000),
    ("svp-of-sales",             "SVP of Sales",             156000, 196000, 242000, 301000, 372000),
    ("vp-of-finance",            "VP of Finance",            134000, 168000, 208000, 256000, 318000),
    ("director-of-data-science", "Director of Data Science", 128000, 156000, 189000, 228000, 276000),
    ("software-engineering-manager","Software Engineering Manager",132000,162000,196000,238000,288000),
]

# ---------------------------------------------------------------------------
# 50 target metros — slug, city, state, state_abbr, costMultiplier
# Multipliers pulled from scripts/cities.json
# ---------------------------------------------------------------------------
metros = [
    ("san-francisco-ca",  "San Francisco",  "California",            "CA", 1.55),
    ("new-york-ny",       "New York",        "New York",              "NY", 1.35),
    ("seattle-wa",        "Seattle",         "Washington",            "WA", 1.30),
    ("austin-tx",         "Austin",          "Texas",                 "TX", 1.08),
    ("chicago-il",        "Chicago",         "Illinois",              "IL", 1.10),
    ("boston-ma",         "Boston",          "Massachusetts",         "MA", 1.40),
    ("los-angeles-ca",    "Los Angeles",     "California",            "CA", 1.28),
    ("denver-co",         "Denver",          "Colorado",              "CO", 1.12),
    ("atlanta-ga",        "Atlanta",         "Georgia",               "GA", 1.03),
    ("miami-fl",          "Miami",           "Florida",               "FL", 1.12),
    ("dallas-tx",         "Dallas",          "Texas",                 "TX", 0.97),
    ("washington-dc",     "Washington",      "District of Columbia",  "DC", 1.38),
    ("minneapolis-mn",    "Minneapolis",     "Minnesota",             "MN", 1.05),
    ("phoenix-az",        "Phoenix",         "Arizona",               "AZ", 0.98),
    ("nashville-tn",      "Nashville",       "Tennessee",             "TN", 0.97),
    ("portland-or",       "Portland",        "Oregon",                "OR", 1.18),
    ("san-diego-ca",      "San Diego",       "California",            "CA", 1.22),
    ("charlotte-nc",      "Charlotte",       "North Carolina",        "NC", 0.96),
    ("raleigh-nc",        "Raleigh",         "North Carolina",        "NC", 1.00),
    ("detroit-mi",        "Detroit",         "Michigan",              "MI", 0.90),
    ("philadelphia-pa",   "Philadelphia",    "Pennsylvania",          "PA", 1.05),
    ("pittsburgh-pa",     "Pittsburgh",      "Pennsylvania",          "PA", 0.92),
    ("salt-lake-city-ut", "Salt Lake City",  "Utah",                  "UT", 1.05),
    ("kansas-city-mo",    "Kansas City",     "Missouri",              "MO", 0.87),
    ("indianapolis-in",   "Indianapolis",    "Indiana",               "IN", 0.88),
    ("columbus-oh",       "Columbus",        "Ohio",                  "OH", 0.91),
    ("louisville-ky",     "Louisville",      "Kentucky",              "KY", 0.85),
    ("richmond-va",       "Richmond",        "Virginia",              "VA", 0.95),
    ("tampa-fl",          "Tampa",           "Florida",               "FL", 0.98),
    ("orlando-fl",        "Orlando",         "Florida",               "FL", 0.98),
    ("san-antonio-tx",    "San Antonio",     "Texas",                 "TX", 0.90),
    ("houston-tx",        "Houston",         "Texas",                 "TX", 0.95),
    ("milwaukee-wi",      "Milwaukee",       "Wisconsin",             "WI", 0.92),
    ("memphis-tn",        "Memphis",         "Tennessee",             "TN", 0.82),
    ("cleveland-oh",      "Cleveland",       "Ohio",                  "OH", 0.85),
    ("cincinnati-oh",     "Cincinnati",      "Ohio",                  "OH", 0.88),
    ("st-louis-mo",       "St. Louis",       "Missouri",              "MO", 0.88),
    ("baltimore-md",      "Baltimore",       "Maryland",              "MD", 1.08),
    ("hartford-ct",       "Hartford",        "Connecticut",           "CT", 1.02),
    ("providence-ri",     "Providence",      "Rhode Island",          "RI", 1.04),
    ("buffalo-ny",        "Buffalo",         "New York",              "NY", 0.88),
    ("rochester-ny",      "Rochester",       "New York",              "NY", 0.92),
    ("sacramento-ca",     "Sacramento",      "California",            "CA", 1.10),
    ("fresno-ca",         "Fresno",          "California",            "CA", 0.96),
    ("las-vegas-nv",      "Las Vegas",       "Nevada",                "NV", 1.00),
    ("albuquerque-nm",    "Albuquerque",     "New Mexico",            "NM", 0.86),
    ("tucson-az",         "Tucson",          "Arizona",               "AZ", 0.87),
    ("oklahoma-city-ok",  "Oklahoma City",   "Oklahoma",              "OK", 0.84),
    ("omaha-ne",          "Omaha",           "Nebraska",              "NE", 0.86),
    ("boise-id",          "Boise",           "Idaho",                 "ID", 0.97),
]

# ---------------------------------------------------------------------------
# Legacy seed occupations × 15 cities (same as _seed_data() in main.py)
# ---------------------------------------------------------------------------
legacy_occupations = [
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

legacy_cities = [
    ("new-york-ny",      "New York",      "New York",      "NY", 1.35),
    ("los-angeles-ca",   "Los Angeles",   "California",    "CA", 1.28),
    ("chicago-il",       "Chicago",       "Illinois",      "IL", 1.10),
    ("houston-tx",       "Houston",       "Texas",         "TX", 0.95),
    ("phoenix-az",       "Phoenix",       "Arizona",       "AZ", 0.98),
    ("san-francisco-ca", "San Francisco", "California",    "CA", 1.55),
    ("seattle-wa",       "Seattle",       "Washington",    "WA", 1.30),
    ("denver-co",        "Denver",        "Colorado",      "CO", 1.12),
    ("boston-ma",        "Boston",        "Massachusetts", "MA", 1.40),
    ("washington-dc",    "Washington",    "DC",            "DC", 1.38),
    ("austin-tx",        "Austin",        "Texas",         "TX", 1.08),
    ("atlanta-ga",       "Atlanta",       "Georgia",       "GA", 1.03),
    ("miami-fl",         "Miami",         "Florida",       "FL", 1.12),
    ("dallas-tx",        "Dallas",        "Texas",         "TX", 0.97),
    ("san-diego-ca",     "San Diego",     "California",    "CA", 1.22),
]


def make_record(occ_slug, occ_label, p10, p25, median, p75, p90,
                city_slug, city_name, state, state_abbr, mult):
    return {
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
    }


records = []

# Legacy occupations × 15 cities
for occ_slug, occ_label, median, p10, p25, p75, p90 in legacy_occupations:
    for city_slug, city_name, state, state_abbr, mult in legacy_cities:
        records.append(make_record(
            occ_slug, occ_label, p10, p25, median, p75, p90,
            city_slug, city_name, state, state_abbr, mult,
        ))

# Exec titles × 50 metros
for occ_slug, occ_label, p10, p25, median, p75, p90 in exec_roles:
    for city_slug, city_name, state, state_abbr, mult in metros:
        records.append(make_record(
            occ_slug, occ_label, p10, p25, median, p75, p90,
            city_slug, city_name, state, state_abbr, mult,
        ))

out_path = Path(__file__).parent / "data" / "occupations_with_wages.json"
with open(out_path, "w", encoding="utf-8") as f:
    json.dump(records, f, indent=2)

print(f"Wrote {len(records)} records to {out_path}")
print(f"  Legacy:  {20 * 15} records (20 occupations × 15 cities)")
print(f"  Exec:    {10 * 50} records (10 exec titles × 50 metros)")
