"""
Example: Basic Geocoding Operations

This script demonstrates basic usage of the GeoLocation Server:
- Geocoding addresses to coordinates
- Reverse geocoding coordinates to addresses
- Searching for nearby places
"""

import asyncio
import sys
import os

# Add parent directory to path for imports
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from servers import GeoLocationServer


async def main():
    """Run geocoding examples."""
    print("=" * 70)
    print("GeoLocation Server - Basic Examples")
    print("=" * 70)

    server = GeoLocationServer()

    try:
        # Example 1: Geocode a famous landmark
        print("\n1. GEOCODING: Finding the Statue of Liberty")
        print("-" * 70)

        results = await server.geocode("Statue of Liberty, New York", limit=1)

        if results:
            location = results[0]
            print(f"   Address: {location['display_name']}")
            print(f"   Coordinates: ({location['latitude']}, {location['longitude']})")
            print(f"   Place ID: {location['place_id']}")

        # Example 2: Reverse geocode coordinates
        print("\n2. REVERSE GEOCODING: What's at these coordinates?")
        print("-" * 70)

        # Coordinates for the White House
        result = await server.reverse_geocode(
            latitude=38.8977,
            longitude=-77.0365
        )

        print(f"   Location: {result['display_name']}")
        if 'address' in result:
            addr = result['address']
            print(f"   City: {addr.get('city', 'N/A')}")
            print(f"   State: {addr.get('state', 'N/A')}")
            print(f"   Country: {addr.get('country', 'N/A')}")

        # Example 3: Search for nearby places
        print("\n3. PLACE SEARCH: Finding coffee shops in Seattle")
        print("-" * 70)

        # Seattle coordinates
        seattle_lat, seattle_lon = 47.6062, -122.3321

        places = await server.search_places(
            query="coffee",
            latitude=seattle_lat,
            longitude=seattle_lon,
            radius=2,  # 2 km radius
            limit=5
        )

        print(f"   Found {len(places)} coffee-related places:")
        for i, place in enumerate(places[:5], 1):
            print(f"   {i}. {place['name']}")
            print(f"      Category: {place['category']} / {place['type']}")
            print(f"      Distance from center: ~{place.get('importance', 'N/A')}")

        # Example 4: Geocode with country filter
        print("\n4. FILTERED GEOCODING: Finding 'Cambridge' in different countries")
        print("-" * 70)

        for country, code in [("USA", "us"), ("UK", "gb")]:
            results = await server.geocode(
                "Cambridge",
                limit=1,
                country_codes=[code]
            )

            if results:
                loc = results[0]
                print(f"   {country}: {loc['display_name']}")
                print(f"            ({loc['latitude']}, {loc['longitude']})")

        # Example 5: Multiple address geocoding
        print("\n5. BATCH GEOCODING: Multiple famous locations")
        print("-" * 70)

        locations = [
            "Big Ben, London",
            "Colosseum, Rome",
            "Sydney Opera House"
        ]

        for address in locations:
            results = await server.geocode(address, limit=1)
            if results:
                loc = results[0]
                print(f"   {address:30s} -> ({loc['latitude']:8.4f}, {loc['longitude']:9.4f})")

        print("\n" + "=" * 70)
        print("Examples completed successfully!")
        print("=" * 70)

    except Exception as e:
        print(f"\nError: {str(e)}")
        import traceback
        traceback.print_exc()

    finally:
        await server.close()


if __name__ == "__main__":
    asyncio.run(main())
