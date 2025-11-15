# CNG Station Search System

An efficient CNG station search system with map API integration, location filtering, zone detection, and fuzzy search capabilities.

## Features

- 🔍 **Fuzzy Search**: Intelligent fuzzy matching for station names
- 📍 **Location-based Search**: Find stations near a specific location with radius filtering
- 🗺️ **Map API Integration**: Automatic geocoding using OpenStreetMap (Nominatim)
- 🏙️ **Zone Filtering**: Filter stations by zones (Mumbai, Thane, Navi Mumbai, etc.)
- ⚡ **Efficient Caching**: Geocoding results are cached to minimize API calls
- 🌐 **REST API**: FastAPI-based RESTful API for easy integration

## Installation

1. Install required dependencies:
```bash
pip install -r requirements.txt
```

## Usage

### Command Line Usage

Run the search system directly:

```bash
python cng_station_search.py
```

This will:
- Load all stations from `ro_names_only.csv`
- Geocode locations using Nominatim API
- Display statistics and example searches

### API Server

Start the FastAPI server:

```bash
python api_server.py
```

Or using uvicorn directly:

```bash
uvicorn api_server:app --reload --host 0.0.0.0 --port 8000
```

The API will be available at `http://localhost:8000`

### API Documentation

Once the server is running, visit:
- **Swagger UI**: `http://localhost:8000/docs`
- **ReDoc**: `http://localhost:8000/redoc`

## API Endpoints

### 1. Search (Comprehensive)
```
GET /search?query=Andheri&location=Mumbai&radius_km=5&zone=Mumbai&limit=20
```

### 2. Fuzzy Search
```
GET /fuzzy?q=Andheri&limit=10&threshold=60
```

### 3. Location-based Search
```
GET /location?location=Andheri&radius_km=10
```

### 4. Zone Filter
```
GET /zone/Mumbai
```

### 5. Get All Zones
```
GET /zones
```

### 6. Statistics
```
GET /stats
```

### 7. Health Check
```
GET /health
```

## Example API Calls

### Search for stations with fuzzy matching
```bash
curl "http://localhost:8000/search?query=Andheri&limit=5"
```

### Find stations near a location
```bash
curl "http://localhost:8000/location?location=Andheri&radius_km=5"
```

### Filter by zone
```bash
curl "http://localhost:8000/zone/Mumbai"
```

### Combined search
```bash
curl "http://localhost:8000/search?query=Auto&zone=Mumbai&limit=10"
```

## Python Usage

```python
from cng_station_search import CNGStationSearch

# Initialize the search system
search_system = CNGStationSearch('ro_names_only.csv')

# Fuzzy search
results = search_system.fuzzy_search("Andheri", limit=5)
for result in results:
    print(f"{result['name']} - {result.get('location', 'N/A')}")

# Location-based search
results = search_system.search_by_location("Andheri", radius_km=5)
for result in results:
    print(f"{result['name']} - {result.get('distance_km', 'N/A')}km away")

# Zone filter
results = search_system.filter_by_zone("Mumbai")
print(f"Found {len(results)} stations in Mumbai")

# Comprehensive search
results = search_system.search(
    query="Auto",
    location="Mumbai",
    radius_km=10,
    zone="Mumbai",
    limit=20
)
```

## Zones

The system recognizes the following zones:
- **Mumbai**: Central and suburban Mumbai areas
- **Thane**: Thane and surrounding areas
- **Navi Mumbai**: Navi Mumbai, Panvel, Kharghar, etc.
- **Kalyan-Dombivli**: Kalyan, Dombivli, Ambernath, Badlapur, etc.
- **Bhiwandi**: Bhiwandi and surrounding areas
- **Other**: Other locations

## Geocoding

The system uses OpenStreetMap's Nominatim API for geocoding. This is a free service but has rate limits:
- 1 request per second (enforced in the code)
- Results are cached to minimize API calls
- Cache is saved to `geocoding_cache.json`

### Using Google Maps API (Optional)

To use Google Maps API instead, modify `cng_station_search.py`:

```python
from geopy.geocoders import GoogleV3

# Replace Nominatim with GoogleV3
self.geocoder = GoogleV3(api_key="YOUR_API_KEY")
```

## Performance

- Initial load: Processes all stations and geocodes locations
- Caching: Geocoding results are cached to avoid repeated API calls
- Fuzzy search: Uses rapidfuzz for fast string matching
- Location search: Uses geopy for efficient distance calculations

## File Structure

```
.
├── ro_names_only.csv          # Input CSV file with station names
├── cng_station_search.py      # Core search system
├── api_server.py              # FastAPI server
├── requirements.txt           # Python dependencies
├── README.md                  # This file
└── geocoding_cache.json       # Cached geocoding results (auto-generated)
```

## Notes

- The first run will take longer as it geocodes all locations
- Subsequent runs will use cached geocoding results
- Rate limiting is implemented to respect Nominatim's usage policy
- Some locations may not be found if they're too specific or misspelled

## License

This project is provided as-is for use with the CNG station data.

