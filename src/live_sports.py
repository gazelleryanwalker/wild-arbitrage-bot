import asyncio
import logging
from src.sports_schedule import SportsSchedule
from src.detector_loop import DetectorLoop

class LiveSportsEngine:
    """Orchestrates Adaptive Polling based on sports game windows."""
    def __init__(self, detector_loop: DetectorLoop):
        self.schedule = SportsSchedule()
        self.loop = detector_loop

    async def apply_adaptive_settings(self):
        """Dynamically adjusts polling intervals and concurrency based on game status."""
        is_active, sport = self.schedule.is_game_active()
        window_type = self.schedule.get_current_window_type()

        if is_active:
            print(f"🚀 ACTIVE GAME DETECTED ({sport} - {window_type}). Scaling to HIGH PERFORMANCE mode.")
            self.loop.polling_interval = 5
            self.loop.semaphore = asyncio.Semaphore(25)
            self.loop.sports_window_active = True
        else:
            if self.loop.sports_window_active:
                print("Returning to BASELINE performance mode.")
            self.loop.polling_interval = 30
            self.loop.semaphore = asyncio.Semaphore(10)
            self.loop.sports_window_active = False

    async def run_with_adaptation(self):
        """Main entry point that runs the loop while periodically checking the schedule."""
        # We start a background task to update settings every minute
        asyncio.create_task(self._adaptation_monitor())
        await self.loop.run()

    async def _adaptation_monitor(self):
        while True:
            await self.apply_adaptive_settings()
            await asyncio.sleep(60)