"""
Realistic road-based distance calculations using OpenStreetMap data.
Falls back to Haversine for offline/error scenarios.
"""
import logging
from typing import Tuple, Dict
from functools import lru_cache

logger = logging.getLogger(__name__)

# Try to import OSMnx, fall back gracefully if not available
try:
    import osmnx as ox
    import networkx as nx
    OSMNX_AVAILABLE = True
    logger.info("OSMnx available - using realistic road distances")
except ImportError:
    OSMNX_AVAILABLE = False
    logger.warning("OSMnx not available - falling back to Haversine distances")

from utils.distance import haversine_distance


# Cache the road network graph
_GRAPH_CACHE = {}


@lru_cache(maxsize=1)
def get_bucharest_graph():
    """
    Get or create the Bucharest road network graph.
    Cached to avoid repeated downloads.
    """
    if not OSMNX_AVAILABLE:
        return None
    
    try:
        logger.info("Loading Bucharest road network (this may take a minute first time)...")
        # Get drivable roads in Bucharest
        G = ox.graph_from_place(
            "Bucharest, Romania",
            network_type="drive",  # Drivable roads only
            simplify=True
        )
        logger.info(f"Loaded graph with {len(G.nodes)} nodes and {len(G.edges)} edges")
        return G
    except Exception as e:
        logger.error(f"Failed to load OSM graph: {e}")
        return None


def get_realistic_distance(lat1: float, lng1: float, lat2: float, lng2: float) -> float:
    """
    Calculate realistic driving distance using road network.
    Falls back to Haversine if OSMnx unavailable or routing fails.
    
    Args:
        lat1, lng1: Origin coordinates
        lat2, lng2: Destination coordinates
        
    Returns:
        Distance in kilometers
    """
    # Try realistic routing first
    if OSMNX_AVAILABLE:
        try:
            G = get_bucharest_graph()
            if G is not None:
                # Find nearest nodes to coordinates
                orig_node = ox.distance.nearest_nodes(G, lng1, lat1)
                dest_node = ox.distance.nearest_nodes(G, lng2, lat2)
                
                # Calculate shortest path
                try:
                    length = nx.shortest_path_length(
                        G, orig_node, dest_node, weight='length'
                    )
                    # Convert meters to kilometers
                    distance_km = length / 1000.0
                    
                    logger.debug(f"Road distance: {distance_km:.2f} km")
                    return distance_km
                    
                except nx.NetworkXNoPath:
                    logger.warning(f"No path found between nodes, using Haversine")
                    
        except Exception as e:
            logger.warning(f"OSMnx routing failed: {e}, using Haversine")
    
    # Fallback to Haversine
    haversine_dist = haversine_distance(lat1, lng1, lat2, lng2)
    # Apply realistic factor: road distance typically 1.3-1.5x straight-line
    realistic_factor = 1.4
    return haversine_dist * realistic_factor


def build_realistic_distance_matrix(
    locations: list[tuple[float, float]]
) -> dict[tuple[int, int], float]:
    """
    Build distance matrix using realistic road distances.
    
    Args:
        locations: List of (lat, lng) tuples
        
    Returns:
        Dictionary mapping (i, j) to distance in km
    """
    matrix = {}
    n = len(locations)
    
    logger.info(f"Building realistic distance matrix for {n} locations...")
    
    for i in range(n):
        for j in range(n):
            if i == j:
                matrix[(i, j)] = 0.0
            else:
                dist = get_realistic_distance(
                    locations[i][0], locations[i][1],
                    locations[j][0], locations[j][1]
                )
                matrix[(i, j)] = dist
    
    logger.info("Distance matrix complete")
    return matrix

