import sys
import os
import asyncio

# Add the project root to sys.path so we can import from src
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(project_root)

try:
    from src.config import config
    from src.database import init_db
    from src.market_discovery import MarketDiscovery
    from src.detector_loop import DetectorLoop
except ImportError as e:
    print(f"Import Error: {e}")
    sys.exit(1)

async def run_market_discovery():
    print("--- Running Market Discovery and Matching ---")
    discovery = MarketDiscovery()
    try:
        matches = await discovery.match_events()
        print(f"Successfully processed {len(matches)} potential matches.")
    except Exception as e:
        print(f"Discovery Error: {e}")

async def run_bot():
    print("--- Starting Arbitrage Detection Service ---")
    loop = DetectorLoop()
    try:
        await loop.run()
    except KeyboardInterrupt:
        print("Stopping bot...")
    except Exception as e:
        print(f"Bot Runtime Error: {e}")

def main():
    print(f"--- Starting Arbitrage Bot ({config.ENV}) ---")
    
    # Use absolute paths based on project root
    db_path = os.path.join(project_root, 'data', 'match_db.sqlite')
    migrations_dir = os.path.join(project_root, 'data', 'migrations')

    try:
        print(f"Initializing database at {db_path}...")
        init_db(db_path, migrations_dir)
        print("Database initialized successfully.")
        
        if len(sys.argv) > 1:
            cmd = sys.argv[1]
            if cmd == 'discover':
                asyncio.run(run_market_discovery())
                return
            elif cmd == 'run':
                asyncio.run(run_bot())
                return

        print("Configuration loaded and validated.")
        print("--- System Ready ---")
        print("Usage: python src/main.py [discover | run]")
    except Exception as e:
        print(f"FATAL ERROR: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
