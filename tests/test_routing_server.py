"""
Unit tests for Routing Server
"""

import pytest
import asyncio
from servers.routing_server import RoutingServer, ServerParams


@pytest.mark.asyncio
async def test_server_initialization():
    """Test that the server initializes correctly."""
    server = RoutingServer()
    assert server is not None
    assert server.params.name == "RoutingServer"
    await server.close()


@pytest.mark.asyncio
async def test_custom_server_params():
    """Test server initialization with custom parameters."""
    custom_params = ServerParams(
        name="CustomRoutingServer",
        timeout=20
    )
    server = RoutingServer(custom_params)
    assert server.params.name == "CustomRoutingServer"
    assert server.params.timeout == 20
    await server.close()


@pytest.mark.asyncio
async def test_haversine_distance():
    """Test Haversine distance calculation."""
    # Distance between New York and Los Angeles
    # Actual straight-line distance is approximately 3,936 km
    distance = RoutingServer.calculate_haversine_distance(
        40.7128, -74.0060,  # New York
        34.0522, -118.2437  # Los Angeles
    )

    assert 3900 < distance < 4000  # Should be around 3,936 km
    print(f"Distance NY to LA: {distance:.2f} km")


@pytest.mark.asyncio
async def test_calculate_route_driving():
    """Test route calculation for driving."""
    server = RoutingServer()

    try:
        route = await server.calculate_route(
            start_coords=(37.7749, -122.4194),  # San Francisco
            end_coords=(37.8044, -122.2712),    # Oakland
            profile='driving-car',
            include_instructions=True
        )

        assert 'distance_km' in route
        assert 'duration_minutes' in route
        assert 'start_coords' in route
        assert 'end_coords' in route
        assert 'profile' in route
        assert route['profile'] == 'driving-car'

        # Route should be reasonable distance
        assert route['distance_km'] > 0
        assert route['duration_minutes'] > 0

        print(f"Route: {route['distance_km']:.2f} km, {route['duration_minutes']:.2f} minutes")

        if 'instructions' in route:
            assert len(route['instructions']) > 0
            print(f"Instructions: {len(route['instructions'])} steps")

    finally:
        await server.close()


@pytest.mark.asyncio
async def test_calculate_route_walking():
    """Test route calculation for walking."""
    server = RoutingServer()

    try:
        route = await server.calculate_route(
            start_coords=(51.5074, -0.1278),  # London
            end_coords=(51.5007, -0.1246),    # Westminster
            profile='foot-walking'
        )

        assert route['profile'] == 'foot-walking'
        assert route['distance_km'] > 0

        # Walking should take longer than driving for the same distance
        print(f"Walking route: {route['distance_km']:.2f} km, {route['duration_minutes']:.2f} minutes")

    finally:
        await server.close()


@pytest.mark.asyncio
async def test_calculate_route_cycling():
    """Test route calculation for cycling."""
    server = RoutingServer()

    try:
        route = await server.calculate_route(
            start_coords=(48.8566, 2.3522),  # Paris center
            end_coords=(48.8584, 2.2945),    # Eiffel Tower
            profile='cycling-regular'
        )

        assert route['profile'] == 'cycling-regular'
        assert route['distance_km'] > 0
        assert route['duration_minutes'] > 0

        print(f"Cycling route: {route['distance_km']:.2f} km, {route['duration_minutes']:.2f} minutes")

    finally:
        await server.close()


@pytest.mark.asyncio
async def test_invalid_profile():
    """Test that invalid profile raises error."""
    server = RoutingServer()

    try:
        with pytest.raises(ValueError):
            await server.calculate_route(
                start_coords=(0, 0),
                end_coords=(1, 1),
                profile='flying-plane'  # Invalid profile
            )
    finally:
        await server.close()


