# Medora – AI-Powered Healthcare Assistant

Medora is an intelligent healthcare platform that combines symptom assistance, voice and text interaction, and location-based discovery of nearby doctors, clinics, and emergency hospitals.

The platform aims to help users understand their symptoms and find relevant healthcare providers based on their location.

## Key Features

- **Symptom Assistance:** Accepts symptoms through text input.
- **Voice Interaction:** Supports a voice-oriented input workflow.
- **Doctor Discovery:** Retrieves nearby doctors using location coordinates.
- **Geolocation:** Uses browser geolocation after the user grants permission.
- **Hospital and Clinic Data:** Uses scraped healthcare provider information.
- **Distance Calculation:** Identifies nearby healthcare providers based on geographical distance.
- **AI-Powered Assistance:** RAG and LLM-based medical information assistance are part of the planned AI integration.

## Technology Stack

| Component | Technology |
|---|---|
| Frontend | Streamlit |
| Backend API | FastAPI |
| Database | PostgreSQL |
| Vector Database Extension | pgvector |
| Geospatial Extension | PostGIS |
| Database Connectivity | psycopg2 |
| API Communication | Requests |
| Data Collection | Python Web Scraping |
| Location | Browser Geolocation |

## Project Structure

```text
medora/
│
├── app.py
├── backend/
│   ├── api/
│   └── database/
│
├── scrapper/
│   ├── scrape_doctor_profiles.py
│   └── scrape_hospitals.py
│
├── geolocation_component/
│   └── index.html
│
├── data/
│
├── .streamlit/
│   └── config.toml
│
├── requirements.txt
└── README.md
```

## Doctor Profile Scraping

Doctor scraping scripts are available in the `scrapper/` directory.

The profile enrichment script uses the existing 842-doctor listing:

`data/bangalore_doctors_scraped.csv`

It visits individual doctor profile pages and extracts readable profile information, including the `Profile Details` field.

Run:

```powershell
python -m pip install -r requirements.txt
python scrapper/scrape_doctor_profiles.py
```

By default, the script generates:

`data/bangalore_doctors_profile_details.csv`

The original listing remains unchanged.

Optional arguments:

- `--input`: Specify the input CSV.
- `--output`: Specify the output CSV.
- `--delay`: Adjust the delay between requests.

**Note:** The live listing's pagination action currently returns 404. Therefore, the profile enrichment script works with the existing listing export instead of refreshing the complete doctor listing.

Profile fetch failures are recorded in the output status and error columns.

## Hospital and Clinic Scraping

The hospital scraper is available at:

`scrapper/scrape_hospitals.py`

It reads Bangalore hospital profile URLs from the Narayana Health sitemap and extracts:

- Hospital name
- Address
- Email
- Contact number

Run:

```powershell
python scrapper/scrape_hospitals.py
```

The default output is:

`data/bangalore_hospitals_clinics.csv`

Optional arguments:

- `--output`: Specify another CSV output path.
- `--delay`: Adjust request pacing.

Information not published on a hospital profile may remain blank.

## Database Setup

Medora uses PostgreSQL for storing doctor and hospital information.

The database is named:

```text
medora_db
```

The project uses two PostgreSQL extensions:

**1. pgvector**

Used for storing and searching vector embeddings. This supports the planned semantic matching of symptoms with doctor profiles and retrieval of relevant medical information.

**2. PostGIS**

Provides geospatial functionality for location-based queries and distance calculations.

Enable the extensions in the database:

```sql
CREATE EXTENSION IF NOT EXISTS vector;
CREATE EXTENSION IF NOT EXISTS postgis;
```

The database connection is configured in:

`backend/database/connection.py`

The database password is read from the `MEDORA_DB_PASSWORD` environment variable rather than being hardcoded.

Set it in PowerShell:

```powershell
$env:MEDORA_DB_PASSWORD="your_database_password"
```

Replace the placeholder with your local PostgreSQL password.

## Backend API

Medora uses FastAPI to retrieve nearby doctors from PostgreSQL.

Start the backend:

```powershell
uvicorn backend.api.main:app --reload
```

API documentation:

http://127.0.0.1:8000/docs

### Nearby Doctors API

**Endpoint:**

```http
GET /doctors/nearby
```

**Parameters:**

| Parameter | Description |
|---|---|
| latitude | User's latitude |
| longitude | User's longitude |
| radius_km | Search radius in kilometres |
| specialty | Specialty filter |

Example:

```http
GET /doctors/nearby?latitude=13.058862&longitude=77.642844&radius_km=10&specialty=all
```

The API returns nearby doctor information, including doctor name, specialty, hospital, qualifications, designation, and distance.

## Frontend Setup

Start Streamlit in a separate terminal:

```powershell
streamlit run app.py
```

The frontend communicates with the FastAPI backend to retrieve nearby doctors.

When the user requests location-based results, the browser asks for location permission. Once permission is granted, the coordinates are used to retrieve nearby healthcare providers.

## Running Medora Locally

1. Install the Python dependencies:

```powershell
python -m pip install -r requirements.txt
```

2. Configure PostgreSQL and enable the required extensions.

3. Set the `MEDORA_DB_PASSWORD` environment variable.

4. Start the FastAPI backend:

```powershell
uvicorn backend.api.main:app --reload
```

5. Open another terminal and start Streamlit:

```powershell
streamlit run app.py
```

6. Open the local Streamlit URL displayed in the terminal and grant location permission when prompted.

## Planned AI Integration

The following capabilities are planned as part of Medora's AI development:

- **Speech-to-Text:** Converting spoken symptoms into text.
- **Text Embeddings:** Converting symptom descriptions and doctor profiles into vector representations.
- **Semantic Search:** Finding relevant doctor profiles using embedding similarity.
- **Retrieval-Augmented Generation (RAG):** Retrieving relevant information from trusted medical documents.
- **Large Language Model (LLM):** Generating understandable explanations using retrieved medical information.

The goal is to combine semantic retrieval, geographical filtering, and AI-generated explanations to improve healthcare discovery.

---

**Note:** Medora is an informational healthcare assistance project and is not a substitute for professional medical diagnosis or emergency medical care.