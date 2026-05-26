import os
from dotenv import load_dotenv

class Config:
    def __init__(self):
        load_dotenv()
        self.KALSHI_API_KEY = os.getenv('KALSHI_API_KEY')
        self.KALSHI_PRIVATE_KEY_PATH = os.getenv('KALSHI_PRIVATE_KEY_PATH')
        self.POLY_API_KEY = os.getenv('POLY_API_KEY')
        self.POLY_SECRET = os.getenv('POLY_SECRET')
        self.POLY_PASSPHRASE = os.getenv('POLY_PASSPHRASE')
        self.TELEGRAM_BOT_TOKEN = os.getenv('TELEGRAM_BOT_TOKEN')
        self.TELEGRAM_CHAT_ID = os.getenv('TELEGRAM_CHAT_ID')
        self.ENV = os.getenv('ENV', 'sandbox')

        self._validate()

    def _validate(self):
        required_keys = [
            'KALSHI_API_KEY', 'KALSHI_PRIVATE_KEY_PATH', 
            'POLY_API_KEY', 'POLY_SECRET', 'POLY_PASSPHRASE', 
            'TELEGRAM_BOT_TOKEN', 'TELEGRAM_CHAT_ID'
        ]
        missing = [key for key in required_keys if not getattr(self, key, None)]
        if missing:
            raise ValueError(f"Missing required environment variables: {', '.join(missing)}")

config = Config()
