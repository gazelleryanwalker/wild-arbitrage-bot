import asyncio
import json
import logging
from typing import Dict, Any
from src.polymarket_client import PolymarketClient
from src.websocket_manager import WebSocketManager

class PolyWSClient:
    def __init__(self, detector_callback):
        self.client = PolymarketClient()
        self.detector_callback = detector_callback
        self.books = {} # market_id -> {'yes': {price: size}, 'no': {price: size}}
        
        self.ws_url = "wss://clob.polymarket.com/ws"
        self.manager = WebSocketManager(self.ws_url, self.on_message)

    async def on_message(self, message_text: str):
        try:
            data = json.loads(message_text)
            # Polymarket CLOB WS typically sends events with a channel and a message
            channel = data.get('channel')
            event = data.get('event')

            if channel == 'book' and event == 'snapshot':
                await self._handle_snapshot(data.get('data', {}))
            elif channel == 'book' and event == 'price_change':
                await self._handle_delta(data.get('data', {}))
            elif event == 'auth_success':
                print("Polymarket WebSocket Authenticated!")
        except Exception as e:
            logging.error(f"Error parsing Poly WS message: {e}")

    async def _handle_snapshot(self, data: Dict[str, Any]):
        market_id = data.get('market_id')
        if not market_id:
            return

        # Snapshot typically contains full current bids/asks
        self.books[market_id] = {
            'yes': {float(p): float(s) for p, s in data.get('yes_bids', [])},
            'no': {float(p): float(s) for p, s in data.get('no_bids', [])}
        }
        await self.detector_callback(market_id, self.books[market_id])

    async def _handle_delta(self, data: Dict[str, Any]):
        market_id = data.get('market_id')
        if not market_id or market_id not in self.books:
            return

        # Update specific price levels
        # Expects: {'side': 'yes', 'price': 0.65, 'size': 10.0}
        side = data.get('side')
        price = float(data.get('price', 0))
        size = float(data.get('size', 0))

        if side in self.books[market_id]:
            if size == 0:
                self.books[market_id][side].pop(price, None)
            else:
                self.books[market_id][side][price] = size
        
        await self.detector_callback(market_id, self.books[market_id])

    async def start(self):
        await self.manager.connect()