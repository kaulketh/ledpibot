from datetime import datetime


class AnimationSchedule:
    """Daily interval during which LED effects are paused."""

    def __init__(self, stop_at: str, start_at: str):
        self.stop_at = datetime.strptime(stop_at, "%H:%M").time()
        self.start_at = datetime.strptime(start_at, "%H:%M").time()
        if self.stop_at == self.start_at:
            raise ValueError("Stop and start times must differ")

    def is_paused(self, now: datetime) -> bool:
        local_time = now.time()
        if self.stop_at < self.start_at:
            return self.stop_at <= local_time < self.start_at
        return local_time >= self.stop_at or local_time < self.start_at
