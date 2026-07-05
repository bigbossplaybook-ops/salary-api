# Salary Data API

A production-ready FastAPI application serving US occupational salary data by job and city.

## Endpoints

| Method | Path | Description |
|--------|------|-------------|
| GET | `/salary` | Salary data for a specific occupation + location |
| GET | `/occupations` | List all occupations (with optional `?q=` search) |
| GET | `/locations` | List all locations (with optional `?state=` / `?q=` filter) |
| GET | `/compare` | Compare one occupation across multiple locations |
| GET | `/docs` | Interactive Swagger UI |
| GET | `/redoc` | ReDoc documentation |
| GET | `/health` | Health check |

## Query Parameters

### `GET /salary`
| Param | Required | Example |
|-------|----------|---------|
| `occupation` | ✅ | `software-developer` |
| `location` | ✅ | `new-york-ny` |

**Example:**
```
GET /salary?occupation=software-developer&location=san-francisco-ca
```

### `GET /occupations`
| Param | Required | Example |
|-------|----------|---------|
| `q` | ❌ | `nurse` |

### `GET /locations`
| Param | Required | Example |
|-------|----------|---------|
| `state` | ❌ | `CA` |
| `q` | ❌ | `chicago` |

### `GET /compare`
| Param | Required | Example |
|-------|----------|---------|
| `occupation` | ✅ | `data-scientist` |
| `locations` | ✅ | `new-york-ny,los-angeles-ca,chicago-il` |
| `sort_by` | ❌ | `median` (default), `p10`, `p25`, `p75`, `p90`, `city` |
| `order` | ❌ | `desc` (default), `asc` |

**Example:**
```
GET /compare?occupation=software-developer&locations=new-york-ny,los-angeles-ca,austin-tx&sort_by=median&order=desc
```

## Data File

Place your BLS OEWS data at `data/occupations_with_wages.json`.

Expected JSON array format:
```json
[
  {
    "occupation_slug": "software-developer",
    "occupation_label": "Software Developer",
    "location_slug": "new-york-ny",
    "city": "New York",
    "state": "New York",
    "state_abbr": "NY",
    "cost_multiplier": 1.35,
    "wages": {
      "p10": 88000,
      "p25": 115000,
      "median": 162000,
      "p75": 209000,
      "p90": 254000
    }
  }
]
```

If `data/occupations_with_wages.json` does not exist, the API automatically falls back to a built-in seed dataset of 20 occupations × 15 cities so you can test immediately.

## Local Development

```bash
# 1. Create and activate a virtual environment
python -m venv venv
source venv/bin/activate        # macOS/Linux
venv\Scripts\activate           # Windows

# 2. Install dependencies
pip install -r requirements.txt

# 3. (Optional) Add your data file
mkdir -p data
# Copy occupations_with_wages.json into data/

# 4. Run the development server
uvicorn main:app --reload --port 8000

# 5. Open the docs
open http://localhost:8000/docs
```

## Deploy to Railway

### Option A — GitHub integration (recommended)

1. Push this repo to GitHub.
2. Go to [railway.app](https://railway.app) → **New Project** → **Deploy from GitHub repo**.
3. Select your repository. Railway auto-detects `railway.json` and uses NIXPACKS.
4. Deployment completes in ~60 seconds. Railway assigns a public URL.

### Option B — Railway CLI

```bash
# Install CLI
npm install -g @railway/cli

# Login
railway login

# Initialise project in this directory
railway init

# Deploy
railway up
```

### Environment Variables

No required environment variables. Optionally set:

| Variable | Default | Purpose |
|----------|---------|---------|
| `PORT` | `8000` | Set automatically by Railway |

### Persistent data

To serve a custom dataset on Railway:

1. Add the JSON file as a **Volume** or encode it as a base64 environment variable and decode it at startup.
2. Alternatively, connect Railway to an external database (PostgreSQL, Redis) and modify `load_data()` accordingly.

## Response Schema

All salary figures are in **USD per year**.

```json
{
  "occupation_slug": "string",
  "occupation_label": "string",
  "location_slug": "string",
  "city": "string",
  "state": "string",
  "state_abbr": "string",
  "cost_multiplier": 1.0,
  "wages": {
    "p10": 65000,
    "p25": 85000,
    "median": 120000,
    "p75": 155000,
    "p90": 188000
  }
}
```

## License

MIT
