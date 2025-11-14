"""
Example: Agent Integration Demo

This script demonstrates the integrated agent using both GeoLocation and Routing servers
to handle complex multi-step queries.
"""

import asyncio
import sys
import os

# Add parent directory to path for imports
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from agent import MapServicesAgent


async def demo_queries():
    """Run a series of demo queries to showcase agent capabilities."""

    print("=" * 70)
    print("Map Services Agent - Integration Demo")
    print("=" * 70)
    print("\nThis demo shows the agent handling various map-related queries")
    print("by automatically routing to the appropriate map servers.\n")

    agent = MapServicesAgent()

    try:
        # Demo Query 1
        print("\n" + "=" * 70)
        print("QUERY 1: Simple Geocoding")
        print("=" * 70)
        print("User: Where is the Empire State Building?\n")

        response = await agent.process_message(
            "Where is the Empire State Building? Give me its coordinates."
        )
        print(f"Agent: {response}\n")

        # Demo Query 2
        print("\n" + "=" * 70)
        print("QUERY 2: Route Planning")
        print("=" * 70)
        print("User: How do I get from the Eiffel Tower to the Louvre?\n")

        response = await agent.process_message(
            "I'm at the Eiffel Tower in Paris (48.8584, 2.2945) and want to walk to the Louvre Museum (48.8606, 2.3376). "
            "How long will it take and what's the distance?"
        )
        print(f"Agent: {response}\n")

        # Demo Query 3
        print("\n" + "=" * 70)
        print("QUERY 3: Place Search")
        print("=" * 70)
        print("User: Find me some museums near the British Museum in London\n")

        response = await agent.process_message(
            "I'm at the British Museum in London (51.5194, -0.1270). "
            "Can you find other museums within 2 km of here?"
        )
        print(f"Agent: {response}\n")

        # Demo Query 4
        print("\n" + "=" * 70)
        print("QUERY 4: Multi-step Planning")
        print("=" * 70)
        print("User: Complex travel planning question\n")

        response = await agent.process_message(
            "I'm planning a trip. First, find the coordinates of Times Square in New York. "
            "Then, calculate how far I can drive from there in 30 minutes."
        )
        print(f"Agent: {response}\n")

        # Demo Query 5
        print("\n" + "=" * 70)
        print("QUERY 5: Reverse Geocoding")
        print("=" * 70)
        print("User: What's at these coordinates?\n")

        response = await agent.process_message(
            "What location is at coordinates 34.1341, -118.3215? "
            "And what's nearby?"
        )
        print(f"Agent: {response}\n")

        print("\n" + "=" * 70)
        print("Demo completed!")
        print("=" * 70)
        print("\nThe agent successfully demonstrated:")
        print("  ✓ Geocoding addresses to coordinates")
        print("  ✓ Calculating routes and travel times")
        print("  ✓ Searching for nearby places")
        print("  ✓ Multi-step query handling")
        print("  ✓ Reverse geocoding")
        print("\nTo try it yourself, run: python agent.py")
        print("=" * 70)

    except Exception as e:
        print(f"\nError: {str(e)}")
        import traceback
        traceback.print_exc()

    finally:
        await agent.cleanup()


async def main():
    """Main entry point."""
    print("\nNOTE: This demo requires an OpenAI API key.")
    print("Make sure you have set OPENAI_API_KEY in your .env file.\n")

    # Check if API key is available
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        print("ERROR: OPENAI_API_KEY not found in environment variables.")
        print("\nPlease:")
        print("  1. Copy .env.example to .env")
        print("  2. Add your OpenAI API key to the .env file")
        print("  3. Run this script again\n")
        return

    await demo_queries()


if __name__ == "__main__":
    asyncio.run(main())
