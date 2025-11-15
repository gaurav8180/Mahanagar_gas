"""
CNG Station Search System
Efficient search system with map API integration, location filtering, and fuzzy search
"""

import pandas as pd
import re
from typing import List, Dict, Optional, Tuple
from geopy.geocoders import Nominatim
from geopy.distance import geodesic
from rapidfuzz import fuzz, process
import json
import time
from functools import lru_cache
import os

class CNGStationSearch:
    def __init__(self, csv_file: str, use_cache: bool = True):
        """
        Initialize the CNG Station Search System
        
        Args:
            csv_file: Path to the CSV file containing station names
            use_cache: Whether to use cached geocoding results
        """
        self.csv_file = csv_file
        self.use_cache = use_cache
        self.cache_file = 'geocoding_cache.json'
        self.geocoder = Nominatim(user_agent="cng_station_search")
        self.stations = []
        self.geocoding_cache = self._load_cache() if use_cache else {}
        
        # Mumbai and surrounding areas zones
        self.zones = {
            'Mumbai': ['Mumbai', 'Bandra', 'Andheri', 'Goregaon', 'Malad', 'Borivali', 
                      'Kandivali', 'Jogeshwari', 'Santacruz', 'Vile Parle', 'Dadar', 
                      'Parel', 'Worli', 'Byculla', 'Mahim', 'Sion', 'Kurla', 'Ghatkopar',
                      'Bhandup', 'Mulund', 'Chembur', 'Wadala', 'Mazgaon', 'Dongri',
                      'Grant Road', 'Tardeo', 'Mahalaxmi', 'Prabhadevi', 'Cotton Green',
                      'Kalina', 'Juhu', 'Versova', 'Oshiwara', 'Marol', 'Sakinaka',
                      'Vikhroli', 'BKC', 'Dharavi', 'Sewree', 'Reay Road', 'Wadibunder',
                      'Mira Road', 'Bhayander', 'Dahisar'],
            'Thane': ['Thane', 'Manorpada', 'Manpada', 'Naupada', 'Kausa', 'Mumbra'],
            'Navi Mumbai': ['Navi Mumbai', 'Vashi', 'Nerul', 'Sanpada', 'Koparkhairne',
                           'Turbhe', 'Belapur', 'Kharghar', 'Panvel', 'Taloja', 'Rabale',
                           'Mahape', 'Kalamboli', 'Uran', 'Dronagiri', 'Palaspe', 'Dighe',
                           'Owale', 'Koperkhairne', 'Dighode', 'Mankhurd'],
            'Kalyan-Dombivli': ['Kalyan', 'Dombivli', 'Dombivali', 'Titwala', 'Ambernath',
                                'Badlapur', 'Ulhasnagar', 'Shilphata', 'Murbad', 'Vitthalwadi',
                                'Khopoli', 'Pen', 'Roha', 'Khalapur', 'Katai', 'Khopat',
                                'Kausar', 'Agripada'],
            'Bhiwandi': ['Bhiwandi', 'Shelar', 'Purna', 'Shirdon', 'Narpoli', 'Anjur',
                        'Bhyanderpada', 'Khidkali'],
            'Other': ['Alibaug', 'Goa Highway', 'Nashik Highway', 'Pune Mumbai Expressway']
        }
        
        self._load_stations()
    
    def _load_cache(self) -> Dict:
        """Load geocoding cache from file"""
        if os.path.exists(self.cache_file):
            try:
                with open(self.cache_file, 'r') as f:
                    return json.load(f)
            except:
                return {}
        return {}
    
    def _save_cache(self):
        """Save geocoding cache to file"""
        if self.use_cache:
            with open(self.cache_file, 'w') as f:
                json.dump(self.geocoding_cache, f, indent=2)
    
    def _extract_location(self, station_name: str) -> Tuple[str, Optional[str]]:
        """
        Extract location information from station name
        
        Returns:
            Tuple of (cleaned_station_name, location_string)
        """
        # Remove extra whitespace
        station_name = ' '.join(station_name.split())
        
        # Common patterns: "Name, Location" or "Name (Location)"
        patterns = [
            r'^(.+?),\s*(.+)$',  # "Name, Location"
            r'^(.+?)\s*\((.+?)\)$',  # "Name (Location)"
            r'^(.+?)\s*-\s*(.+)$',  # "Name - Location"
        ]
        
        location = None
        cleaned_name = station_name
        
        for pattern in patterns:
            match = re.match(pattern, station_name)
            if match:
                cleaned_name = match.group(1).strip()
                location = match.group(2).strip()
                break
        
        # If no pattern matched, try to find location keywords
        if not location:
            location_keywords = []
            for zone, cities in self.zones.items():
                for city in cities:
                    if city.lower() in station_name.lower():
                        location_keywords.append(city)
            
            if location_keywords:
                # Use the longest matching keyword (most specific)
                location = max(location_keywords, key=len)
        
        return cleaned_name, location
    
    def _geocode_location(self, location: str, retries: int = 3) -> Optional[Dict]:
        """
        Geocode a location using Nominatim API
        
        Args:
            location: Location string to geocode
            retries: Number of retry attempts
            
        Returns:
            Dictionary with lat, lon, and formatted address, or None
        """
        if not location:
            return None
        
        # Check cache first
        cache_key = location.lower().strip()
        if cache_key in self.geocoding_cache:
            return self.geocoding_cache[cache_key]
        
        # Add "Maharashtra, India" for better results
        search_query = f"{location}, Maharashtra, India"
        
        for attempt in range(retries):
            try:
                time.sleep(1)  # Rate limiting for Nominatim
                location_obj = self.geocoder.geocode(search_query, timeout=10)
                
                if location_obj:
                    result = {
                        'lat': location_obj.latitude,
                        'lon': location_obj.longitude,
                        'address': location_obj.address,
                        'location': location
                    }
                    # Cache the result
                    self.geocoding_cache[cache_key] = result
                    return result
                else:
                    # Try without "Maharashtra, India"
                    time.sleep(1)
                    location_obj = self.geocoder.geocode(location, timeout=10)
                    if location_obj:
                        result = {
                            'lat': location_obj.latitude,
                            'lon': location_obj.longitude,
                            'address': location_obj.address,
                            'location': location
                        }
                        self.geocoding_cache[cache_key] = result
                        return result
            except Exception as e:
                print(f"Geocoding error for '{location}': {e}")
                if attempt < retries - 1:
                    time.sleep(2 ** attempt)  # Exponential backoff
        
        # Cache None result to avoid repeated failed attempts
        self.geocoding_cache[cache_key] = None
        return None
    
    def _detect_zone(self, location: str, station_name: str) -> str:
        """
        Detect the zone based on location or station name
        
        Returns:
            Zone name
        """
        search_text = f"{location} {station_name}".lower() if location else station_name.lower()
        
        for zone, cities in self.zones.items():
            for city in cities:
                if city.lower() in search_text:
                    return zone
        
        return 'Other'
    
    def _load_stations(self):
        """Load and process stations from CSV file"""
        print("Loading stations from CSV...")
        df = pd.read_csv(self.csv_file)
        
        station_names = df.iloc[:, 0].dropna().tolist()
        
        print(f"Processing {len(station_names)} stations...")
        
        for idx, station_name in enumerate(station_names):
            if pd.isna(station_name) or not str(station_name).strip():
                continue
            
            station_name = str(station_name).strip()
            cleaned_name, location = self._extract_location(station_name)
            zone = self._detect_zone(location, station_name)
            
            # Geocode location
            coordinates = None
            if location:
                coordinates = self._geocode_location(location)
            
            station_data = {
                'id': idx,
                'original_name': station_name,
                'name': cleaned_name,
                'location': location,
                'zone': zone,
                'coordinates': coordinates
            }
            
            self.stations.append(station_data)
            
            if (idx + 1) % 50 == 0:
                print(f"Processed {idx + 1}/{len(station_names)} stations...")
                self._save_cache()  # Periodic cache saves
        
        self._save_cache()
        print(f"Loaded {len(self.stations)} stations")
    
    def fuzzy_search(self, query: str, limit: int = 10, threshold: int = 50) -> List[Dict]:
        """
        Perform fuzzy search on station names with keyword matching
        
        Args:
            query: Search query
            limit: Maximum number of results
            threshold: Minimum similarity score (0-100)
            
        Returns:
            List of matching stations with similarity scores
        """
        if not query:
            return []
        
        query_lower = query.lower().strip()
        query_words = query_lower.split()
        
        matches = []
        
        for station in self.stations:
            # Build comprehensive searchable text
            search_text = f"{station['name']} {station.get('location', '')} {station.get('zone', '')} {station.get('original_name', '')}"
            search_text_lower = search_text.lower()
            
            # Calculate multiple similarity scores
            scores = []
            
            # 1. Exact keyword match (highest priority)
            keyword_matches = sum(1 for word in query_words if word in search_text_lower)
            if keyword_matches > 0:
                keyword_score = (keyword_matches / len(query_words)) * 100
                scores.append(keyword_score + 20)  # Bonus for keyword matches
            
            # 2. Partial ratio (good for partial matches)
            partial_score = fuzz.partial_ratio(query_lower, search_text_lower)
            scores.append(partial_score)
            
            # 3. Token sort ratio (good for word order variations)
            token_sort_score = fuzz.token_sort_ratio(query_lower, search_text_lower)
            scores.append(token_sort_score)
            
            # 4. Token set ratio (good for subset matches)
            token_set_score = fuzz.token_set_ratio(query_lower, search_text_lower)
            scores.append(token_set_score)
            
            # 5. Check if query is contained in any part
            if query_lower in search_text_lower:
                scores.append(90)  # High score for contained match
            
            # Use the maximum score
            final_score = max(scores) if scores else 0
            
            # Boost score if query matches location or name exactly
            if station.get('location') and query_lower in station['location'].lower():
                final_score = max(final_score, 95)
            if query_lower in station['name'].lower():
                final_score = max(final_score, 90)
            
            if final_score >= threshold:
                station_copy = station.copy()
                station_copy['similarity_score'] = round(final_score, 2)
                matches.append(station_copy)
        
        # Sort by score (descending) and return top results
        matches.sort(key=lambda x: x['similarity_score'], reverse=True)
        return matches[:limit]
    
    def search_by_location(self, location_query: str, radius_km: Optional[float] = None) -> List[Dict]:
        """
        Search stations by location - matches location keywords in station names/locations
        
        Args:
            location_query: Location to search for (matches in station names/locations)
            radius_km: Optional radius in kilometers for distance-based filtering
            
        Returns:
            List of stations matching the location
        """
        if not location_query:
            return []
        
        location_lower = location_query.lower().strip()
        location_words = location_lower.split()
        
        results = []
        
        # First, find stations by matching location keywords in names/locations
        for station in self.stations:
            match_score = 0
            search_text = f"{station['name']} {station.get('location', '')} {station.get('original_name', '')}"
            search_text_lower = search_text.lower()
            
            # Check for exact location match
            if station.get('location') and location_lower in station['location'].lower():
                match_score = 100
            elif location_lower in search_text_lower:
                match_score = 90
            else:
                # Check for keyword matches
                keyword_matches = sum(1 for word in location_words if word in search_text_lower)
                if keyword_matches > 0:
                    match_score = (keyword_matches / len(location_words)) * 80
                
                # Also use fuzzy matching
                fuzzy_score = fuzz.partial_ratio(location_lower, search_text_lower)
                match_score = max(match_score, fuzzy_score * 0.7)
            
            if match_score >= 50:  # Lower threshold for location matching
                station_copy = station.copy()
                station_copy['location_match_score'] = round(match_score, 2)
                
                # If radius is specified and station has coordinates, calculate distance
                if radius_km and station.get('coordinates'):
                    # Geocode the search location if needed
                    center_coords = self._geocode_location(location_query)
                    if center_coords:
                        center_point = (center_coords['lat'], center_coords['lon'])
                        station_point = (station['coordinates']['lat'], station['coordinates']['lon'])
                        distance = geodesic(center_point, station_point).kilometers
                        station_copy['distance_km'] = round(distance, 2)
                        
                        # Filter by radius if specified
                        if distance > radius_km:
                            continue
                
                results.append(station_copy)
        
        # Sort by match score (descending), then by distance if available
        results.sort(key=lambda x: (
            -x.get('location_match_score', 0),
            x.get('distance_km', float('inf'))
        ))
        
        return results
    
    def filter_by_zone(self, zone: str) -> List[Dict]:
        """
        Filter stations by zone
        
        Args:
            zone: Zone name to filter by
            
        Returns:
            List of stations in the zone
        """
        zone_lower = zone.lower()
        return [
            station for station in self.stations
            if station['zone'].lower() == zone_lower
        ]
    
    def search(self, query: Optional[str] = None, 
               location: Optional[str] = None,
               radius_km: Optional[float] = None,
               zone: Optional[str] = None,
               limit: int = 20) -> List[Dict]:
        """
        Comprehensive search with multiple filters
        
        Args:
            query: Fuzzy search query for station name (matches keywords)
            location: Location to search for (matches in station names/locations)
            radius_km: Optional radius in km for distance-based location filtering
            zone: Zone filter
            limit: Maximum results
            
        Returns:
            List of matching stations
        """
        results = self.stations.copy()
        
        # Apply zone filter first
        if zone:
            results = [s for s in results if s['zone'].lower() == zone.lower()]
        
        # Apply location-based filter (keyword matching in station names/locations)
        if location:
            location_lower = location.lower().strip()
            location_words = location_lower.split()
            filtered_results = []
            
            for station in results:
                match_score = 0
                search_text = f"{station['name']} {station.get('location', '')} {station.get('original_name', '')}"
                search_text_lower = search_text.lower()
                
                # Check for exact location match
                if station.get('location') and location_lower in station['location'].lower():
                    match_score = 100
                elif location_lower in search_text_lower:
                    match_score = 90
                else:
                    # Check for keyword matches
                    keyword_matches = sum(1 for word in location_words if word in search_text_lower)
                    if keyword_matches > 0:
                        match_score = (keyword_matches / len(location_words)) * 80
                    
                    # Also use fuzzy matching
                    fuzzy_score = fuzz.partial_ratio(location_lower, search_text_lower)
                    match_score = max(match_score, fuzzy_score * 0.7)
                
                if match_score >= 50:  # Lower threshold for location matching
                    station_copy = station.copy()
                    station_copy['location_match_score'] = round(match_score, 2)
                    
                    # If radius is specified and station has coordinates, calculate distance
                    if radius_km and station.get('coordinates'):
                        center_coords = self._geocode_location(location)
                        if center_coords:
                            center_point = (center_coords['lat'], center_coords['lon'])
                            station_point = (station['coordinates']['lat'], station['coordinates']['lon'])
                            distance = geodesic(center_point, station_point).kilometers
                            station_copy['distance_km'] = round(distance, 2)
                            
                            # Filter by radius if specified
                            if distance > radius_km:
                                continue
                    
                    filtered_results.append(station_copy)
            
            results = filtered_results
        
        # Apply fuzzy search for query (keyword matching)
        if query:
            query_lower = query.lower().strip()
            query_words = query_lower.split()
            scored_results = []
            
            for station in results:
                search_text = f"{station['name']} {station.get('location', '')} {station.get('original_name', '')}"
                search_text_lower = search_text.lower()
                
                scores = []
                
                # 1. Exact keyword match
                keyword_matches = sum(1 for word in query_words if word in search_text_lower)
                if keyword_matches > 0:
                    keyword_score = (keyword_matches / len(query_words)) * 100
                    scores.append(keyword_score + 20)
                
                # 2. Multiple fuzzy scoring methods
                scores.append(fuzz.partial_ratio(query_lower, search_text_lower))
                scores.append(fuzz.token_sort_ratio(query_lower, search_text_lower))
                scores.append(fuzz.token_set_ratio(query_lower, search_text_lower))
                
                # 3. Check if query is contained
                if query_lower in search_text_lower:
                    scores.append(90)
                
                # Boost if matches name or location exactly
                if query_lower in station['name'].lower():
                    scores.append(90)
                if station.get('location') and query_lower in station['location'].lower():
                    scores.append(95)
                
                final_score = max(scores) if scores else 0
                
                if final_score >= 50:  # Lower threshold
                    station_copy = station.copy()
                    station_copy['similarity_score'] = round(final_score, 2)
                    scored_results.append(station_copy)
            
            results = scored_results
            # Sort by similarity score
            results.sort(key=lambda x: x.get('similarity_score', 0), reverse=True)
        else:
            # If no query, sort by location match score if available
            if location:
                results.sort(key=lambda x: (
                    -x.get('location_match_score', 0),
                    x.get('distance_km', float('inf'))
                ))
        
        return results[:limit]
    
    def get_all_zones(self) -> List[str]:
        """Get list of all available zones"""
        return list(self.zones.keys())
    
    def get_statistics(self) -> Dict:
        """Get statistics about loaded stations"""
        stats = {
            'total_stations': len(self.stations),
            'stations_with_coordinates': sum(1 for s in self.stations if s.get('coordinates')),
            'zones': {}
        }
        
        for zone in self.zones.keys():
            stats['zones'][zone] = sum(1 for s in self.stations if s['zone'] == zone)
        
        return stats


if __name__ == "__main__":
    # Example usage
    search_system = CNGStationSearch('ro_names_only.csv')
    
    print("\n=== Statistics ===")
    stats = search_system.get_statistics()
    print(f"Total stations: {stats['total_stations']}")
    print(f"Stations with coordinates: {stats['stations_with_coordinates']}")
    print("\nStations by zone:")
    for zone, count in stats['zones'].items():
        print(f"  {zone}: {count}")
    
    print("\n=== Example: Fuzzy Search ===")
    results = search_system.fuzzy_search("Andheri", limit=5)
    for result in results:
        print(f"{result['name']} - {result.get('location', 'N/A')} ({result.get('similarity_score', 0)}%)")
    
    print("\n=== Example: Zone Filter ===")
    results = search_system.filter_by_zone("Mumbai")
    print(f"Found {len(results)} stations in Mumbai")
    
    print("\n=== Example: Location Search ===")
    results = search_system.search_by_location("Andheri", radius_km=5)
    print(f"Found {len(results)} stations within 5km of Andheri")
    for result in results[:5]:
        print(f"{result['name']} - {result.get('distance_km', 'N/A')}km away")

