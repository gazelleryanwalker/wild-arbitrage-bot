from typing import Any, Dict
from api.base_api_handler import ApiHandler

class WildArbTrades(ApiHandler):
    route = "/plugins/wild_arb/trades"
    async def get(self) -> Dict[str, Any]:
        return {"status": "ok", "trades": []}
    async def post(self, **kwargs) -> Dict[str, Any]:
        return {"status": "created", "meta": kwargs}
