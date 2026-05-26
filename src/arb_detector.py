from dataclasses import dataclass
from typing import Optional

@dataclass
class ArbSignal:
    kalshi_market_id: str
    poly_market_id: str
    yes_price_kalshi: float
    no_price_poly: float
    net_profit_percent: float
    recommended_stake: float
    direction: str # 'KALSHI_YES_POLY_NO' or 'KALSHI_NO_POLY_YES'

class ArbDetector:
    def __init__(self, min_profit_percent: float = 5.0):
        self.min_profit_percent = min_profit_percent

    def compute(self, kalshi_prices: dict, poly_prices: dict) -> Optional[ArbSignal]:
        """
        Computes arbitrage opportunity between two matched markets.
        kalshi_prices: {'yes_ask': float, 'no_ask': float}
        poly_prices: {'yes_ask': float, 'no_ask': float}
        """
        # Logic per Section 6 of Master Prompt
        # Case 1: Long Kalshi YES, Long Poly NO
        # Cost = Kalshi YES Price + Poly NO Price
        cost_1 = kalshi_prices['yes_ask'] + poly_prices['no_ask']
        profit_1 = 1.0 - cost_1
        
        # Case 2: Long Kalshi NO, Long Poly YES
        cost_2 = kalshi_prices['no_ask'] + poly_prices['yes_ask']
        profit_2 = 1.0 - cost_2

        # Simplistic fee application for detection phase (detailed in laer execution layers)
        # We use a buffer to account for the ~7% Kalshi winnings fee and 2% Poly fee
        effective_min_profit = self.min_profit_percent / 100.0

        if profit_1 >= effective_min_profit and profit_1 > profit_2:
            return ArbSignal(
                kalshi_market_id=None, # Filled by loop
                poly_market_id=None,   # Filled by loop
                yes_price_kalshi=kalshi_prices['yes_ask'],
                no_price_poly=poly_prices['no_ask'],
                net_profit_percent=profit_1 * 100,
                recommended_stake=10.0,
                direction='KALSHI_YES_POLY_NO'
            )
        elif profit_2 >= effective_min_profit:
            return ArbSignal(
                kalshi_market_id=None, # Filled by loop
                poly_market_id=None,   # Filled by loop
                yes_price_kalshi=kalshi_prices['no_ask'], # Actually NO price
                no_price_poly=poly_prices['yes_ask'],     # Actually YES price
                net_profit_percent=profit_2 * 100,
                recommended_stake=10.0,
                direction='KALSHI_NO_POLY_YES'
            )

        return None
