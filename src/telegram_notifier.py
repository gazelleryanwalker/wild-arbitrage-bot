import logging
from telegram import Bot
from src.config import config

class TelegramNotifier:
    def __init__(self):
        self.bot = Bot(token=config.TELEGRAM_BOT_TOKEN)
        self.chat_id = config.TELEGRAM_CHAT_ID

    async def send_message(self, text: str):
        try:
            await self.bot.send_message(chat_id=self.chat_id, text=text)
            print("Telegram message sent successfully.")
            return True
        except Exception as e:
            print(f"Telegram Error: {e}")
            return False

    async def send_startup_notification(self):
        import datetime
        now = datetime.datetime.utcnow().isoformat()
        msg = f"🤖 ArbBot Startup\nTimestamp: {now}\nEnvironment: {config.ENV}"
        await self.send_message(msg)
