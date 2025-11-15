"""
Example usage of the CNG Station Search System
"""

from cng_station_search import CNGStationSearch

def main():
    print("=" * 60)
    print("CNG Station Search System - Example Usage")
    print("=" * 60)
    print()
    
    # Initialize the search system
    print("Initializing search system...")
    search_system = CNGStationSearch('ro_names_only.csv')
    print("✓ System initialized!\n")
    
    # Display statistics
    print("=" * 60)
    print("SYSTEM STATISTICS")
    print("=" * 60)
    stats = search_system.get_statistics()
    print(f"Total stations: {stats['total_stations']}")
    print(f"Stations with coordinates: {stats['stations_with_coordinates']}")
    print("\nStations by zone:")
    for zone, count in stats['zones'].items():
        print(f"  {zone}: {count}")
    print()
    
    # Example 1: Fuzzy Search
    print("=" * 60)
    print("EXAMPLE 1: Fuzzy Search for 'Andheri'")
    print("=" * 60)
    results = search_system.fuzzy_search("Andheri", limit=5)
    print(f"Found {len(results)} results:\n")
    for i, result in enumerate(results, 1):
        print(f"{i}. {result['name']}")
        print(f"   Location: {result.get('location', 'N/A')}")
        print(f"   Zone: {result['zone']}")
        print(f"   Similarity: {result.get('similarity_score', 0)}%")
        if result.get('coordinates'):
            print(f"   Coordinates: {result['coordinates']['lat']:.4f}, {result['coordinates']['lon']:.4f}")
        print()
    
    # Example 2: Zone Filter
    print("=" * 60)
    print("EXAMPLE 2: Filter by Zone 'Mumbai'")
    print("=" * 60)
    results = search_system.filter_by_zone("Mumbai")
    print(f"Found {len(results)} stations in Mumbai zone")
    print(f"First 5 stations:\n")
    for i, result in enumerate(results[:5], 1):
        print(f"{i}. {result['name']} - {result.get('location', 'N/A')}")
    print()
    
    # Example 3: Location-based Search
    print("=" * 60)
    print("EXAMPLE 3: Search near 'Andheri' within 5km radius")
    print("=" * 60)
    results = search_system.search_by_location("Andheri", radius_km=5)
    print(f"Found {len(results)} stations within 5km of Andheri\n")
    for i, result in enumerate(results[:5], 1):
        print(f"{i}. {result['name']}")
        print(f"   Location: {result.get('location', 'N/A')}")
        print(f"   Distance: {result.get('distance_km', 'N/A')} km")
        print()
    
    # Example 4: Comprehensive Search
    print("=" * 60)
    print("EXAMPLE 4: Comprehensive Search")
    print("=" * 60)
    print("Query: 'Auto', Zone: 'Mumbai', Limit: 10")
    results = search_system.search(
        query="Auto",
        zone="Mumbai",
        limit=10
    )
    print(f"Found {len(results)} results:\n")
    for i, result in enumerate(results, 1):
        print(f"{i}. {result['name']} - {result.get('location', 'N/A')}")
        if result.get('similarity_score'):
            print(f"   Match: {result['similarity_score']}%")
    print()
    
    # Example 5: List all zones
    print("=" * 60)
    print("EXAMPLE 5: Available Zones")
    print("=" * 60)
    zones = search_system.get_all_zones()
    for zone in zones:
        print(f"  - {zone}")
    print()
    
    print("=" * 60)
    print("Examples completed!")
    print("=" * 60)
    print("\nTo use the API server, run: python api_server.py")
    print("Then visit http://localhost:8000/docs for API documentation")

if __name__ == "__main__":
    main()

