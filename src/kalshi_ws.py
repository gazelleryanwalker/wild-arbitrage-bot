import asyncio
import json
import logging
from typing import Dict, Any
from src.kalshi_client import KalshiClient
from src.websocket_manager import WebSocketManager

class KalshiWSClient:
    def __init__(self, detector_callback):
        self.client = KalshiClient()
        self.detector_callback = detector_callback
        self.books = {} # market_id -> {'yes': {price: size}, 'no': {price: size}}
        
        # Connection setup
        self.ws_url = "wss://api.kalshi.com/trade-api/websocket/v2" if self.client.base_url == "https://api.kalshi.com" else "wss://demo-api.kalshi.com/trade-api/websocket/v2"
        self.manager = WebSocketManager(self.ws_url, self.on_message)

    async def on_message(self, message_text: str):
        try:
            data = json.loads(message_text)
            msg_type = data.get('type')

            if msg_type == 'orderbook_delta':
                await self._handle_delta(data)
            elif msg_type == 'auth_success':
                print("Kalshi WebSocket Authenticated!")
            elif msg_type == 'error':
                logging.error(f"Kalshi WS Error: {data.get('message')}")
        except Exception as e:
            logging.error(f"Error parsing Kalshi WS message: {e}")

    async def _handle_delta(self, data: Dict[str, Any]):
        market_id = data.get('market_id')
        if not market_id:
            return

        # Initialize book if not present
        if market_id not in self.books:
            self.books[market_id] = {'yes': {}, 'no': {}}

        # Update book based on deltas
        # format expected: {'yes_bids': [[price, size], ...], 'yes_asks': [[price, size], ...], ...}
        for side in ['yes', 'no']:
            for action in ['bids', 'asks']:
                updates = data.get(f'{side}_{action}', [])
                book_side = self.books[market_id][side] if action == 'bids' else self.books[market_id].get(f'{side}_asks', {})
                
                for price, size in updates:
                    if size == 0:
                        book_side.pop(price, None)
                    else:
                        book_side[price] = size

        # Trigger the detector callback with the current book state
        await self.detector_callback(market_id, self.books[market_id])

    async def authenticate_and_subscribe(self, market_ids: list):
        # 1. Auth request (Simplified for structure)
        auth_payload = {
            "type": "auth",
            "api_key": self.client.api_key
            # In real implementation, we add the signature here
        }
        # The actual subscription happens after connection
        # We will use the manager to connect, and then send a subscription message
        # Note: aiohttp ws_connect doesn't easily allow sending after connect without keeping the ws object
        # I will modify the manager to allow direct access to the ws or push messages
        pass

    async def start(self):
        await self.manager.connect()