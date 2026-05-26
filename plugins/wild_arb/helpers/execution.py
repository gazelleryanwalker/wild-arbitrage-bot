"""Plugin-local dispatch helpers for Wild Arbitrage Bot."""
import logging
from typing import Dict, Any

logger = logging.getLogger(__name__)


def dispatch_order(market_id: str, side: str, size: float, urgency: str, paper: bool) -> Dict[str, Any]:
    """Dispatch a mock order for the WildArb trade tool.

    In production this would call into the main arbitrage engine
    (src/execution_engine.py) to place live or simulated trades.
    """
    logger.info("[WildArb] dispatch_order: market_id=%s side=%s size=%s urgency=%s paper=%s",
                market_id, side, size, urgency, paper)
    return {
        "status": "dispatched",
        "market_id": market_id,
        "side": side,
        "size": size,
        "urgency": urgency,
        "paper": paper,
        "note": "This is a plugin stub. Connect src/execution_engine.py for live execution.",
    }
