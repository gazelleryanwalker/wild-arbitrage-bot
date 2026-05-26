import asyncio
import logging
import aiohttp
from typing import Callable, Awaitable

class WebSocketManager:
    """Handles WebSocket connections with exponential backoff reconnection."""
    def __init__(self, url: str, on_message_callback: Callable[[str], Awaitable[None]]):
        self.url = url
        self.callback = on_message_callback
        self.is_running = False
        self.retry_delay = 1
        self.max_delay = 60

    async def connect(self):
        self.is_running = True
        while self.is_running:
            try:
                print(f"Connecting to WebSocket: {self.url}...")
                async with aiohttp.ClientSession() as session:
                    async with session.ws_connect(self.url) as ws:
                        self.retry_delay = 1 # Reset delay on successful connection
                        print(f"Connected to {self.url}")
                        
                        async for msg in ws:
                            if msg.type == aiohttp.WSMsgType.TEXT:
                                await self.callback(msg.data)
                            elif msg.type == aiohttp.WSMsgType.CLOSED:
                                break
                            elif msg.type == aiohttp.WSMsgType.ERROR:
                                break
            except Exception as e:
                logging.error(f"WebSocket Error on {self.url}: {e}")
                
            if not self.is_running:
                break
                
            print(f"Reconnecting in {self.retry_delay}s...")
            await asyncio.sleep(self.retry_delay)
            self.retry_delay = min(self.retry_delay * 2, self.max_delay)

    def stop(self):
        self.is_running = False