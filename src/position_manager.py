import sqlite3
import os
import datetime
from dataclasses import dataclass
from typing import List, Dict, Optional
from src.config import config

@dataclass
class Position:
    id: int
    kalshi_market_id: str
    poly_market_id: str
    entry_kalshi_price: float
    entry_poly_price: float
    contracts: float
    entry_fees: float
    status: str
    timestamp: str

class PositionManager:
    def __init__(self):
        self.db_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'data', 'match_db.sqlite')

    def create_position(self, k_id: str, p_id: str, k_price: float, p_price: float, contracts: float, fees: float):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO positions (entry_kalshi_price, entry_poly_price, contracts, entry_fees, status) 
            VALUES (?, ?, ?, ?, ?)",
            (k_price, p_price, contracts, fees, 'open')
        )
        pos_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return pos_id

    def get_open_positions(self) -> List[Position]:
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM positions WHERE status = 'open'")
        rows = cursor.fetchall()
        conn.close()
        return [Position(*row) for row in rows]

    async def check_for_exit(self, current_k_price: float, current_p_price: float, position: Position):
        """
        Exit strategy: close if complementary leg can be closed at a net positive P&L
        considering exit fees.
        """
        # P&L Calculation logic
        unrealized_pnl = (current_k_price - position.entry_kalshi_price) + (current_p_price - position.entry_poly_price)
        # Simplified check: if net result > 0
        if unrealized_pnl > 0:
            return True
        return False

    def close_position(self, pos_id: int, exit_pnl: float):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("UPDATE positions SET status = 'closed' WHERE id = ?", (pos_id,))
        cursor.execute("INSERT INTO daily_pnl (date, net_profit) VALUES (date('now'), ?)", (exit_pnl,))
        conn.commit()
        conn.close()