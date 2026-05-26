import asyncio
import logging
import sqlite3
import os
from src.config import config
from src.kalshi_ws import KalshiWSClient
from src.poly_ws import PolyWSClient
from src.arb_detector import ArbDetector
from src.execution_engine import ExecutionEngine
from src.telegram_notifier import TelegramNotifier

class RealTimeArbEngine:
    def __init__(self):
        self.notifier = TelegramNotifier()
        self.executor = ExecutionEngine()
        self.detector = ArbDetector(min_profit_percent=5.0)
        self.db_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'data', 'match_db.sqlite')
        
        # Initialize WS clients with this engine's update method as callback
        self.kalshi_ws = KalshiWSClient(detector_callback=self.on_book_update)
        self.poly_ws = PolyWSClient(detector_callback=self.on_book_update)

    async def on_book_update(self, market_id: str, book: dict):
        """Callback triggered by either WS client when a book is updated."""
        # 1. Identify if this market is part of a verified matched pair
        pair = self._get_matched_pair(market_id)
        if not pair:
            return

        k_id, p_id = pair
        
        # 2. Fetch current books for both sides
        # Note: we prioritize the book that just updated, and get the latest from the other
        k_book = self.kalshi_ws.books.get(k_id)
        p_book = self.poly_ws.books.get(p_id)

        if not k_book or not p_book:
            return

        # 3. Normalize prices for the detector
        # Assume best ask (lowest price for potential buy)
        prices_k = {
            'yes_ask': min(k_book['yes'].keys()) if k_book['yes'] else 1.0,
            'no_ask': min(k_book['no'].keys()) if k_book['no'] else 1.0
        }
        prices_p = {
            'yes_ask': min(p_book['yes'].keys()) if p_book['yes'] else 1.0,
            'no_ask': min(p_book['no'].keys()) if p_book['no'] else 1.0
        }

        # 4. Detect Arbitrage
        signal = self.detector.compute(prices_k, prices_p)
        if signal:
            signal.kalshi_market_id = k_id
            signal.poly_market_id = p_id
            
            # Trigger Alert and Execution (Paper Mode)
            await self._handle_signal(signal)

    def _get_matched_pair(self, market_id: str):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        # Check if it's a Kalshi ID
        cursor.execute("SELECT poly_market_id FROM matched_pairs WHERE kalshi_market_id = ? AND verified = 1", (market_id,))
        row = cursor.fetchone()
        if row:
            conn.close()
            return (market_id, row[0])
        
        # Check if it's a Poly ID
        cursor.execute("SELECT kalshi_market_id FROM matched_pairs WHERE poly_market_id = ? AND verified = 1", (market_id,))
        row = cursor.fetchone()
        if row:
            conn.close()
            return (row[0], market_id)
        
        conn.close()
        return None

    async def _handle_signal(self, signal):
        msg = (f"⚡ **REAL-TIME ARB FOUND** ⚡\n\n"
               f"K: {signal.kalshi_market_id} vs P: {signal.poly_market_id}\n"
               f"Profit: {signal.net_profit_percent:.2f}% | Dir: {signal.direction}")
        await self.notifier.send_message(msg)
        
        if self.executor.paper_trading:
            await self.executor.execute_taker_taker(signal)

    async def run(self):
        print("Launching Real-Time Arb Engine...")
        # Start both WS clients concurrently
        await asyncio.gather(
            self.kalshi_ws.start(),
            self.poly_ws.start()
        )