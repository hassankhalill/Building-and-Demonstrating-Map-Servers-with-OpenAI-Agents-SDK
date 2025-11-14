"""
Map Services Agent Integration
Integrates 4 Map Servers with OpenAI Assistant Agent
Following Model Context Protocol (MCP) patterns
"""

import os
import asyncio
import json
from typing import Any, Dict, List, Optional
from dotenv import load_dotenv
from openai import AsyncOpenAI

from servers import GeoLocationServer, RoutingServer, WeatherMapServer, ElevationProfileServer

# Load environment variables
load_dotenv()


class MapServicesAgent:
    """
    Agent that integrates multiple map servers and handles user queries.
    Implements MCP protocol for tool routing and execution.

    Integrated Servers:
    - GeoLocationServer: Geocoding and place search
    - RoutingServer: Route planning and navigation
    - WeatherMapServer: Weather conditions and forecasts
    - ElevationProfileServer: Terrain elevation and analysis
    """

    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize the Map Services Agent.

        Args:
            api_key: OpenAI API key (defaults to OPENAI_API_KEY env var)
        """
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        if not self.api_key:
            raise ValueError("OpenAI API key must be provided or set in OPENAI_API_KEY environment variable")

        self.client = AsyncOpenAI(api_key=self.api_key)

        # Initialize all 4 map servers
        self.geo_server = GeoLocationServer()
        self.routing_server = RoutingServer()
        self.weather_server = WeatherMapServer()
        self.elevation_server = ElevationProfileServer()

        # Collect all tool definitions from all servers
        self.tools = []
        self.tools.extend(self.geo_server.get_tool_definitions())
        self.tools.extend(self.routing_server.get_tool_definitions())
        self.tools.extend(self.weather_server.get_tool_definitions())
        self.tools.extend(self.elevation_server.get_tool_definitions())

        # Map function names to actual methods
        self.function_map = {
            # GeoLocation Server (3 tools)
            'geocode_address': self._handle_geocode,
            'reverse_geocode_coordinates': self._handle_reverse_geocode,
            'search_nearby_places': self._handle_search_places,
            # Routing Server (3 tools)
            'calculate_route': self._handle_calculate_route,
            'calculate_travel_distance': self._handle_calculate_distance,
            'find_reachable_area': self._handle_reachable_area,
            # Weather Server (3 tools)
            'get_current_weather': self._handle_current_weather,
            'get_weather_forecast': self._handle_weather_forecast,
            'get_weather_alerts': self._handle_weather_alerts,
            # Elevation Server (3 tools)
            'get_point_elevation': self._handle_point_elevation,
            'get_elevation_profile': self._handle_elevation_profile,
            'get_terrain_analysis': self._handle_terrain_analysis
        }

        self.conversation_history = []

    async def _handle_geocode(self, arguments: Dict[str, Any]) -> str:
        """Handle geocoding function call."""
        result = await self.geo_server.geocode(
            address=arguments['address'],
            limit=arguments.get('limit', 1),
            country_codes=arguments.get('country_codes')
        )
        return json.dumps(result, indent=2)

    async def _handle_reverse_geocode(self, arguments: Dict[str, Any]) -> str:
        """Handle reverse geocoding function call."""
        result = await self.geo_server.reverse_geocode(
            latitude=arguments['latitude'],
            longitude=arguments['longitude'],
            zoom=arguments.get('zoom', 18)
        )
        return json.dumps(result, indent=2)

    async def _handle_search_places(self, arguments: Dict[str, Any]) -> str:
        """Handle place search function call."""
        result = await self.geo_server.search_places(
            query=arguments['query'],
            latitude=arguments.get('latitude'),
            longitude=arguments.get('longitude'),
            radius=arguments.get('radius'),
            limit=arguments.get('limit', 10)
        )
        return json.dumps(result, indent=2)

    async def _handle_calculate_route(self, arguments: Dict[str, Any]) -> str:
        """Handle route calculation function call."""
        result = await self.routing_server.calculate_route(
            start_coords=(arguments['start_latitude'], arguments['start_longitude']),
            end_coords=(arguments['end_latitude'], arguments['end_longitude']),
            profile=arguments.get('profile', 'driving-car'),
            include_instructions=arguments.get('include_instructions', True)
        )
        return json.dumps(result, indent=2)

    async def _handle_calculate_distance(self, arguments: Dict[str, Any]) -> str:
        """Handle distance matrix calculation function call."""
        origins = [(o['latitude'], o['longitude']) for o in arguments['origins']]
        destinations = [(d['latitude'], d['longitude']) for d in arguments['destinations']]

        result = await self.routing_server.calculate_distance_matrix(
            origins=origins,
            destinations=destinations,
            profile=arguments.get('profile', 'driving-car')
        )
        return json.dumps(result, indent=2)

    async def _handle_reachable_area(self, arguments: Dict[str, Any]) -> str:
        """Handle reachable area calculation function call."""
        result = await self.routing_server.get_reachable_area(
            center_coords=(arguments['center_latitude'], arguments['center_longitude']),
            range_minutes=arguments['range_value'],
            profile=arguments.get('profile', 'driving-car'),
            range_type=arguments.get('range_type', 'time')
        )
        return json.dumps(result, indent=2)

    async def _handle_current_weather(self, arguments: Dict[str, Any]) -> str:
        """Handle current weather function call."""
        result = await self.weather_server.get_current_weather(
            latitude=arguments['latitude'],
            longitude=arguments['longitude'],
            location_name=arguments.get('location_name')
        )
        return json.dumps(result, indent=2)

    async def _handle_weather_forecast(self, arguments: Dict[str, Any]) -> str:
        """Handle weather forecast function call."""
        result = await self.weather_server.get_weather_forecast(
            latitude=arguments['latitude'],
            longitude=arguments['longitude'],
            days=arguments.get('days', 5),
            location_name=arguments.get('location_name')
        )
        return json.dumps(result, indent=2)

    async def _handle_weather_alerts(self, arguments: Dict[str, Any]) -> str:
        """Handle weather alerts function call."""
        result = await self.weather_server.get_weather_alerts(
            latitude=arguments['latitude'],
            longitude=arguments['longitude'],
            radius_km=arguments.get('radius_km', 50),
            location_name=arguments.get('location_name')
        )
        return json.dumps(result, indent=2)

    async def _handle_point_elevation(self, arguments: Dict[str, Any]) -> str:
        """Handle point elevation function call."""
        result = await self.elevation_server.get_point_elevation(
            latitude=arguments['latitude'],
            longitude=arguments['longitude']
        )
        return json.dumps(result, indent=2)

    async def _handle_elevation_profile(self, arguments: Dict[str, Any]) -> str:
        """Handle elevation profile function call."""
        result = await self.elevation_server.get_elevation_profile(
            start_coords=(arguments['start_latitude'], arguments['start_longitude']),
            end_coords=(arguments['end_latitude'], arguments['end_longitude']),
            samples=arguments.get('samples', 20)
        )
        return json.dumps(result, indent=2)

    async def _handle_terrain_analysis(self, arguments: Dict[str, Any]) -> str:
        """Handle terrain analysis function call."""
        result = await self.elevation_server.get_terrain_analysis(
            center_coords=(arguments['center_latitude'], arguments['center_longitude']),
            radius_km=arguments.get('radius_km', 10)
        )
        return json.dumps(result, indent=2)

    async def process_message(self, user_message: str, max_iterations: int = 10) -> str:
        """
        Process a user message using the agent with tool calling.

        Args:
            user_message: The user's query
            max_iterations: Maximum number of tool calling iterations

        Returns:
            Agent's final response
        """
        # Add user message to conversation
        self.conversation_history.append({
            "role": "user",
            "content": user_message
        })

        iteration = 0

        while iteration < max_iterations:
            iteration += 1

            # Call OpenAI API with tools
            response = await self.client.chat.completions.create(
                model="gpt-4-turbo-preview",
                messages=self.conversation_history,
                tools=self.tools,
                tool_choice="auto"
            )

            message = response.choices[0].message

            # Add assistant's response to history
            self.conversation_history.append({
                "role": "assistant",
                "content": message.content,
                "tool_calls": [tc.model_dump() for tc in message.tool_calls] if message.tool_calls else None
            })

            # If no tool calls, we're done
            if not message.tool_calls:
                return message.content or "I couldn't process that request."

            # Execute each tool call
            for tool_call in message.tool_calls:
                function_name = tool_call.function.name
                arguments = json.loads(tool_call.function.arguments)

                print(f"[Tool Call] {function_name} with args: {json.dumps(arguments, indent=2)}")

                try:
                    # Execute the function
                    handler = self.function_map.get(function_name)
                    if handler:
                        result = await handler(arguments)
                    else:
                        result = json.dumps({"error": f"Unknown function: {function_name}"})

                    print(f"[Tool Result] {result[:200]}...")

                except Exception as e:
                    result = json.dumps({"error": str(e)})
                    print(f"[Tool Error] {str(e)}")

                # Add tool result to conversation
                self.conversation_history.append({
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "content": result
                })

        return "Maximum iterations reached. Please try a simpler query."

    async def run_interactive(self):
        """Run an interactive chat session with the agent."""
        print("=" * 60)
        print("Map Services Agent - Interactive Mode")
        print("=" * 60)
        print("\n🌍 Available capabilities (4 Map Servers, 12 Tools):")
        print("\n📍 GeoLocation:")
        print("  - Geocoding: Convert addresses to coordinates")
        print("  - Reverse Geocoding: Convert coordinates to addresses")
        print("  - Place Search: Find nearby points of interest")
        print("\n🚗 Routing:")
        print("  - Route Planning: Get directions between locations")
        print("  - Distance Calculation: Calculate travel distances/times")
        print("  - Reachable Areas: Find areas accessible within time/distance")
        print("\n⛅ Weather:")
        print("  - Current Weather: Get weather conditions at any location")
        print("  - Weather Forecast: Multi-day weather predictions")
        print("  - Weather Alerts: Severe weather warnings")
        print("\n⛰️  Elevation:")
        print("  - Point Elevation: Get elevation at any location")
        print("  - Elevation Profile: Terrain along a route")
        print("  - Terrain Analysis: Slope and terrain characteristics")
        print("\nType 'quit' or 'exit' to end the session.\n")

        while True:
            try:
                user_input = input("\nYou: ").strip()

                if user_input.lower() in ['quit', 'exit', 'q']:
                    print("\nGoodbye!")
                    break

                if not user_input:
                    continue

                print("\nAgent: ", end="", flush=True)
                response = await self.process_message(user_input)
                print(response)

            except KeyboardInterrupt:
                print("\n\nGoodbye!")
                break
            except Exception as e:
                print(f"\nError: {str(e)}")

    async def cleanup(self):
        """Clean up resources."""
        await self.geo_server.close()
        await self.routing_server.close()
        await self.weather_server.close()
        await self.elevation_server.close()
        await self.client.close()


async def main():
    """Main entry point for the agent."""
    agent = MapServicesAgent()

    try:
        await agent.run_interactive()
    finally:
        await agent.cleanup()


if __name__ == "__main__":
    asyncio.run(main())
