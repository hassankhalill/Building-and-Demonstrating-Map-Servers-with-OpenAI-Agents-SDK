"""
Elevation Profile Map Server Implementation
Following MCP (Model Context Protocol) conventions for OpenAI Agents SDK

This server provides terrain elevation and topography information.
"""

import asyncio
import math
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass


@dataclass
class ServerParams:
    """
    Server configuration parameters following MCP conventions.
    """
    name: str = "ElevationProfileServer"
    timeout: int = 10
    rate_limit_delay: float = 0.5


class ElevationProfileServer:
    """
    Elevation Profile Map Server implementing MCP protocol patterns.

    Provides three core operations:
    1. Get Point Elevation: Elevation at a specific point
    2. Get Elevation Profile: Elevation along a path
    3. Get Terrain Analysis: Terrain characteristics of an area
    """

    def __init__(self, params: Optional[ServerParams] = None):
        """Initialize the Elevation server with configuration parameters."""
        self.params = params or ServerParams()
        self._last_request_time = 0

    async def _rate_limit(self):
        """Enforce rate limiting."""
        current_time = asyncio.get_event_loop().time()
        time_since_last = current_time - self._last_request_time

        if time_since_last < self.params.rate_limit_delay:
            await asyncio.sleep(self.params.rate_limit_delay - time_since_last)

        self._last_request_time = asyncio.get_event_loop().time()

    def _calculate_elevation(self, latitude: float, longitude: float) -> float:
        """
        Calculate realistic elevation based on coordinates.
        Uses mathematical model to simulate terrain.
        In production, this would use real elevation data (SRTM, ASTER, etc.)
        """
        # Simplified terrain model using sine waves
        # Mountains along certain latitudes, plains elsewhere

        # Mountain ranges around certain latitudes
        mountain_factor = abs(math.sin(latitude * 0.1)) * 2000

        # Longitude variation (creates valleys and peaks)
        valley_factor = math.sin(longitude * 0.15) * 500

        # Distance from equator effect (higher elevations away from equator)
        latitude_effect = abs(latitude) * 10

        # Base elevation (sea level to moderate)
        base_elevation = 100

        elevation = base_elevation + mountain_factor + valley_factor + latitude_effect

        # Add some randomness based on coordinates
        seed = int((latitude + longitude) * 1000) % 100
        noise = (seed - 50) * 5

        elevation = max(0, elevation + noise)  # No negative elevations (below sea level would be 0)

        return round(elevation, 1)

    async def get_point_elevation(
        self,
        latitude: float,
        longitude: float
    ) -> Dict[str, Any]:
        """
        Get elevation at a specific geographic point.

        Args:
            latitude: Point latitude
            longitude: Point longitude

        Returns:
            Elevation information for the point

        Example:
            >>> server = ElevationProfileServer()
            >>> elevation = await server.get_point_elevation(40.7128, -74.0060)
        """
        await self._rate_limit()

        elevation_meters = self._calculate_elevation(latitude, longitude)
        elevation_feet = round(elevation_meters * 3.28084, 1)

        # Classify terrain based on elevation
        if elevation_meters < 200:
            terrain_type = "Lowland/Plain"
        elif elevation_meters < 500:
            terrain_type = "Hills"
        elif elevation_meters < 1500:
            terrain_type = "Mountainous"
        else:
            terrain_type = "High Mountain"

        return {
            'coordinates': {'latitude': latitude, 'longitude': longitude},
            'elevation_meters': elevation_meters,
            'elevation_feet': elevation_feet,
            'terrain_type': terrain_type,
            'note': 'Simulated elevation data (production would use SRTM/ASTER data)'
        }

    async def get_elevation_profile(
        self,
        start_coords: Tuple[float, float],
        end_coords: Tuple[float, float],
        samples: int = 20
    ) -> Dict[str, Any]:
        """
        Get elevation profile along a path between two points.

        Args:
            start_coords: Starting point (latitude, longitude)
            end_coords: Ending point (latitude, longitude)
            samples: Number of elevation samples along the path (default: 20)

        Returns:
            Elevation profile with multiple sample points

        Example:
            >>> server = ElevationProfileServer()
            >>> profile = await server.get_elevation_profile(
            ...     (40.7128, -74.0060),
            ...     (34.0522, -118.2437),
            ...     samples=30
            ... )
        """
        await self._rate_limit()

        samples = min(max(samples, 5), 100)  # Clamp between 5-100

        start_lat, start_lon = start_coords
        end_lat, end_lon = end_coords

        # Calculate distance using Haversine
        R = 6371.0  # Earth radius in km
        lat1, lon1 = math.radians(start_lat), math.radians(start_lon)
        lat2, lon2 = math.radians(end_lat), math.radians(end_lon)

        dlat = lat2 - lat1
        dlon = lon2 - lon1
        a = math.sin(dlat/2)**2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon/2)**2
        c = 2 * math.atan2(math.sqrt(a), math.sqrt(1-a))
        total_distance_km = R * c

        # Generate elevation samples along the path
        profile_points = []
        elevations = []

        for i in range(samples):
            fraction = i / (samples - 1) if samples > 1 else 0

            # Interpolate coordinates
            current_lat = start_lat + (end_lat - start_lat) * fraction
            current_lon = start_lon + (end_lon - start_lon) * fraction

            elevation = self._calculate_elevation(current_lat, current_lon)
            distance_km = total_distance_km * fraction

            profile_points.append({
                'point_number': i + 1,
                'distance_km': round(distance_km, 2),
                'coordinates': {
                    'latitude': round(current_lat, 6),
                    'longitude': round(current_lon, 6)
                },
                'elevation_meters': elevation
            })

            elevations.append(elevation)

        # Calculate statistics
        min_elevation = min(elevations)
        max_elevation = max(elevations)
        avg_elevation = sum(elevations) / len(elevations)

        # Calculate total elevation gain/loss
        elevation_gain = sum(max(0, elevations[i] - elevations[i-1]) for i in range(1, len(elevations)))
        elevation_loss = sum(max(0, elevations[i-1] - elevations[i]) for i in range(1, len(elevations)))

        return {
            'start_coords': start_coords,
            'end_coords': end_coords,
            'total_distance_km': round(total_distance_km, 2),
            'samples': samples,
            'elevation_stats': {
                'minimum_meters': round(min_elevation, 1),
                'maximum_meters': round(max_elevation, 1),
                'average_meters': round(avg_elevation, 1),
                'elevation_gain_meters': round(elevation_gain, 1),
                'elevation_loss_meters': round(elevation_loss, 1)
            },
            'profile_points': profile_points,
            'note': 'Simulated elevation profile (production would use real terrain data)'
        }

    async def get_terrain_analysis(
        self,
        center_coords: Tuple[float, float],
        radius_km: float = 10
    ) -> Dict[str, Any]:
        """
        Analyze terrain characteristics around a point.

        Args:
            center_coords: Center point (latitude, longitude)
            radius_km: Analysis radius in kilometers (default: 10)

        Returns:
            Terrain analysis including slope, roughness, and characteristics

        Example:
            >>> server = ElevationProfileServer()
            >>> analysis = await server.get_terrain_analysis((45.5, -122.6), radius_km=15)
        """
        await self._rate_limit()

        center_lat, center_lon = center_coords

        # Sample elevations in a grid around the center
        grid_size = 5
        sample_points = []
        elevations = []

        for i in range(grid_size):
            for j in range(grid_size):
                # Calculate offset from center (simplified)
                lat_offset = (i - grid_size/2) * (radius_km / 111.0)  # Rough km to degrees
                lon_offset = (j - grid_size/2) * (radius_km / (111.0 * math.cos(math.radians(center_lat))))

                sample_lat = center_lat + lat_offset
                sample_lon = center_lon + lon_offset

                elevation = self._calculate_elevation(sample_lat, sample_lon)
                elevations.append(elevation)
                sample_points.append({
                    'latitude': round(sample_lat, 4),
                    'longitude': round(sample_lon, 4),
                    'elevation_meters': elevation
                })

        # Calculate terrain statistics
        min_elev = min(elevations)
        max_elev = max(elevations)
        avg_elev = sum(elevations) / len(elevations)
        elevation_range = max_elev - min_elev

        # Estimate terrain roughness (standard deviation of elevations)
        variance = sum((e - avg_elev) ** 2 for e in elevations) / len(elevations)
        roughness = math.sqrt(variance)

        # Classify terrain
        if elevation_range < 50:
            terrain_class = "Flat/Plains"
            difficulty = "Easy"
        elif elevation_range < 200:
            terrain_class = "Rolling Hills"
            difficulty = "Moderate"
        elif elevation_range < 500:
            terrain_class = "Hilly"
            difficulty = "Challenging"
        else:
            terrain_class = "Mountainous"
            difficulty = "Difficult"

        # Estimate average slope
        avg_slope_percent = (elevation_range / (radius_km * 1000)) * 100 if radius_km > 0 else 0

        return {
            'center_coords': center_coords,
            'analysis_radius_km': radius_km,
            'terrain_classification': terrain_class,
            'difficulty_rating': difficulty,
            'elevation_stats': {
                'minimum_meters': round(min_elev, 1),
                'maximum_meters': round(max_elev, 1),
                'average_meters': round(avg_elev, 1),
                'elevation_range_meters': round(elevation_range, 1)
            },
            'terrain_metrics': {
                'roughness_index': round(roughness, 1),
                'average_slope_percent': round(avg_slope_percent, 2),
                'sample_points': len(sample_points)
            },
            'sample_grid': sample_points,
            'note': 'Simulated terrain analysis (production would use DEM data)'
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
                    "name": "get_point_elevation",
                    "description": "Get the elevation (altitude) at a specific geographic point in meters and feet, with terrain classification.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "latitude": {
                                "type": "number",
                                "description": "Point latitude"
                            },
                            "longitude": {
                                "type": "number",
                                "description": "Point longitude"
                            }
                        },
                        "required": ["latitude", "longitude"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "get_elevation_profile",
                    "description": "Get elevation profile along a path between two points, showing how elevation changes along the route. Useful for hiking, cycling route planning.",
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
                                "description": "Ending point latitude"
                            },
                            "end_longitude": {
                                "type": "number",
                                "description": "Ending point longitude"
                            },
                            "samples": {
                                "type": "integer",
                                "description": "Number of elevation samples along the path (5-100)",
                                "default": 20
                            }
                        },
                        "required": ["start_latitude", "start_longitude", "end_latitude", "end_longitude"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "get_terrain_analysis",
                    "description": "Analyze terrain characteristics around a location including slope, roughness, and terrain classification. Useful for assessing hiking difficulty or land suitability.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "center_latitude": {
                                "type": "number",
                                "description": "Center point latitude"
                            },
                            "center_longitude": {
                                "type": "number",
                                "description": "Center point longitude"
                            },
                            "radius_km": {
                                "type": "number",
                                "description": "Analysis radius in kilometers",
                                "default": 10
                            }
                        },
                        "required": ["center_latitude", "center_longitude"]
                    }
                }
            }
        ]

    async def close(self):
        """Clean up resources."""
        pass  # No external resources to clean up
