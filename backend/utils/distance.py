import math
from typing import List, Tuple


def haversine_distance(lat1: float, lng1: float, lat2: float, lng2: float) -> float:
    """
    Calculate the great circle distance between two points on Earth.
    
    Args:
        lat1, lng1: Latitude and longitude of first point in decimal degrees
        lat2, lng2: Latitude and longitude of second point in decimal degrees
    
    Returns:
        Distance in kilometers
    """
    # Earth's radius in kilometers
    R = 6371.0
    
    # Convert degrees to radians
    lat1_rad = math.radians(lat1)
    lng1_rad = math.radians(lng1)
    lat2_rad = math.radians(lat2)
    lng2_rad = math.radians(lng2)
    
    # Haversine formula
    dlat = lat2_rad - lat1_rad
    dlng = lng2_rad - lng1_rad
    
    a = math.sin(dlat / 2)**2 + math.cos(lat1_rad) * math.cos(lat2_rad) * math.sin(dlng / 2)**2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    
    distance = R * c
    return distance


def build_distance_matrix(locations: List[Tuple[float, float]]) -> dict[Tuple[int, int], int]:
    """
    Build a distance matrix for a list of locations.
    
    Args:
        locations: List of (lat, lng) tuples
    
    Returns:
        Dictionary mapping (i, j) to distance in km (rounded to int for unified_planning)
    """
    n = len(locations)
    distance_matrix = {}
    
    for i in range(n):
        for j in range(n):
            if i != j:
                lat1, lng1 = locations[i]
                lat2, lng2 = locations[j]
                dist = haversine_distance(lat1, lng1, lat2, lng2)
                # Round to integer for unified_planning (it uses IntType for distances)
                distance_matrix[(i, j)] = max(1, round(dist))
            else:
                distance_matrix[(i, j)] = 0
    
    return distance_matrix


def calculate_route_distance(waypoints: List[Tuple[float, float]]) -> float:
    """
    Calculate total distance of a route given ordered waypoints.
    
    Args:
        waypoints: Ordered list of (lat, lng) tuples
    
    Returns:
        Total distance in kilometers
    """
    if len(waypoints) < 2:
        return 0.0
    
    total_distance = 0.0
    for i in range(len(waypoints) - 1):
        lat1, lng1 = waypoints[i]
        lat2, lng2 = waypoints[i + 1]
        total_distance += haversine_distance(lat1, lng1, lat2, lng2)
    
    return total_distance

