import sqlite3
import os
import datetime
from src.config import config
from src.telegram_notifier import TelegramNotifier

class ReportingEngine:
    def __init__(self):
        self.notifier = TelegramNotifier()
        self.db_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'data', 'match_db.sqlite')

    async def generate_daily_summary(self):
        """Computes P&L metrics for the current day and sends Telegram report."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        # 1. Calculate total net P&L from the daily_pnl table
        today = datetime.date.today().isoformat()
        cursor.execute("SELECT SUM(net_profit) FROM daily_pnl WHERE date = ?", (today,))
        net_pnl = cursor.fetchone()[0] or 0.0

        # 2. Aggregate fill statistics
        cursor.execute("SELECT COUNT(*) FROM fills WHERE date(timestamp) = ?", (today,))
        total_trades = cursor.fetchone()[0] or 0

        # 3. Calculate current exposure
        cursor.execute("SELECT COUNT(*) FROM positions WHERE status = 'open'")
        open_positions = cursor.fetchone()[0] or 0

        conn.close()

        # Format report
        report = (f"📊 **DAILY ARB SUMMARY** 📊\n\n"
                  f"Date: {today}\n"
                  f"Trades Executed: {total_trades}\n"
                  f"Net P&L: ${net_pnl:.2f}\n"
                  f"Open Positions: {open_positions}\n"
                  f"Status: {'PROFITABLE' if net_pnl > 0 else 'LOSS/BREAKEVEN'}")

        await self.notifier.send_message(report)
        print("Daily summary report sent to Telegram.")

    async def scheduler_loop(self):
        """Simple loop that triggers the report at 23:55 UTC."""
        while True:
            now = datetime.datetime.utcnow()
            # Trigger if it is 23:55
            if now.hour == 23 and now.minute == 55:
                await self.generate_daily_summary()
                await asyncio.sleep(60) # Prevent multiple triggers in the same minute
            
            await asyncio.sleep(30) # Check every 30s