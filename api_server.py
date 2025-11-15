"""
FastAPI server for CNG Station Search System
Provides REST API endpoints for searching CNG stations
"""

from fastapi import FastAPI, Query, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, List
import uvicorn
from cng_station_search import CNGStationSearch

app = FastAPI(
    title="CNG Station Search API",
    description="Efficient CNG station search system with location filtering and fuzzy search",
    version="1.0.0"
)

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize search system
print("Initializing CNG Station Search System...")
search_system = CNGStationSearch('ro_names_only.csv')
print("System ready!")


class StationResponse(BaseModel):
    id: int
    name: str
    original_name: str
    location: Optional[str]
    zone: str
    coordinates: Optional[dict]
    similarity_score: Optional[float] = None
    distance_km: Optional[float] = None
    location_match_score: Optional[float] = None


class SearchResponse(BaseModel):
    results: List[StationResponse]
    total: int
    query: Optional[str] = None
    filters: dict


class StatisticsResponse(BaseModel):
    total_stations: int
    stations_with_coordinates: int
    zones: dict


@app.get("/")
async def root():
    """Root endpoint with API information"""
    return {
        "message": "CNG Station Search API",
        "version": "1.0.0",
        "endpoints": {
            "/search": "Search stations with multiple filters",
            "/fuzzy": "Fuzzy search by station name",
            "/location": "Search by location and radius",
            "/zone": "Filter by zone",
            "/zones": "Get all available zones",
            "/stats": "Get statistics",
            "/health": "Health check"
        }
    }


@app.get("/health")
async def health():
    """Health check endpoint"""
    return {"status": "healthy", "stations_loaded": len(search_system.stations)}


@app.get("/stats", response_model=StatisticsResponse)
async def get_statistics():
    """Get statistics about loaded stations"""
    stats = search_system.get_statistics()
    return StatisticsResponse(**stats)


@app.get("/zones")
async def get_zones():
    """Get all available zones"""
    return {
        "zones": search_system.get_all_zones(),
        "zone_details": search_system.zones
    }


@app.get("/search", response_model=SearchResponse)
async def search(
    query: Optional[str] = Query(None, description="Fuzzy search query for station name"),
    location: Optional[str] = Query(None, description="Location to search around"),
    radius_km: Optional[float] = Query(None, description="Radius in kilometers for location search"),
    zone: Optional[str] = Query(None, description="Zone filter"),
    limit: int = Query(20, ge=1, le=100, description="Maximum number of results")
):
    """
    Comprehensive search endpoint with multiple filters
    
    - **query**: Fuzzy search for station names (matches keywords in station names)
    - **location**: Search by location (matches location keywords in station names/locations)
    - **radius_km**: Optional radius in km for distance-based filtering (requires coordinates)
    - **zone**: Filter by zone (Mumbai, Thane, Navi Mumbai, etc.)
    - **limit**: Maximum number of results
    """
    try:
        filters = {
            "query": query,
            "location": location,
            "radius_km": radius_km,
            "zone": zone
        }
        
        results = search_system.search(
            query=query,
            location=location,
            radius_km=radius_km,
            zone=zone,
            limit=limit
        )
        
        return SearchResponse(
            results=[StationResponse(**r) for r in results],
            total=len(results),
            query=query,
            filters=filters
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/fuzzy", response_model=SearchResponse)
async def fuzzy_search(
    q: str = Query(..., description="Search query"),
    limit: int = Query(10, ge=1, le=50, description="Maximum number of results"),
    threshold: int = Query(50, ge=0, le=100, description="Minimum similarity score")
):
    """
    Fuzzy search by station name with keyword matching
    
    - **q**: Search query (matches keywords in station names, locations, and zones)
    - **limit**: Maximum number of results
    - **threshold**: Minimum similarity score (0-100, default: 50)
    """
    try:
        results = search_system.fuzzy_search(q, limit=limit, threshold=threshold)
        return SearchResponse(
            results=[StationResponse(**r) for r in results],
            total=len(results),
            query=q,
            filters={"threshold": threshold}
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/location", response_model=SearchResponse)
async def search_by_location(
    location: str = Query(..., description="Location to search around"),
    radius_km: Optional[float] = Query(None, ge=0.1, le=100.0, description="Optional search radius in kilometers for distance-based filtering")
):
    """
    Search stations by location - matches location keywords in station names/locations
    
    - **location**: Location name (matches in station names and location fields)
    - **radius_km**: Optional search radius in kilometers for distance-based filtering
    """
    try:
        results = search_system.search_by_location(location, radius_km=radius_km)
        return SearchResponse(
            results=[StationResponse(**r) for r in results],
            total=len(results),
            query=None,
            filters={"location": location, "radius_km": radius_km}
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/zone/{zone_name}", response_model=SearchResponse)
async def filter_by_zone(zone_name: str):
    """
    Filter stations by zone
    
    - **zone_name**: Zone name (Mumbai, Thane, Navi Mumbai, etc.)
    """
    try:
        results = search_system.filter_by_zone(zone_name)
        return SearchResponse(
            results=[StationResponse(**r) for r in results],
            total=len(results),
            query=None,
            filters={"zone": zone_name}
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import os
    
    # Get configuration from environment variables
    host = os.getenv("HOST", "0.0.0.0")
    port = int(os.getenv("PORT", "8000"))
    workers = int(os.getenv("WORKERS", "1"))  # Use 1 worker by default, increase for production
    
    # For production, use multiple workers
    if workers > 1:
        uvicorn.run(
            app,
            host=host,
            port=port,
            workers=workers,
            log_level="info"
        )
    else:
        # Development mode
        uvicorn.run(
            app,
            host=host,
            port=port,
            reload=False,  # Set to True for development
            log_level="info"
        )

