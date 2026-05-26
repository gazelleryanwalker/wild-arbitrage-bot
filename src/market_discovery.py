import asyncio
import logging
from typing import List, Tuple, Dict, Optional
from rapidfuzz import fuzz, distance
from src.kalshi_client import KalshiClient
from src.polymarket_client import PolymarketClient
from src.database import DatabaseManager
from src.config import config
import os

class MarketDiscovery:
    def __init__(self):
        self.kalshi = KalshiClient()
        self.poly = PolymarketClient()
        self.db = DatabaseManager(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'data', 'match_db.sqlite'))

    async def fetch_all_kalshi_markets(self) -> List[Dict]:
        markets = []
        cursor = None
        while True:
            params = {"status": "open", "limit": 200}
            if cursor:
                params["cursor"] = cursor
            
            data = await self.kalshi.request("GET", "/trade-api/v2/markets", params=params)
            if not data or 'markets' not in data:
                break
            
            markets.extend(data['markets'])
            cursor = data.get('cursor')
            if not cursor:
                break
        return markets

    async def fetch_all_poly_markets(self) -> List[Dict]:
        # Polymarket pagination logic
        markets = []
        # Simplified fetch for foundation of Phase 2
        data = await self.poly.request("GET", "/markets", params={"active": "true", "closed": "false"})
        if data and isinstance(data, list):
            markets = data
        elif data and 'markets' in data:
            markets = data['markets']
        return markets

    def normalize_title(self, title: str) -> str:
        return title.lower().strip().replace(" ", "").replace("-", "").replace("_", "")

    def calculate_jaccard(self, str1: str, str2: str) -> float:
        s1 = set(str1.lower().split())
        s2 = set(str2.lower().split())
        if not s1 or not s2:
            return 0.0
        return len(s1 & s2) / len(s1 | s2)

    async def match_events(self):
        print("Fetching markets from both exchanges...")
        kalshi_markets = await self.fetch_all_kalshi_markets()
        poly_markets = await self.fetch_all_poly_markets()

        print(f"Found {len(kalshi_markets)} Kalshi markets and {len(poly_markets)} Polymarket markets.")

        matches = []
        for k_m in kalshi_markets:
            k_title = k_m.get('title', '')
            k_id = k_m.get('ticker', k_m.get('id'))

            for p_m in poly_markets:
                p_title = p_m.get('question', p_m.get('title', ''))
                p_id = p_m.get('condition_id', p_m.get('id'))

                # Pass 1: Exact Normalized Match
                if self.normalize_title(k_title) == self.normalize_title(p_title):
                    score = 1.0
                    method = "exact"
                else:
                    # Pass 2: Jaccard Similarity
                    score = self.calculate_jaccard(k_title, p_title)
                    method = "jaccard" if score >= 0.72 else "none"
                    
                    # Alternative: Partial Ratio for short titles
                    if method == "none":
                        ratio = fuzz.partial_ratio(k_title.lower(), p_title.lower()) / 100.0
                        if ratio >= 0.85:
                            score = ratio
                            method = "fuzz"

                if method != "none":
                    matches.append((k_id, p_id, score, method))

        # Persist matches to SQLite
        import sqlite3
        conn = sqlite3.connect(self.db.db_path)
        cursor = conn.cursor()
        for m in matches:
            cursor.execute(
                "INSERT INTO matched_pairs (kalshi_market_id, poly_market_id, similarity_score, match_method) VALUES (?, ?, ?, ?)",
                m
            )
        conn.commit()
        conn.close()
        print(f"Saved {len(matches)} potential matches to database.")
        return matches
