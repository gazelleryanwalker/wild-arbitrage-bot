import datetime
from typing import List, Dict, Optional

class SportsSchedule:
    """Manages game windows for NBA, NHL, and MLB."""
    def __init__(self):
        # In a production environment, this would fetch from an API
        # For now, we implement a static schedule mock as per spec requirements
        self.schedule = [
            {
                "event": "NBA Finals Game 1",
                "sport": "NBA",
                "start": "2026-06-01T20:00:00Z",
                "halftime_start": "2026-06-01T21:00:00Z",
                "halftime_end": "2026-06-01T21:15:00Z",
                "end": "2026-06-01T22:30:00Z"
            },
            {
                "event": "NHL Playoffs Game 2",
                "sport": "NHL",
                "start": "2026-05-15T19:00:00Z",
                "halftime_start": "2026-05-15T20:15:00Z",
                "halftime_end": "2026-05-15set:20:30:00Z",
                "end": "2026-05-15T22:00:00Z"
            }
        ]

    def is_game_active(self) -> Tuple[bool, Optional[str]]:
        """Checks if any scheduled game is currently active."""
        now = datetime.datetime.utcnow().isoformat() + "Z"
        for game in self.schedule:
            if game['start'] <= now <= game['end']:
                return True, game['sport']
        return False, None

    def get_current_window_type(self) -> str:
        """Returns the specific stage of the game (e.g., 'HALFTIME', 'LIVE')."""
        now = datetime.datetime.utcnow().isoformat() + "Z"
        for game in self.schedule:
            if game['start'] <= now <= game['end']:
                if game['halftime_start'] <= now <= game['halftime_end']:
                    return "HALFTIME"
                return "LIVE"
        return "IDLE"