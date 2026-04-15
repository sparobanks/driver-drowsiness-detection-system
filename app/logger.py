import csv
import os
from datetime import datetime


class EventLogger:
    def __init__(self, log_file: str = "logs/events.csv") -> None:
        self.log_file = log_file
        os.makedirs(os.path.dirname(self.log_file), exist_ok=True)
        self._ensure_file()

    def _ensure_file(self) -> None:
        if not os.path.exists(self.log_file):
            with open(self.log_file, "w", newline="", encoding="utf-8") as f:
                writer = csv.writer(f)
                writer.writerow(
                    [
                        "timestamp",
                        "event_type",
                        "ear",
                        "mar",
                        "fatigue_score",
                        "blink_count",
                        "yawn_count",
                        "yaw_angle",
                    ]
                )

    def log_event(
        self,
        event_type: str,
        ear: float,
        mar: float,
        fatigue_score: int,
        blink_count: int,
        yawn_count: int,
        yaw_angle: float,
    ) -> None:
        with open(self.log_file, "a", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(
                [
                    datetime.now().isoformat(timespec="seconds"),
                    event_type,
                    round(ear, 3),
                    round(mar, 3),
                    fatigue_score,
                    blink_count,
                    yawn_count,
                    round(yaw_angle, 2),
                ]
            )