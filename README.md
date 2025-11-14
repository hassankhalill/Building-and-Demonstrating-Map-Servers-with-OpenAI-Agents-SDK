# Map Services Agent with MCP Protocol

**Student:** Hassan Khalil
**Student ID:** 202300935
**Course:** EECE 503P - Assignment 5

A comprehensive implementation of map servers using the Model Context Protocol (MCP) and OpenAI Agents SDK. This project demonstrates building intelligent agents that can handle geocoding, routing, and location-based queries through standardized tool interfaces.

## 📋 Table of Contents

- [Overview](#overview)
- [Features](#features)
- [Architecture](#architecture)
- [Installation](#installation)
- [Quick Start](#quick-start)
- [Usage Examples](#usage-examples)
- [API Documentation](#api-documentation)
- [Testing](#testing)
- [Project Structure](#project-structure)
- [Contributing](#contributing)

## 🌟 Overview

This project implements two custom map servers following MCP conventions:

1. **GeoLocation Server**: Provides geocoding, reverse geocoding, and place search functionality
2. **Routing Server**: Provides route planning, distance calculation, and reachable area analysis

Both servers are integrated into an intelligent agent that can understand natural language queries and automatically route them to the appropriate services.

## ✨ Features

### GeoLocation Server
- **Geocoding**: Convert addresses and place names to coordinates
- **Reverse Geocoding**: Convert coordinates to human-readable addresses
- **Place Search**: Find points of interest, businesses, and landmarks
- **Country Filtering**: Restrict searches to specific countries
- **Proximity Search**: Find places within a radius of a location

### Routing Server
- **Route Planning**: Calculate routes with turn-by-turn directions
- **Multiple Transportation Modes**: Support for car, bicycle, walking, wheelchair, and more
- **Distance Matrix**: Calculate distances between multiple origin-destination pairs
- **Isochrone Maps**: Find areas reachable within time or distance limits
- **Haversine Distance**: Accurate straight-line distance calculations

### Agent Integration
- **Natural Language Processing**: Understand complex, multi-step queries
- **Automatic Tool Routing**: Select appropriate map services based on query intent
- **Conversational Interface**: Interactive chat-based interaction
- **Multi-step Reasoning**: Handle queries requiring multiple tool calls

## 🏗️ Architecture

The project follows the Model Context Protocol (MCP) pattern:

```
┌─────────────────────────────────────────────────────────────┐
│                    User Query (Natural Language)             │
└─────────────────────┬───────────────────────────────────────┘
                      │
                      ▼
┌─────────────────────────────────────────────────────────────┐
│              Map Services Agent (OpenAI GPT-4)               │
│  - Understands intent                                        │
│  - Routes to appropriate tools                               │
│  - Synthesizes responses                                     │
└──────────┬─────────────────────────────────┬────────────────┘
           │                                 │
           ▼                                 ▼
┌──────────────────────┐          ┌──────────────────────┐
│  GeoLocation Server  │          │   Routing Server     │
│  ==================  │          │  ==================  │
│  - Geocoding         │          │  - Route Planning    │
│  - Reverse Geocoding │          │  - Distance Matrix   │
│  - Place Search      │          │  - Isochrones        │
└──────────┬───────────┘          └──────────┬───────────┘
           │                                 │
           ▼                                 ▼
┌──────────────────────────────────────────────────────────────┐
│                External APIs (Nominatim, OSM)                 │
└──────────────────────────────────────────────────────────────┘
```

### MCP Protocol Implementation

Each server follows MCP conventions:
- **ServerParams**: Configuration and connection parameters
- **Tool Definitions**: Standardized function descriptions for agent discovery
- **Async Operations**: Non-blocking I/O for efficient processing
- **Rate Limiting**: Respectful API usage with configurable delays
- **Error Handling**: Graceful fallbacks and informative error messages

## 📦 Installation

### Prerequisites

- Python 3.9 or higher
- OpenAI API key
- Internet connection for map services

### Step-by-Step Setup

1. **Clone or download the project:**
   ```bash
   cd "..."
   ```

2. **Create a virtual environment (recommended):**
   ```bash
   python -m venv venv

   # On Windows:
   venv\Scripts\activate

   # On macOS/Linux:
   source venv/bin/activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment variables:**
   ```bash
   # Copy the example environment file
   cp .env.example .env

   # Edit .env and add your OpenAI API key
   # OPENAI_API_KEY=sk-your-key-here
   ```

## 🚀 Quick Start

### Interactive Agent Mode

Run the agent in interactive mode to chat with it:

```bash
python agent.py
```

Example interaction:
```
You: Where is the Eiffel Tower?
Agent: The Eiffel Tower is located at coordinates 48.8584°N, 2.2945°E in Paris, France.

You: How long would it take to walk from there to the Louvre?
Agent: The walking distance from the Eiffel Tower to the Louvre Museum is approximately
3.2 km, which would take about 38 minutes on foot.
```

### Running Examples

#### Geocoding Examples
```bash
python examples/basic_geocoding.py
```

This demonstrates:
- Finding coordinates for famous landmarks
- Reverse geocoding coordinates
- Searching for nearby places
- Country-specific filtering

#### Routing Examples
```bash
python examples/route_planning.py
```

This demonstrates:
- Calculating routes between locations
- Different transportation modes
- Distance matrices
- Reachable area analysis (isochrones)

#### Agent Demo
```bash
python examples/agent_demo.py
```

This shows the agent handling complex multi-step queries.

## 📖 Usage Examples

### Using GeoLocation Server Directly

```python
import asyncio
from servers import GeoLocationServer

async def main():
    server = GeoLocationServer()

    # Geocode an address
    results = await server.geocode("Times Square, New York")
    print(f"Coordinates: {results[0]['latitude']}, {results[0]['longitude']}")

    # Reverse geocode
    location = await server.reverse_geocode(40.7589, -73.9851)
    print(f"Address: {location['display_name']}")

    # Search for places
    places = await server.search_places(
        query="restaurants",
        latitude=40.7589,
        longitude=-73.9851,
        limit=5
    )

    await server.close()

asyncio.run(main())
```

### Using Routing Server Directly

```python
import asyncio
from servers import RoutingServer

async def main():
    server = RoutingServer()

    # Calculate a route
    route = await server.calculate_route(
        start_coords=(40.7589, -73.9851),  # Times Square
        end_coords=(40.7614, -73.9776),     # Grand Central
        profile='foot-walking',
        include_instructions=True
    )

    print(f"Distance: {route['distance_km']} km")
    print(f"Duration: {route['duration_minutes']} minutes")

    # Calculate distance matrix
    matrix = await server.calculate_distance_matrix(
        origins=[(40.7589, -73.9851)],
        destinations=[(40.7614, -73.9776), (40.7484, -73.9857)],
        profile='driving-car'
    )

    await server.close()

asyncio.run(main())
```

### Using the Integrated Agent

```python
import asyncio
from agent import MapServicesAgent

async def main():
    agent = MapServicesAgent()

    # Ask natural language questions
    response = await agent.process_message(
        "Find the coordinates of Central Park in New York, then tell me "
        "how far I can walk from there in 20 minutes."
    )

    print(response)

    await agent.cleanup()

asyncio.run(main())
```

## 📚 API Documentation

### GeoLocation Server

#### `geocode(address, limit=1, country_codes=None)`
Convert an address to coordinates.

**Parameters:**
- `address` (str): Address or place name to geocode
- `limit` (int): Maximum number of results (default: 1)
- `country_codes` (list): Optional ISO country codes to filter results

**Returns:** List of location dictionaries with coordinates and metadata

#### `reverse_geocode(latitude, longitude, zoom=18)`
Convert coordinates to an address.

**Parameters:**
- `latitude` (float): Latitude coordinate
- `longitude` (float): Longitude coordinate
- `zoom` (int): Detail level (0-18, where 18 is building level)

**Returns:** Dictionary with address information

#### `search_places(query, latitude=None, longitude=None, radius=None, limit=10)`
Search for places or points of interest.

**Parameters:**
- `query` (str): Search query (e.g., "restaurants", "museums")
- `latitude` (float): Optional center latitude for proximity search
- `longitude` (float): Optional center longitude
- `radius` (float): Optional search radius in kilometers
- `limit` (int): Maximum results (default: 10)

**Returns:** List of matching places with details

### Routing Server

#### `calculate_route(start_coords, end_coords, profile='driving-car', include_geometry=True, include_instructions=True)`
Calculate a route between two points.

**Parameters:**
- `start_coords` (tuple): Starting point (latitude, longitude)
- `end_coords` (tuple): Destination point (latitude, longitude)
- `profile` (str): Transportation mode (see profiles below)
- `include_geometry` (bool): Include route geometry
- `include_instructions` (bool): Include turn-by-turn directions

**Returns:** Dictionary with route information, distance, duration, and optional directions

**Available Profiles:**
- `driving-car`: Standard car
- `driving-hgv`: Heavy goods vehicle
- `cycling-regular`: Regular bicycle
- `cycling-road`: Road bike
- `cycling-mountain`: Mountain bike
- `foot-walking`: Walking
- `foot-hiking`: Hiking
- `wheelchair`: Wheelchair accessible

#### `calculate_distance_matrix(origins, destinations, profile='driving-car')`
Calculate distances between multiple points.

**Parameters:**
- `origins` (list): List of origin coordinates
- `destinations` (list): List of destination coordinates
- `profile` (str): Transportation mode

**Returns:** Dictionary with distance and duration matrices

#### `get_reachable_area(center_coords, range_minutes, profile='driving-car', range_type='time')`
Find areas reachable within time or distance limit.

**Parameters:**
- `center_coords` (tuple): Starting point (latitude, longitude)
- `range_minutes` (float): Time in minutes or distance in km
- `profile` (str): Transportation mode
- `range_type` (str): 'time' or 'distance'

**Returns:** Dictionary with reachable area geometry and metadata

## 🧪 Testing

### Run All Tests

```bash
pytest tests/ -v
```

### Run Specific Test Suite

```bash
# Test GeoLocation Server
pytest tests/test_geolocation_server.py -v

# Test Routing Server
pytest tests/test_routing_server.py -v
```

### Run Tests with Coverage

```bash
pytest tests/ --cov=servers --cov-report=html
```

### Test Output

The test suite includes:
- Unit tests for each server operation
- Integration tests for tool definitions
- Rate limiting verification
- Error handling tests
- Profile and parameter validation

## 📁 Project Structure

```
Assignment5/
├── README.md                   # This file
├── SUMMARY.md                  # MCP and map servers summary (Part 1)
├── REFLECTION.md              # Lessons learned and reflections
├── Instructions.md            # Assignment instructions
├── requirements.txt           # Python dependencies
├── .env.example              # Environment variables template
├── agent.py                  # Main agent integration
├── servers/
│   ├── __init__.py
│   ├── geolocation_server.py # GeoLocation Server implementation
│   └── routing_server.py     # Routing Server implementation
├── tests/
│   ├── __init__.py
│   ├── test_geolocation_server.py  # GeoLocation tests
│   └── test_routing_server.py      # Routing tests
└── examples/
    ├── basic_geocoding.py    # Geocoding examples
    ├── route_planning.py     # Routing examples
    └── agent_demo.py         # Agent demonstration
```

## 🎯 Key Concepts Demonstrated

### Model Context Protocol (MCP)
- **Standardized Tool Interface**: All servers expose tools using OpenAI's function calling format
- **Dynamic Discovery**: Agent automatically discovers available tools and their capabilities
- **Separation of Concerns**: Clear separation between data sources (servers) and intelligence (agent)
- **Composability**: Multiple servers work together seamlessly

### Best Practices
- **Async/Await**: Non-blocking I/O throughout the codebase
- **Rate Limiting**: Respectful API usage with configurable delays
- **Error Handling**: Graceful fallbacks and informative error messages
- **Type Hints**: Clear type annotations for better code quality
- **Documentation**: Comprehensive docstrings and examples
- **Testing**: Thorough test coverage for all functionality

## 🔧 Configuration

### Server Configuration

Customize server behavior using `ServerParams`:

```python
from servers.geolocation_server import GeoLocationServer, ServerParams

params = ServerParams(
    name="CustomGeoServer",
    base_url="https://nominatim.openstreetmap.org",
    user_agent="MyApp/1.0",
    timeout=20,
    rate_limit_delay=2.0
)

server = GeoLocationServer(params)
```

### Agent Configuration

The agent can be configured with custom model parameters:

```python
from agent import MapServicesAgent

agent = MapServicesAgent(api_key="your-key")
```
