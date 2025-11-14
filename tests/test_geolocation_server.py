"""
Unit tests for GeoLocation Server
"""

import pytest
import asyncio
from servers.geolocation_server import GeoLocationServer, ServerParams


@pytest.mark.asyncio
async def test_server_initialization():
    """Test that the server initializes correctly."""
    server = GeoLocationServer()
    assert server is not None
    assert server.params.name == "GeoLocationServer"
    await server.close()


@pytest.mark.asyncio
async def test_custom_server_params():
    """Test server initialization with custom parameters."""
    custom_params = ServerParams(
        name="CustomGeoServer",
        timeout=20,
        rate_limit_delay=2.0
    )
    server = GeoLocationServer(custom_params)
    assert server.params.name == "CustomGeoServer"
    assert server.params.timeout == 20
    await server.close()


@pytest.mark.asyncio
async def test_geocode_address():
    """Test geocoding a well-known address."""
    server = GeoLocationServer()

    try:
        results = await server.geocode("Eiffel Tower, Paris", limit=1)

        assert len(results) > 0
        result = results[0]

        # Check structure
        assert 'latitude' in result
        assert 'longitude' in result
        assert 'display_name' in result
        assert 'address' in result

        # Verify it's roughly in Paris
        assert 48.0 < result['latitude'] < 49.0  # Paris latitude range
        assert 2.0 < result['longitude'] < 3.0   # Paris longitude range

        print(f"Geocoded 'Eiffel Tower, Paris' to: {result['latitude']}, {result['longitude']}")

    finally:
        await server.close()


@pytest.mark.asyncio
async def test_geocode_with_country_filter():
    """Test geocoding with country code filter."""
    server = GeoLocationServer()

    try:
        results = await server.geocode(
            "Springfield",
            limit=5,
            country_codes=['us']
        )

        assert len(results) > 0

        # All results should have address info
        for result in results:
            assert 'address' in result

        print(f"Found {len(results)} Springfields in the US")

    finally:
        await server.close()


@pytest.mark.asyncio
async def test_reverse_geocode():
    """Test reverse geocoding coordinates."""
    server = GeoLocationServer()

    try:
        # Coordinates for Times Square, New York
        result = await server.reverse_geocode(
            latitude=40.758896,
            longitude=-73.985130
        )

        assert 'display_name' in result
        assert 'address' in result
        assert 'latitude' in result
        assert 'longitude' in result

        # Should be in New York
        address = result['address']
        print(f"Reverse geocoded to: {result['display_name']}")

    finally:
        await server.close()


@pytest.mark.asyncio
async def test_search_places():
    """Test searching for places."""
    server = GeoLocationServer()

    try:
        # Search for universities in Boston area
        results = await server.search_places(
            query="university",
            latitude=42.3601,
            longitude=-71.0589,
            limit=5
        )

        assert len(results) > 0

        for result in results:
            assert 'name' in result
            assert 'latitude' in result
            assert 'longitude' in result
            assert 'type' in result
            assert 'category' in result

        print(f"Found {len(results)} universities near Boston")
        if results:
            print(f"First result: {results[0]['name']}")

    finally:
        await server.close()


@pytest.mark.asyncio
async def test_search_places_global():
    """Test searching for places globally (no location specified)."""
    server = GeoLocationServer()

    try:
        results = await server.search_places(
            query="Louvre Museum",
            limit=3
        )

        assert len(results) > 0

        result = results[0]
        # Should find the Louvre in Paris
        assert 48.0 < result['latitude'] < 49.0

        print(f"Found: {result['name']}")

    finally:
        await server.close()


@pytest.mark.asyncio
async def test_tool_definitions():
    """Test that tool definitions are properly formatted."""
    server = GeoLocationServer()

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

        # Verify parameters structure
        params = func['parameters']
        assert 'type' in params
        assert params['type'] == 'object'
        assert 'properties' in params
        assert 'required' in params

    # Verify specific tool names
    tool_names = [t['function']['name'] for t in tools]
    assert 'geocode_address' in tool_names
    assert 'reverse_geocode_coordinates' in tool_names
    assert 'search_nearby_places' in tool_names

    await server.close()


@pytest.mark.asyncio
async def test_rate_limiting():
    """Test that rate limiting is enforced."""
    import time

    server = GeoLocationServer()

    try:
        start_time = time.time()

        # Make 3 consecutive requests
        await server.geocode("London", limit=1)
        await server.geocode("Paris", limit=1)
        await server.geocode("Berlin", limit=1)

        elapsed = time.time() - start_time

        # Should take at least 2 seconds (2 delays between 3 requests)
        assert elapsed >= 2.0

        print(f"3 requests took {elapsed:.2f} seconds (rate limiting working)")

    finally:
        await server.close()


if __name__ == "__main__":
    # Run tests
    pytest.main([__file__, "-v", "-s"])
