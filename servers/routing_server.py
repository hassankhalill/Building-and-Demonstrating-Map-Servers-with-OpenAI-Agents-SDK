"""
Routing Map Server Implementation
Following MCP (Model Context Protocol) conventions for OpenAI Agents SDK

This server provides route planning, distance calculation, and turn-by-turn directions
using the OpenRouteService API (built on OpenStreetMap data).
"""

import asyncio
import httpx
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass
from math import radians, sin, cos, sqrt, atan2


@dataclass
class ServerParams:
    """
    Server configuration parameters following MCP conventions.
    """
    name: str = "RoutingServer"
    base_url: str = "https://api.openrouteservice.org"
    api_key: Optional[str] = None  # Optional API key for higher rate limits
    timeout: int = 15
    rate_limit_delay: float = 1.5  # Conservative rate limiting


class RoutingServer:
    """
    Routing Map Server implementing MCP protocol patterns.

    Provides three core operations:
    1. Calculate Route: Get turn-by-turn directions between points
    2. Calculate Distance: Compute distance and travel time
    3. Get Isochrone: Find areas reachable within time/distance limit
    """

    PROFILE_TYPES = [
        'driving-car',
        'driving-hgv',  # Heavy goods vehicle
        'cycling-regular',
        'cycling-road',
        'cycling-mountain',
        'foot-walking',
        'foot-hiking',
        'wheelchair'
    ]

    def __init__(self, params: Optional[ServerParams] = None):
        """Initialize the Routing server with configuration parameters."""
        self.params = params or ServerParams()
        self.client = None
        self._last_request_time = 0

    async def _ensure_client(self):
        """Ensure HTTP client is initialized."""
        if self.client is None:
            headers = {}
            if self.params.api_key:
                headers['Authorization'] = self.params.api_key

            self.client = httpx.AsyncClient(
                base_url=self.params.base_url,
                headers=headers,
                timeout=self.params.timeout
            )

    async def _rate_limit(self):
        """Enforce rate limiting."""
        current_time = asyncio.get_event_loop().time()
        time_since_last = current_time - self._last_request_time

        if time_since_last < self.params.rate_limit_delay:
            await asyncio.sleep(self.params.rate_limit_delay - time_since_last)

        self._last_request_time = asyncio.get_event_loop().time()

    @staticmethod
    def calculate_haversine_distance(
        lat1: float, lon1: float,
        lat2: float, lon2: float
    ) -> float:
        """
        Calculate straight-line distance between two points using Haversine formula.

        Args:
            lat1, lon1: First point coordinates
            lat2, lon2: Second point coordinates

        Returns:
            Distance in kilometers
        """
        R = 6371.0  # Earth's radius in kilometers

        lat1_rad, lon1_rad = radians(lat1), radians(lon1)
        lat2_rad, lon2_rad = radians(lat2), radians(lon2)

        dlat = lat2_rad - lat1_rad
        dlon = lon2_rad - lon1_rad

        a = sin(dlat / 2)**2 + cos(lat1_rad) * cos(lat2_rad) * sin(dlon / 2)**2
        c = 2 * atan2(sqrt(a), sqrt(1 - a))

        return R * c

    async def calculate_route(
        self,
        start_coords: Tuple[float, float],
        end_coords: Tuple[float, float],
        profile: str = 'driving-car',
        include_geometry: bool = True,
        include_instructions: bool = True
    ) -> Dict[str, Any]:
        """
        Calculate a route between two points with turn-by-turn directions.

        Args:
            start_coords: Starting point (latitude, longitude)
            end_coords: Ending point (latitude, longitude)
            profile: Transportation mode (default: 'driving-car')
            include_geometry: Whether to include route geometry
            include_instructions: Whether to include turn-by-turn instructions

        Returns:
            Route information including distance, duration, and directions

        Example:
            >>> server = RoutingServer()
            >>> route = await server.calculate_route(
            ...     start_coords=(37.7749, -122.4194),
            ...     end_coords=(37.8044, -122.2712),
            ...     profile='driving-car'
            ... )
        """
        if profile not in self.PROFILE_TYPES:
            raise ValueError(f"Invalid profile. Must be one of: {', '.join(self.PROFILE_TYPES)}")

        # For demonstration without API key, use fallback calculation
        if not self.params.api_key:
            return await self._calculate_route_fallback(
                start_coords, end_coords, profile, include_geometry, include_instructions
            )

        await self._ensure_client()
        await self._rate_limit()

        # OpenRouteService expects coordinates as [longitude, latitude]
        coordinates = [
            [start_coords[1], start_coords[0]],
            [end_coords[1], end_coords[0]]
        ]

        payload = {
            "coordinates": coordinates,
            "instructions": include_instructions,
            "geometry": include_geometry
        }

        try:
            response = await self.client.post(
                f"/v2/directions/{profile}",
                json=payload
            )
            response.raise_for_status()
            data = response.json()

            route = data['routes'][0]
            summary = route['summary']

            result = {
                'distance_km': summary['distance'] / 1000,
                'duration_minutes': summary['duration'] / 60,
                'start_coords': start_coords,
                'end_coords': end_coords,
                'profile': profile
            }

            if include_instructions and 'segments' in route:
                instructions = []
                for segment in route['segments']:
                    for step in segment.get('steps', []):
                        instructions.append({
                            'instruction': step.get('instruction', ''),
                            'distance_km': step.get('distance', 0) / 1000,
                            'duration_minutes': step.get('duration', 0) / 60,
                            'type': step.get('type', '')
                        })
                result['instructions'] = instructions

            if include_geometry and 'geometry' in route:
                result['geometry'] = route['geometry']

            return result

        except Exception as e:
            # Fallback to basic calculation if API fails
            return await self._calculate_route_fallback(
                start_coords, end_coords, profile, include_geometry, include_instructions
            )

    async def _calculate_route_fallback(
        self,
        start_coords: Tuple[float, float],
        end_coords: Tuple[float, float],
        profile: str,
        include_geometry: bool,
        include_instructions: bool
    ) -> Dict[str, Any]:
        """
        Fallback route calculation using Haversine distance.
        Provides basic estimates when API is unavailable.
        """
        distance_km = self.calculate_haversine_distance(
            start_coords[0], start_coords[1],
            end_coords[0], end_coords[1]
        )

        # Estimate duration based on profile (average speeds)
        speed_kmh = {
            'driving-car': 60,
            'driving-hgv': 50,
            'cycling-regular': 15,
            'cycling-road': 25,
            'cycling-mountain': 12,
            'foot-walking': 5,
            'foot-hiking': 4,
            'wheelchair': 4
        }

        avg_speed = speed_kmh.get(profile, 50)
        duration_minutes = (distance_km / avg_speed) * 60

        result = {
            'distance_km': round(distance_km, 2),
            'duration_minutes': round(duration_minutes, 2),
            'start_coords': start_coords,
            'end_coords': end_coords,
            'profile': profile,
            'note': 'Estimated using straight-line distance (Haversine formula)'
        }

        if include_instructions:
            result['instructions'] = [
                {
                    'instruction': f'Head towards destination from ({start_coords[0]:.4f}, {start_coords[1]:.4f})',
                    'distance_km': distance_km,
                    'duration_minutes': duration_minutes,
                    'type': 'depart'
                },
                {
                    'instruction': f'Arrive at destination ({end_coords[0]:.4f}, {end_coords[1]:.4f})',
                    'distance_km': 0,
                    'duration_minutes': 0,
                    'type': 'arrive'
                }
            ]

        if include_geometry:
            # Simple straight line geometry
            result['geometry'] = {
                'type': 'LineString',
                'coordinates': [
                    [start_coords[1], start_coords[0]],
                    [end_coords[1], end_coords[0]]
                ]
            }

        return result

    async def calculate_distance_matrix(
        self,
        origins: List[Tuple[float, float]],
        destinations: List[Tuple[float, float]],
        profile: str = 'driving-car'
    ) -> Dict[str, Any]:
        """
        Calculate distances and durations between multiple origin and destination points.

        Args:
            origins: List of origin coordinates [(lat, lon), ...]
            destinations: List of destination coordinates [(lat, lon), ...]
            profile: Transportation mode

        Returns:
            Distance matrix with distances and durations

        Example:
            >>> server = RoutingServer()
            >>> matrix = await server.calculate_distance_matrix(
            ...     origins=[(37.7749, -122.4194), (37.8044, -122.2712)],
            ...     destinations=[(37.3382, -121.8863)],
            ...     profile='driving-car'
            ... )
        """
        if profile not in self.PROFILE_TYPES:
            raise ValueError(f"Invalid profile. Must be one of: {', '.join(self.PROFILE_TYPES)}")

        # Calculate matrix using Haversine for all pairs
        distances = []
        durations = []

        speed_kmh = {
            'driving-car': 60,
            'driving-hgv': 50,
            'cycling-regular': 15,
            'cycling-road': 25,
            'cycling-mountain': 12,
            'foot-walking': 5,
            'foot-hiking': 4,
            'wheelchair': 4
        }
        avg_speed = speed_kmh.get(profile, 50)

        for origin in origins:
            origin_distances = []
            origin_durations = []

            for dest in destinations:
                dist_km = self.calculate_haversine_distance(
                    origin[0], origin[1], dest[0], dest[1]
                )
                duration_min = (dist_km / avg_speed) * 60

                origin_distances.append(round(dist_km, 2))
                origin_durations.append(round(duration_min, 2))

            distances.append(origin_distances)
            durations.append(origin_durations)

        return {
            'origins': origins,
            'destinations': destinations,
            'distances_km': distances,
            'durations_minutes': durations,
            'profile': profile,
            'note': 'Calculated using Haversine formula'
        }

    async def get_reachable_area(
        self,
        center_coords: Tuple[float, float],
        range_minutes: float,
        profile: str = 'driving-car',
        range_type: str = 'time'
    ) -> Dict[str, Any]:
        """
        Calculate the area reachable from a point within a given time or distance.
        This creates an isochrone/isodistance polygon.

        Args:
            center_coords: Center point (latitude, longitude)
            range_minutes: Time range in minutes (for time-based) or distance in km (for distance-based)
            profile: Transportation mode
            range_type: 'time' or 'distance'

        Returns:
            Reachable area information

        Example:
            >>> server = RoutingServer()
            >>> area = await server.get_reachable_area(
            ...     center_coords=(37.7749, -122.4194),
            ...     range_minutes=15,
            ...     profile='driving-car',
            ...     range_type='time'
            ... )
        """
        if profile not in self.PROFILE_TYPES:
            raise ValueError(f"Invalid profile. Must be one of: {', '.join(self.PROFILE_TYPES)}")

        if range_type not in ['time', 'distance']:
            raise ValueError("range_type must be 'time' or 'distance'")

        # Calculate approximate radius
        speed_kmh = {
            'driving-car': 60,
            'driving-hgv': 50,
            'cycling-regular': 15,
            'cycling-road': 25,
            'cycling-mountain': 12,
            'foot-walking': 5,
            'foot-hiking': 4,
            'wheelchair': 4
        }

        avg_speed = speed_kmh.get(profile, 50)

        if range_type == 'time':
            radius_km = (avg_speed / 60) * range_minutes
            range_value = range_minutes
            range_unit = 'minutes'
        else:
            radius_km = range_minutes  # Actually in km for distance type
            range_value = range_minutes
            range_unit = 'kilometers'

        # Generate approximate circular polygon (simplified isochrone)
        import math
        num_points = 16
        polygon_coords = []

        # Rough conversion: 1 degree latitude ≈ 111 km
        lat_offset = radius_km / 111.0
        lon_offset = radius_km / (111.0 * abs(math.cos(math.radians(center_coords[0]))))

        for i in range(num_points + 1):
            angle = (2 * math.pi * i) / num_points
            lat = center_coords[0] + lat_offset * math.sin(angle)
            lon = center_coords[1] + lon_offset * math.cos(angle)
            polygon_coords.append([lon, lat])

        return {
            'center_coords': center_coords,
            'range_value': range_value,
            'range_unit': range_unit,
            'range_type': range_type,
            'profile': profile,
            'approximate_radius_km': round(radius_km, 2),
            'geometry': {
                'type': 'Polygon',
                'coordinates': [polygon_coords]
            },
            'note': 'Simplified isochrone using circular approximation'
        }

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
                    "name": "calculate_route",
                    "description": "Calculate a route between two locations with turn-by-turn directions, distance, and estimated travel time. Supports various transportation modes.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "start_latitude": {
                                "type": "number",
                                "description": "Starting point latitude"
                            },
                            "start_longitude": {
                                "type": "number",
                                "description": "Starting point longitude"
                            },
                            "end_latitude": {
                                "type": "number",
                                "description": "Destination latitude"
                            },
                            "end_longitude": {
                                "type": "number",
                                "description": "Destination longitude"
                            },
                            "profile": {
                                "type": "string",
                                "enum": [
                                    "driving-car", "driving-hgv", "cycling-regular",
                                    "cycling-road", "cycling-mountain", "foot-walking",
                                    "foot-hiking", "wheelchair"
                                ],
                                "description": "Transportation mode",
                                "default": "driving-car"
                            },
                            "include_instructions": {
                                "type": "boolean",
                                "description": "Include turn-by-turn directions",
                                "default": True
                            }
                        },
                        "required": ["start_latitude", "start_longitude", "end_latitude", "end_longitude"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "calculate_travel_distance",
                    "description": "Calculate distances and travel times between multiple origin and destination points. Useful for comparing multiple routes or finding the nearest location.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "origins": {
                                "type": "array",
                                "items": {
                                    "type": "object",
                                    "properties": {
                                        "latitude": {"type": "number"},
                                        "longitude": {"type": "number"}
                                    },
                                    "required": ["latitude", "longitude"]
                                },
                                "description": "List of origin points"
                            },
                            "destinations": {
                                "type": "array",
                                "items": {
                                    "type": "object",
                                    "properties": {
                                        "latitude": {"type": "number"},
                                        "longitude": {"type": "number"}
                                    },
                                    "required": ["latitude", "longitude"]
                                },
                                "description": "List of destination points"
                            },
                            "profile": {
                                "type": "string",
                                "enum": [
                                    "driving-car", "driving-hgv", "cycling-regular",
                                    "cycling-road", "cycling-mountain", "foot-walking",
                                    "foot-hiking", "wheelchair"
                                ],
                                "description": "Transportation mode",
                                "default": "driving-car"
                            }
                        },
                        "required": ["origins", "destinations"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "find_reachable_area",
                    "description": "Find all areas reachable from a starting point within a specified time or distance limit. Creates an isochrone map showing accessible regions.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "center_latitude": {
                                "type": "number",
                                "description": "Starting point latitude"
                            },
                            "center_longitude": {
                                "type": "number",
                                "description": "Starting point longitude"
                            },
                            "range_value": {
                                "type": "number",
                                "description": "Time in minutes or distance in kilometers"
                            },
                            "range_type": {
                                "type": "string",
                                "enum": ["time", "distance"],
                                "description": "Whether range_value is time or distance",
                                "default": "time"
                            },
                            "profile": {
                                "type": "string",
                                "enum": [
                                    "driving-car", "driving-hgv", "cycling-regular",
                                    "cycling-road", "cycling-mountain", "foot-walking",
                                    "foot-hiking", "wheelchair"
                                ],
                                "description": "Transportation mode",
                                "default": "driving-car"
                            }
                        },
                        "required": ["center_latitude", "center_longitude", "range_value"]
                    }
                }
            }
        ]

    async def close(self):
        """Clean up resources."""
        if self.client:
            await self.client.aclose()
            self.client = None
