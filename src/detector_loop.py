import asyncio
import logging
import sqlite3
import os
from src.config import config
from src.kalshi_client import KalshiClient
from src.polymarket_client import PolymarketClient
from src.arb_detector import ArbDetector
from src.telegram_notifier import TelegramNotifier
from src.execution_engine import ExecutionEngine, OrderStatus

class DetectorLoop:
    def __init__(self):
        self.kalshi = KalshiClient()
        self.poly = PolymarketClient()
        self.detector = ArbDetector(min_profit_percent=5.0)
        self.notifier = TelegramNotifier()
        self.executor = ExecutionEngine()
        self.db_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'data', 'match_db.sqlite')
        self.semaphore = asyncio.Semaphore(10)

    async def get_verified_pairs(self):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("SELECT kalshi_market_id, poly_market_id FROM matched_pairs WHERE verified = 1")
        pairs = cursor.fetchall()
        conn.close()
        return pairs

    async def check_pair(self, k_id, p_id):
        async with self.semaphore:
            try:
                k_prices = await self.kalshi.request("GET", f"/trade-api/v2/markets/{k_id}/orderbook")
                p_prices = await self.poly.request("GET", f"/book?market={p_id}")

                if not k_prices or not p_prices:
                    return

                prices_k = {
                    'yes_ask': float(k_prices.get('yes_ask', 1.0)),
                    'no_ask': float(k_prices.get('no_ask', 1.0))
                }
                prices_p = {
                    'yes_ask': float(p_prices.get('yes_ask', 1.0)),
                    'no_ask': float(p_prices.get('no_ask', 1.0))
                }

                signal = self.detector.compute(prices_k, prices_p)
                if signal:
                    signal.kalshi_market_id = k_id
                    signal.poly_market_id = p_id
                    
                    # 1. Alert
                    msg = (f"🚨 **ARB DETECTED** 🚨\n\n"
                           f"Direction: {signal.direction}\n"
                           f"Profit: {signal.net_profit_percent:.2f}%\n"
                           f"Action: Executing Paper Trade...")
                    await self.notifier.send_message(msg)

                    # 2. Execute in Paper Mode
                    if self.executor.paper_trading:
                        res1, res2 = await self.executor.execute_taker_taker(signal)
                        
                        # Handle Leg Failure
                        if (res1 and res1.status == OrderStatus.FILLED) != (res2 and res2.status == OrderStatus.FILLED):
                            if res1 and res1.status == OrderStatus.FILLED:
                                await self.executor.handle_leg_failure(res1, res2)
                            elif res2 and res2.status == OrderStatus.FILLED:
                                await self.executor.handle_leg_failure(res2, res1)
                        
                        # Record Fills in DB
                        self._record_fill(res1) if res1 else None
                        self._record_fill(res2) if res2 else None
                    
                    # Log Opportunity
                    conn = sqlite3.connect(self.db_path)
                    cursor = conn.cursor()
                    cursor.execute("INSERT INTO arb_opportunities (kalshi_market_id, poly_market_id, profit_cents) VALUES (?, ?, ?)",
                                   (k_id, p_id, signal.net_profit_percent * 10))
                    conn.commit()
                    conn.close()

            except Exception as e:
                logging.error(f"Error checking pair {k_id}/{p_id}: {e}")

    def _record_fill(self, result):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("INSERT INTO fills (order_id, exchange, price, size, is_paper) VALUES (?, ?, ?, ?, ?)",
                       (result.order_id, result.exchange, result.price, result.size, 1))
        conn.commit()
        conn.close()

    async def run(self):
        print("Entering Arb Detection & Paper Execution Loop...")
        while True:
            pairs = await self.get_verified_pairs()
            if not pairs:
                print("No verified pairs found. Sleeping for 60s...")
                await asyncio.sleep(60)
                continue

            print(f"Scanning {len(pairs)} verified pairs...")
            tasks = [self.check_pair(k, p) for k, p in pairs]
            await asyncio.gather(*tasks)
            
            print("Scan complete. Sleeping for 30s...")
            await asyncio.sleep(30)
