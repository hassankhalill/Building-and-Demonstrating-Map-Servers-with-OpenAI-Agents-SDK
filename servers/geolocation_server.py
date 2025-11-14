"""
GeoLocation Map Server Implementation
Following MCP (Model Context Protocol) conventions for OpenAI Agents SDK

This server provides geocoding, reverse geocoding, and place search operations
using the Nominatim API (OpenStreetMap).
"""

import asyncio
import httpx
from typing import Dict, List, Any, Optional
from dataclasses import dataclass


@dataclass
class ServerParams:
    """
    Server configuration parameters following MCP conventions.
    """
    name: str = "GeoLocationServer"
    base_url: str = "https://nominatim.openstreetmap.org"
    user_agent: str = "MCPMapServer/1.0"
    timeout: int = 10
    rate_limit_delay: float = 1.0  # Nominatim requires 1 request per second


class GeoLocationServer:
    """
    GeoLocation Map Server implementing MCP protocol patterns.

    Provides three core operations:
    1. Geocoding: Convert address/place name to coordinates
    2. Reverse Geocoding: Convert coordinates to address
    3. Place Search: Search for points of interest
    """

    def __init__(self, params: Optional[ServerParams] = None):
        """Initialize the GeoLocation server with configuration parameters."""
        self.params = params or ServerParams()
        self.client = None
        self._last_request_time = 0

    async def _ensure_client(self):
        """Ensure HTTP client is initialized."""
        if self.client is None:
            self.client = httpx.AsyncClient(
                base_url=self.params.base_url,
                headers={"User-Agent": self.params.user_agent},
                timeout=self.params.timeout
            )

    async def _rate_limit(self):
        """Enforce rate limiting to comply with Nominatim usage policy."""
        current_time = asyncio.get_event_loop().time()
        time_since_last = current_time - self._last_request_time

        if time_since_last < self.params.rate_limit_delay:
            await asyncio.sleep(self.params.rate_limit_delay - time_since_last)

        self._last_request_time = asyncio.get_event_loop().time()

    async def _make_request(self, endpoint: str, params: Dict[str, Any]) -> Any:
        """Make HTTP request with rate limiting."""
        await self._ensure_client()
        await self._rate_limit()

        params['format'] = 'json'
        response = await self.client.get(endpoint, params=params)
        response.raise_for_status()
        return response.json()

    async def geocode(
        self,
        address: str,
        limit: int = 1,
        country_codes: Optional[List[str]] = None
    ) -> List[Dict[str, Any]]:
        """
        Geocode an address or place name to geographic coordinates.

        Args:
            address: The address or place name to geocode
            limit: Maximum number of results to return (default: 1)
            country_codes: Optional list of country codes to restrict search (e.g., ['us', 'ca'])

        Returns:
            List of geocoding results with coordinates and metadata

        Example:
            >>> server = GeoLocationServer()
            >>> results = await server.geocode("1600 Amphitheatre Parkway, Mountain View, CA")
            >>> print(results[0]['lat'], results[0]['lon'])
        """
        params = {
            'q': address,
            'limit': limit,
            'addressdetails': 1
        }

        if country_codes:
            params['countrycodes'] = ','.join(country_codes)

        try:
            results = await self._make_request('/search', params)

            # Format results for consistency
            formatted_results = []
            for result in results:
                formatted_results.append({
                    'latitude': float(result['lat']),
                    'longitude': float(result['lon']),
                    'display_name': result.get('display_name', ''),
                    'address': result.get('address', {}),
                    'place_id': result.get('place_id'),
                    'osm_type': result.get('osm_type'),
                    'osm_id': result.get('osm_id'),
                    'boundingbox': result.get('boundingbox', [])
                })

            return formatted_results

        except Exception as e:
            raise Exception(f"Geocoding failed for '{address}': {str(e)}")

    async def reverse_geocode(
        self,
        latitude: float,
        longitude: float,
        zoom: int = 18
    ) -> Dict[str, Any]:
        """
        Reverse geocode coordinates to an address.

        Args:
            latitude: Latitude coordinate
            longitude: Longitude coordinate
            zoom: Detail level (0-18, where 18 is building level, default: 18)

        Returns:
            Address information for the coordinates

        Example:
            >>> server = GeoLocationServer()
            >>> result = await server.reverse_geocode(37.4224764, -122.0842499)
            >>> print(result['display_name'])
        """
        params = {
            'lat': latitude,
            'lon': longitude,
            'zoom': zoom,
            'addressdetails': 1
        }

        try:
            result = await self._make_request('/reverse', params)

            return {
                'latitude': float(result.get('lat', latitude)),
                'longitude': float(result.get('lon', longitude)),
                'display_name': result.get('display_name', ''),
                'address': result.get('address', {}),
                'place_id': result.get('place_id'),
                'osm_type': result.get('osm_type'),
                'osm_id': result.get('osm_id')
            }

        except Exception as e:
            raise Exception(f"Reverse geocoding failed for ({latitude}, {longitude}): {str(e)}")

    async def search_places(
        self,
        query: str,
        latitude: Optional[float] = None,
        longitude: Optional[float] = None,
        radius: Optional[float] = None,
        limit: int = 10
    ) -> List[Dict[str, Any]]:
        """
        Search for places/points of interest.

        Args:
            query: Search query (e.g., "restaurants", "hotels", "museums")
            latitude: Optional center latitude for proximity search
            longitude: Optional center longitude for proximity search
            radius: Optional search radius in kilometers
            limit: Maximum number of results (default: 10)

        Returns:
            List of matching places with details

        Example:
            >>> server = GeoLocationServer()
            >>> places = await server.search_places(
            ...     "coffee shops",
            ...     latitude=37.7749,
            ...     longitude=-122.4194,
            ...     limit=5
            ... )
        """
        params = {
            'q': query,
            'limit': limit,
            'addressdetails': 1,
            'extratags': 1,
            'namedetails': 1
        }

        # Add proximity search if coordinates provided
        if latitude is not None and longitude is not None:
            params['lat'] = latitude
            params['lon'] = longitude

            # Nominatim uses viewbox for bounded search
            if radius:
                # Calculate rough bounding box (simplified)
                lat_offset = radius / 111.0  # Approximate km per degree latitude
                lon_offset = radius / (111.0 * abs(latitude / 90.0 + 0.01))

                params['viewbox'] = f"{longitude - lon_offset},{latitude + lat_offset},{longitude + lon_offset},{latitude - lat_offset}"
                params['bounded'] = 1

        try:
            results = await self._make_request('/search', params)

            formatted_results = []
            for result in results:
                formatted_results.append({
                    'name': result.get('display_name', ''),
                    'latitude': float(result['lat']),
                    'longitude': float(result['lon']),
                    'type': result.get('type', ''),
                    'category': result.get('class', ''),
                    'address': result.get('address', {}),
                    'place_id': result.get('place_id'),
                    'importance': result.get('importance', 0),
                    'extra_tags': result.get('extratags', {})
                })

            return formatted_results

        except Exception as e:
            raise Exception(f"Place search failed for '{query}': {str(e)}")

    def get_tool_definitions(self) -> List[Dict[str, Any]]:
        """
        Get MCP-compliant tool definitions for agent integration.

        Returns:
            List of tool definitions in OpenAI function calling format
        """
        return [
            {
                "type": "function",
                "function": {
                    "name": "geocode_address",
                    "description": "Convert an address or place name into geographic coordinates (latitude/longitude). Useful for finding the location of streets, buildings, cities, or landmarks.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "address": {
                                "type": "string",
                                "description": "The address or place name to geocode (e.g., '1600 Amphitheatre Parkway, Mountain View, CA' or 'Eiffel Tower')"
                            },
                            "limit": {
                                "type": "integer",
                                "description": "Maximum number of results to return",
                                "default": 1
                            },
                            "country_codes": {
                                "type": "array",
                                "items": {"type": "string"},
                                "description": "Optional list of ISO country codes to restrict search (e.g., ['us', 'ca'])"
                            }
                        },
                        "required": ["address"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "reverse_geocode_coordinates",
                    "description": "Convert geographic coordinates (latitude/longitude) into a human-readable address. Useful for finding what's at a specific location.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "latitude": {
                                "type": "number",
                                "description": "Latitude coordinate (-90 to 90)"
                            },
                            "longitude": {
                                "type": "number",
                                "description": "Longitude coordinate (-180 to 180)"
                            },
                            "zoom": {
                                "type": "integer",
                                "description": "Detail level (0-18, where 18 is building level)",
                                "default": 18
                            }
                        },
                        "required": ["latitude", "longitude"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "search_nearby_places",
                    "description": "Search for places, points of interest, or businesses near a location or globally. Can find restaurants, hotels, museums, shops, etc.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "query": {
                                "type": "string",
                                "description": "Search query describing what to find (e.g., 'coffee shops', 'museums', 'hotels')"
                            },
                            "latitude": {
                                "type": "number",
                                "description": "Center latitude for proximity search (optional)"
                            },
                            "longitude": {
                                "type": "number",
                                "description": "Center longitude for proximity search (optional)"
                            },
                            "radius": {
                                "type": "number",
                                "description": "Search radius in kilometers (optional)"
                            },
                            "limit": {
                                "type": "integer",
                                "description": "Maximum number of results to return",
                                "default": 10
                            }
                        },
                        "required": ["query"]
                    }
                }
            }
        ]

    async def close(self):
        """Clean up resources."""
        if self.client:
            await self.client.aclose()
            self.client = None
