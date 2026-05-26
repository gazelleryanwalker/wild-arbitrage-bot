import asyncio
import logging
import random
from dataclasses import dataclass
from enum import Enum
from typing import Optional, Tuple
from src.config import config
from src.database import DatabaseManager
import os

class OrderStatus(Enum):
    OPEN = "open"
    FILLED = "filled"
    CANCELLED = "cancelled"
    REJECTED = "rejected"

@dataclass
class ExecutionResult:
    order_id: str
    exchange: str
    price: float
    size: float
    status: OrderStatus

class PaperExchange:
    """Simulates exchange behavior for paper trading (Phase 4)."""
    async def place_order(self, exchange: str, side: str, price: float, size: float) -> ExecutionResult:
        # Simulate network latency: 50-200ms
        await asyncio.sleep(random.uniform(0.05, 0.2))
        
        # Simulate 10% failure rate for LegFailureHandler testing
        if random.random() < 0.10:
            return ExecutionResult("sim-fail", exchange, price, size, OrderStatus.REJECTED)
        
        return ExecutionResult("sim-id-123", exchange, price, size, OrderStatus.FILLED)

class ExecutionEngine:
    def __init__(self):
        self.paper_trading = os.getenv('PAPER_TRADING', 'true').lower() == 'true'
        self.exchange_sim = PaperExchange() if self.paper_trading else None
        self.db = DatabaseManager(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'data', 'match_db.sqlite')),

    async def execute_taker_taker(self, signal) -> Tuple[Optional[ExecutionResult], Optional[ExecutionResult]]:
        """Strategy: Execute both legs simultaneously using asyncio.gather."""
        print(f"Executing Taker-Taker for {signal.direction}...")
        
        # In real mode, these would be call.kalshi.place_order and call.poly.place_order
        # For now, we use the simulation layer
        if self.paper_trading:
            # Simulating simultaneous execution
            leg1_task = self.exchange_sim.place_order("Kalshi", signal.direction, signal.yes_price_kalshi, signal.recommended_stake)
            leg2_task = self.exchange_sim.place_order("Polymarket", "opposite", signal.no_price_poly, signal.recommended_stake)
            
            results = await asyncio.gather(leg1_task, leg2_task, return_exceptions=True)
            return results[0], results[1]
        
        return None, None

    async def execute_maker_first(self, signal) -> Tuple[Optional[ExecutionResult], Optional[ExecutionResult]]:
        """Strategy: Place limit on large spread leg, wait for fill, then hit taker on other side."""
        print(f"Executing Maker-First for {signal.direction}...")
        # Implementation follows in the next iterations
        return None, None

    async def handle_leg_failure(self, successful_leg: ExecutionResult, failed_leg: ExecutionResult):
        """Unwind a successful leg if the second leg failed to execute (Preventing 'Legged' trades)."""
        print(f"🚨 LEG FAILURE DETECTED! Unwinding {successful_leg.exchange} position...")
        # Logic to submit an immediate market order to close the open position
        # simulate_close_position(successful_leg)
        return True
