"""
Example: Route Planning and Navigation

This script demonstrates usage of the Routing Server:
- Calculating routes between locations
- Computing distance matrices
- Finding reachable areas (isochrones)
"""

import asyncio
import sys
import os

# Add parent directory to path for imports
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from servers import RoutingServer


async def main():
    """Run routing examples."""
    print("=" * 70)
    print("Routing Server - Navigation Examples")
    print("=" * 70)

    server = RoutingServer()

    try:
        # Example 1: Calculate a driving route
        print("\n1. DRIVING ROUTE: San Francisco to Los Angeles")
        print("-" * 70)

        route = await server.calculate_route(
            start_coords=(37.7749, -122.4194),  # San Francisco
            end_coords=(34.0522, -118.2437),    # Los Angeles
            profile='driving-car',
            include_instructions=True
        )

        print(f"   Distance: {route['distance_km']:.2f} km")
        print(f"   Duration: {route['duration_minutes']:.2f} minutes ({route['duration_minutes']/60:.2f} hours)")
        print(f"   Profile: {route['profile']}")

        if 'instructions' in route and len(route['instructions']) > 0:
            print(f"   Turn-by-turn directions: {len(route['instructions'])} steps")
            print(f"   First step: {route['instructions'][0]['instruction']}")
            print(f"   Last step: {route['instructions'][-1]['instruction']}")

        # Example 2: Walking route
        print("\n2. WALKING ROUTE: Short urban walk")
        print("-" * 70)

        walk = await server.calculate_route(
            start_coords=(40.7589, -73.9851),  # Times Square
            end_coords=(40.7614, -73.9776),    # Grand Central
            profile='foot-walking',
            include_instructions=True
        )

        print(f"   Distance: {walk['distance_km']:.2f} km ({walk['distance_km'] * 1000:.0f} meters)")
        print(f"   Walking time: {walk['duration_minutes']:.2f} minutes")

        # Example 3: Cycling route
        print("\n3. CYCLING ROUTE: Bike commute")
        print("-" * 70)

        bike = await server.calculate_route(
            start_coords=(51.5074, -0.1278),  # London (Trafalgar Square)
            end_coords=(51.5155, -0.0922),    # London (Liverpool Street)
            profile='cycling-regular',
            include_instructions=True
        )

        print(f"   Distance: {bike['distance_km']:.2f} km")
        print(f"   Cycling time: {bike['duration_minutes']:.2f} minutes")
        print(f"   Profile: {bike['profile']}")

        # Example 4: Distance matrix for multiple locations
        print("\n4. DISTANCE MATRIX: Finding nearest hospital")
        print("-" * 70)

        # Current location (example)
        current_location = (40.7128, -74.0060)  # New York

        # Hospital locations (example)
        hospitals = [
            (40.7769, -73.9540),  # Hospital 1
            (40.7489, -73.9680),  # Hospital 2
            (40.7061, -74.0087)   # Hospital 3
        ]

        matrix = await server.calculate_distance_matrix(
            origins=[current_location],
            destinations=hospitals,
            profile='driving-car'
        )

        print(f"   From current location to hospitals:")
        for i, (dist, duration) in enumerate(zip(
            matrix['distances_km'][0],
            matrix['durations_minutes'][0]
        ), 1):
            print(f"   Hospital {i}: {dist:.2f} km, {duration:.2f} minutes")

        # Find nearest
        nearest_idx = matrix['distances_km'][0].index(min(matrix['distances_km'][0]))
        print(f"\n   Nearest hospital: Hospital {nearest_idx + 1}")

        # Example 5: Reachable area (time-based)
        print("\n5. REACHABLE AREA: Where can I drive in 15 minutes?")
        print("-" * 70)

        area = await server.get_reachable_area(
            center_coords=(48.8566, 2.3522),  # Paris
            range_minutes=15,
            profile='driving-car',
            range_type='time'
        )

        print(f"   Center: {area['center_coords']}")
        print(f"   Range: {area['range_value']} {area['range_unit']}")
        print(f"   Approximate radius: {area['approximate_radius_km']:.2f} km")
        print(f"   Area type: {area['range_type']}")

        # Example 6: Reachable area (distance-based)
        print("\n6. REACHABLE AREA: Where can I walk within 2 km?")
        print("-" * 70)

        walk_area = await server.get_reachable_area(
            center_coords=(40.7589, -73.9851),  # Times Square
            range_minutes=2,  # 2 km (reusing parameter)
            profile='foot-walking',
            range_type='distance'
        )

        print(f"   Center: {walk_area['center_coords']}")
        print(f"   Range: {walk_area['range_value']} {walk_area['range_unit']}")
        print(f"   Profile: {walk_area['profile']}")

        # Example 7: Compare different transportation modes
        print("\n7. MODE COMPARISON: Same route, different transportation")
        print("-" * 70)

        start = (37.7749, -122.4194)
        end = (37.8044, -122.2712)

        modes = [
            ('driving-car', 'Car'),
            ('cycling-regular', 'Bicycle'),
            ('foot-walking', 'Walking')
        ]

        print(f"   Route: San Francisco to Oakland\n")
        for profile, name in modes:
            route = await server.calculate_route(
                start_coords=start,
                end_coords=end,
                profile=profile,
                include_instructions=False
            )
            print(f"   {name:12s}: {route['distance_km']:6.2f} km in {route['duration_minutes']:7.2f} minutes")

        # Example 8: Straight-line vs route distance
        print("\n8. DISTANCE COMPARISON: Straight-line vs actual route")
        print("-" * 70)

        point1 = (40.7128, -74.0060)  # New York
        point2 = (34.0522, -118.2437)  # Los Angeles

        # Straight-line distance
        straight = RoutingServer.calculate_haversine_distance(
            point1[0], point1[1], point2[0], point2[1]
        )

        # Route distance
        route = await server.calculate_route(
            start_coords=point1,
            end_coords=point2,
            profile='driving-car',
            include_instructions=False
        )

        print(f"   Route: New York to Los Angeles")
        print(f"   Straight-line distance: {straight:.2f} km")
        print(f"   Actual route distance: {route['distance_km']:.2f} km")
        print(f"   Difference: {route['distance_km'] - straight:.2f} km ({((route['distance_km'] / straight - 1) * 100):.1f}% longer)")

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