@pytest.mark.asyncio
async def test_distance_matrix():
    """Test distance matrix calculation."""
    server = RoutingServer()

    try:
        origins = [
            (40.7128, -74.0060),  # New York
            (34.0522, -118.2437)  # Los Angeles
        ]
        destinations = [
            (41.8781, -87.6298),  # Chicago
            (29.7604, -95.3698)   # Houston
        ]

        matrix = await server.calculate_distance_matrix(
            origins=origins,
            destinations=destinations,
            profile='driving-car'
        )

        assert 'origins' in matrix
        assert 'destinations' in matrix
        assert 'distances_km' in matrix
        assert 'durations_minutes' in matrix
        assert 'profile' in matrix

        # Check dimensions
        assert len(matrix['distances_km']) == 2  # 2 origins
        assert len(matrix['distances_km'][0]) == 2  # 2 destinations
        assert len(matrix['durations_minutes']) == 2
        assert len(matrix['durations_minutes'][0]) == 2

        # All distances should be positive
        for row in matrix['distances_km']:
            for dist in row:
                assert dist > 0

        print(f"Distance matrix calculated:")
        print(f"  NY to Chicago: {matrix['distances_km'][0][0]:.2f} km")
        print(f"  NY to Houston: {matrix['distances_km'][0][1]:.2f} km")
        print(f"  LA to Chicago: {matrix['distances_km'][1][0]:.2f} km")
        print(f"  LA to Houston: {matrix['distances_km'][1][1]:.2f} km")

    finally:
        await server.close()


@pytest.mark.asyncio
async def test_reachable_area_time():
    """Test reachable area calculation (time-based)."""
    server = RoutingServer()

    try:
        area = await server.get_reachable_area(
            center_coords=(40.7128, -74.0060),  # New York
            range_minutes=30,  # 30 minutes
            profile='driving-car',
            range_type='time'
        )

        assert 'center_coords' in area
        assert 'range_value' in area
        assert 'range_unit' in area
        assert 'range_type' in area
        assert 'profile' in area
        assert 'approximate_radius_km' in area
        assert 'geometry' in area

        assert area['range_type'] == 'time'
        assert area['range_unit'] == 'minutes'
        assert area['range_value'] == 30

        # Geometry should be a polygon
        assert area['geometry']['type'] == 'Polygon'
        assert len(area['geometry']['coordinates']) > 0

        print(f"Reachable area (30 min drive): ~{area['approximate_radius_km']:.2f} km radius")

    finally:
        await server.close()


@pytest.mark.asyncio
async def test_reachable_area_distance():
    """Test reachable area calculation (distance-based)."""
    server = RoutingServer()

    try:
        area = await server.get_reachable_area(
            center_coords=(51.5074, -0.1278),  # London
            range_minutes=10,  # 10 km (parameter name is reused)
            profile='foot-walking',
            range_type='distance'
        )

        assert area['range_type'] == 'distance'
        assert area['range_unit'] == 'kilometers'
        assert area['approximate_radius_km'] == 10

        print(f"Reachable area (10 km walk): {area['approximate_radius_km']:.2f} km radius")

    finally:
        await server.close()


@pytest.mark.asyncio
async def test_tool_definitions():
    """Test that tool definitions are properly formatted."""
    server = RoutingServer()

    tools = server.get_tool_definitions()

    assert len(tools) == 3  # Should have 3 tools

    # Check each tool has required fields
    for tool in tools:
        assert 'type' in tool
        assert tool['type'] == 'function'
        assert 'function' in tool

        func = tool['function']
        assert 'name' in func
        assert 'description' in func
        assert 'parameters' in func

    # Verify specific tool names
    tool_names = [t['function']['name'] for t in tools]
    assert 'calculate_route' in tool_names
    assert 'calculate_travel_distance' in tool_names
    assert 'find_reachable_area' in tool_names

    await server.close()


@pytest.mark.asyncio
async def test_multiple_profiles():
    """Test that all supported profiles work."""
    server = RoutingServer()

    profiles_to_test = [
        'driving-car',
        'foot-walking',
        'cycling-regular'
    ]

    try:
        for profile in profiles_to_test:
            route = await server.calculate_route(
                start_coords=(0, 0),
                end_coords=(0.1, 0.1),
                profile=profile,
                include_instructions=False
            )

            assert route['profile'] == profile
            assert route['distance_km'] > 0

            print(f"{profile}: {route['distance_km']:.2f} km in {route['duration_minutes']:.2f} min")

    finally:
        await server.close()


if __name__ == "__main__":
    # Run tests
    pytest.main([__file__, "-v", "-s"])
