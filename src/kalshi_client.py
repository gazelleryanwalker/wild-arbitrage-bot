import hmac
import hashlib
import time
import os
from pathlib import Path
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import padding
from cryptography.hazmat.primitives import serialization
import aiohttp
from src.config import config

class KalshiClient:
    def __init__(self):
        self.api_key = config.KALSHI_API_KEY
        self.private_key_path = config.KALSHI_PRIVATE_KEY_PATH
        self.base_url = "https://api.elections.kalshi.com" if config.ENV == 'production' else "https://demo-trading-api.kalshi.com"
        self._load_private_key()

    def _load_private_key(self):
        with open(self.private_key_path, "rb") as key_file:
            self.private_key = serialization.load_pem_private_key(
                key_file.read(),
                password=None
            )

    def _generate_signature(self, method: str, path: str, timestamp: str) -> str:
        # Kalshi RSA Signature: sign(timestamp + method + path)
        message = f"{timestamp}{method}{path}".encode('utf-8')
        signature = self.private_key.sign(
            message,
            padding.PKCS1v15(),
            hashes.SHA256()
        )
        import base64
        return base64.b64encode(signature).decode('utf-8')

    async def request(self, method: str, path: str, params=None, data=None):
        timestamp = str(int(time.time()))
        signature = self._generate_signature(method, path, timestamp)

        headers = {
            "KALSHI-ACCESS-KEY": self.api_key,
            "KALSHI-ACCESS-SIGNATURE": signature,
            "KALSHI-ACCESS-TIMESTAMP": timestamp,
            "Content-Type": "application/json"
        }

        async with aiohttp.ClientSession() as session:
            url = f"{self.base_url}{path}"
            async with session.request(method, url, headers=headers, params=params, json=data) as response:
                if response.status == 200:
                    return await response.json()
                else:
                    text = await response.text()
                    print(f"Kalshi API Error ({response.status}): {text}")
                    return None

    async def get_markets(self):
        return await self.request("GET", "/trade-api/v2/markets")
