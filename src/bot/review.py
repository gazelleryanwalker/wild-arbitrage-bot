import sqlite3
import os
from src.config import config

async def review_matches():
    # Use absolute path for the DB to avoid relative path issues during -m bot execution
    base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    db_path = os.path.join(base_dir, 'data', 'match_db.sqlite')

    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()

        # Fetch unverified matches
        cursor.execute("SELECT id, kalshi_market_id, poly_market_id, similarity_score, match_method FROM matched_pairs WHERE verified = 0")
        rows = cursor.fetchall()

        if not rows:
            print("No unverified matches found in the database.")
            return

        print(f"\n--- Unverified Market Matches ({len(rows)}) ---")
        print(f"{'ID':<5} | {'Kalshi ID':<20} | {'Poly ID':<20} | {'Score':<6} | {'Method':<10}")
        print("-" * 65)

        for row in rows:
            mid, kid, pid, score, method = row
            print(f"{mid:<5} | {kid:<20} | {pid:<20} | {score:<6.2f} | {method:<10}")

        print("\nTo verify a match, manually update the database:")
        print("UPDATE matched_pairs SET verified = 1 WHERE id = <ID>;")
        conn.close()
    except Exception as e:
        print(f"Error reviewing matches: {e}")
