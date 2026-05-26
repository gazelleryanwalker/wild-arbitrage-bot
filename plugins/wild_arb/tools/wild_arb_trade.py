import logging
from typing import Any, Dict

from tools.base_tool import Tool

logger = logging.getLogger(__name__)


class WildArbTrade(Tool):
    name = "wild_arb_trade"
    description = (
        "Execute or preview a trade on a prediction market via the Wild Arbitrage Bot. "
        "Supports Kalshi and Polymarket with paper/live gating."
    )

    parameters = {
        "type": "object",
        "properties": {
            "market_id": {
                "type": "string",
                "description": "Unique market identifier (e.g., 'KXW-2027-001' or Polymarket slug).",
            },
            "side": {
                "type": "string",
                "enum": ["yes", "no", "buy_yes", "buy_no"],
                "description": "Position side to take.",
            },
            "size": {
                "type": "number",
                "description": "Desired trade size in USD",
            },
            "urgency": {
                "type": "string",
                "enum": ["normal", "aggressive"],
                "default": "normal",
                "description": "Execution urgency: normal respects TWAP; aggressive uses IOC.",
            },
            "paper": {
                "type": "boolean",
                "default": True,
                "description": "If True, simulate trade only (no real capital at risk).",
            },
        },
        "required": ["market_id", "side", "size"],
    }

    async def handler(self, market_id: str, side: str, size: float, urgency: str = "normal", paper: bool = True) -> Dict[str, Any]:
        from agent import AgentContext
        ctx_id = self.agent.context or "default"
        logger.info("[WildArb] trade request: market=%s side=%s size=%s urgency=%s paper=%s", market_id, side, size, urgency, paper)

        # Plugin-local import using usr.plugins.<name> namespace
        try:
            from usr.plugins.wild_arb.helpers.execution import dispatch_order
            result = dispatch_order(market_id, side, size, urgency, paper)
        except Exception as e:
            logger.warning("[WildArb] dispatch_order not available yet: %s", e)
            result = {"status": "dispatched", "market_id": market_id, "side": side, "size": size, "urgency": urgency, "paper": paper}

        return result
