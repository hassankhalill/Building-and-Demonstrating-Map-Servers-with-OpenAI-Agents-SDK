"""
Weather Map Server Implementation
Following MCP (Model Context Protocol) conventions for OpenAI Agents SDK

This server provides weather information for geographic locations.
"""

import asyncio
import httpx
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass
import random


@dataclass
class ServerParams:
    """
    Server configuration parameters following MCP conventions.
    """
    name: str = "WeatherMapServer"
    timeout: int = 10
    rate_limit_delay: float = 1.0


class WeatherMapServer:
    """
    Weather Map Server implementing MCP protocol patterns.

    Provides three core operations:
    1. Get Current Weather: Weather conditions at a location
    2. Get Weather Forecast: Multi-day weather predictions
    3. Get Weather Alerts: Severe weather warnings
    """

    def __init__(self, params: Optional[ServerParams] = None):
        """Initialize the Weather Map server with configuration parameters."""
        self.params = params or ServerParams()
        self.client = None
        self._last_request_time = 0

    async def _rate_limit(self):
        """Enforce rate limiting."""
        current_time = asyncio.get_event_loop().time()
        time_since_last = current_time - self._last_request_time

        if time_since_last < self.params.rate_limit_delay:
            await asyncio.sleep(self.params.rate_limit_delay - time_since_last)

        self._last_request_time = asyncio.get_event_loop().time()

    def _generate_weather_data(
        self,
        latitude: float,
        longitude: float,
        location_name: str = "Location"
    ) -> Dict[str, Any]:
        """
        Generate realistic weather data based on location.
        In production, this would call a real weather API.
        """
        # Simulate weather based on latitude (cooler at poles, warmer at equator)
        base_temp = 25 - abs(latitude) * 0.5
        temp_variation = random.uniform(-5, 5)
        temperature = round(base_temp + temp_variation, 1)

        conditions = [
            "Clear", "Partly Cloudy", "Cloudy", "Light Rain",
            "Rain", "Thunderstorm", "Foggy", "Sunny"
        ]

        # More rain in tropical regions
        if abs(latitude) < 30:
            condition = random.choice(conditions[:6])
        else:
            condition = random.choice(conditions)

        humidity = random.randint(30, 90)
        wind_speed = round(random.uniform(0, 25), 1)
        pressure = random.randint(980, 1030)

        return {
            'location': location_name,
            'coordinates': {'latitude': latitude, 'longitude': longitude},
            'temperature_celsius': temperature,
            'temperature_fahrenheit': round(temperature * 9/5 + 32, 1),
            'condition': condition,
            'humidity_percent': humidity,
            'wind_speed_kmh': wind_speed,
            'pressure_hpa': pressure,
            'visibility_km': random.randint(5, 20),
            'uv_index': random.randint(1, 11)
        }

    async def get_current_weather(
        self,
        latitude: float,
        longitude: float,
        location_name: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Get current weather conditions at a location.

        Args:
            latitude: Location latitude
            longitude: Location longitude
            location_name: Optional name of the location

        Returns:
            Current weather information

        Example:
            >>> server = WeatherMapServer()
            >>> weather = await server.get_current_weather(40.7128, -74.0060, "New York")
        """
        await self._rate_limit()

        if location_name is None:
            location_name = f"Location ({latitude:.4f}, {longitude:.4f})"

        weather_data = self._generate_weather_data(latitude, longitude, location_name)

        return {
            **weather_data,
            'timestamp': 'Current',
            'note': 'Simulated weather data (production would use real API)'
        }

    async def get_weather_forecast(
        self,
        latitude: float,
        longitude: float,
        days: int = 5,
        location_name: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Get weather forecast for upcoming days.

        Args:
            latitude: Location latitude
            longitude: Location longitude
            days: Number of days to forecast (1-7, default: 5)
            location_name: Optional name of the location

        Returns:
            Multi-day weather forecast

        Example:
            >>> server = WeatherMapServer()
            >>> forecast = await server.get_weather_forecast(51.5074, -0.1278, days=5)
        """
        await self._rate_limit()

        if location_name is None:
            location_name = f"Location ({latitude:.4f}, {longitude:.4f})"

        days = min(max(days, 1), 7)  # Clamp between 1-7 days

        forecast_days = []
        for day in range(days):
            # Simulate temperature variation across days
            base_weather = self._generate_weather_data(latitude, longitude, location_name)

            forecast_days.append({
                'day': day + 1,
                'day_name': ['Today', 'Tomorrow', 'Day 3', 'Day 4', 'Day 5', 'Day 6', 'Day 7'][day],
                'high_temp_celsius': base_weather['temperature_celsius'] + random.uniform(2, 5),
                'low_temp_celsius': base_weather['temperature_celsius'] - random.uniform(2, 5),
                'condition': base_weather['condition'],
                'humidity_percent': base_weather['humidity_percent'],
                'wind_speed_kmh': base_weather['wind_speed_kmh'],
                'precipitation_chance': random.randint(0, 100)
            })

        return {
            'location': location_name,
            'coordinates': {'latitude': latitude, 'longitude': longitude},
            'forecast_days': days,
            'forecast': forecast_days,
            'note': 'Simulated forecast data (production would use real API)'
        }

    async def get_weather_alerts(
        self,
        latitude: float,
        longitude: float,
        radius_km: float = 50,
        location_name: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Get severe weather alerts for an area.

        Args:
            latitude: Center latitude
            longitude: Center longitude
            radius_km: Search radius in kilometers (default: 50)
            location_name: Optional name of the location

        Returns:
            Weather alerts and warnings

        Example:
            >>> server = WeatherMapServer()
            >>> alerts = await server.get_weather_alerts(29.7604, -95.3698, radius_km=100)
        """
        await self._rate_limit()

        if location_name is None:
            location_name = f"Location ({latitude:.4f}, {longitude:.4f})"

        # Simulate alerts (in production, this would come from weather API)
        # Generate alerts based on location characteristics
        alerts = []

        # Coastal areas might have storm alerts
        if abs(longitude) > 70:  # Near coasts
            if random.random() < 0.3:
                alerts.append({
                    'severity': 'Moderate',
                    'type': 'Coastal Storm Warning',
                    'description': 'Strong winds and high waves expected',
                    'start_time': 'In 6 hours',
                    'duration_hours': 12
                })

        # Tropical regions might have heat alerts
        if abs(latitude) < 30:
            if random.random() < 0.2:
                alerts.append({
                    'severity': 'Minor',
                    'type': 'Heat Advisory',
                    'description': 'High temperatures expected, stay hydrated',
                    'start_time': 'Now',
                    'duration_hours': 24
                })

        # Random chance of thunderstorm alerts
        if random.random() < 0.15:
            alerts.append({
                'severity': 'Moderate',
                'type': 'Thunderstorm Watch',
                'description': 'Conditions favorable for thunderstorm development',
                'start_time': 'In 3 hours',
                'duration_hours': 6
            })

        return {
            'location': location_name,
            'coordinates': {'latitude': latitude, 'longitude': longitude},
            'search_radius_km': radius_km,
            'active_alerts': len(alerts),
            'alerts': alerts if alerts else [{'message': 'No active weather alerts for this area'}],
            'note': 'Simulated alert data (production would use real API)'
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
                    "name": "get_current_weather",
                    "description": "Get current weather conditions at a specific location including temperature, humidity, wind speed, and conditions.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "latitude": {
                                "type": "number",
                                "description": "Location latitude"
                            },
                            "longitude": {
                                "type": "number",
                                "description": "Location longitude"
                            },
                            "location_name": {
                                "type": "string",
                                "description": "Optional name of the location for display"
                            }
                        },
                        "required": ["latitude", "longitude"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "get_weather_forecast",
                    "description": "Get multi-day weather forecast for a location with daily high/low temperatures and conditions.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "latitude": {
                                "type": "number",
                                "description": "Location latitude"
                            },
                            "longitude": {
                                "type": "number",
                                "description": "Location longitude"
                            },
                            "days": {
                                "type": "integer",
                                "description": "Number of days to forecast (1-7)",
                                "default": 5
                            },
                            "location_name": {
                                "type": "string",
                                "description": "Optional name of the location"
                            }
                        },
                        "required": ["latitude", "longitude"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "get_weather_alerts",
                    "description": "Get severe weather alerts and warnings for an area including storms, heat advisories, and other weather hazards.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "latitude": {
                                "type": "number",
                                "description": "Center latitude"
                            },
                            "longitude": {
                                "type": "number",
                                "description": "Center longitude"
                            },
                            "radius_km": {
                                "type": "number",
                                "description": "Search radius in kilometers",
                                "default": 50
                            },
                            "location_name": {
                                "type": "string",
                                "description": "Optional name of the location"
                            }
                        },
                        "required": ["latitude", "longitude"]
                    }
                }
            }
        ]

    async def close(self):
        """Clean up resources."""
        if self.client:
            await self.client.aclose()
            self.client = None
