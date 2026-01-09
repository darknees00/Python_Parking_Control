import time
from collections import deque, Counter

class PlateVoter:
    def __init__(self, window: int = 12, confirm_hits: int = 4, dedup_seconds: int = 10):
        self.window = window
        self.confirm_hits = confirm_hits
        self.votes = deque(maxlen=window)
        self.last_sent = {}  # plate -> last_ts
        self.dedup_seconds = dedup_seconds

    def push(self, plate: str):
        self.votes.append(plate)

    def best(self):
        if not self.votes:
            return None, 0
        c = Counter(self.votes)
        plate, hits = c.most_common(1)[0]
        return plate, hits

    def should_confirm(self) -> bool:
        plate, hits = self.best()
        return plate is not None and hits >= self.confirm_hits

    def can_send(self, plate: str) -> bool:
        now = time.time()
        last = self.last_sent.get(plate, 0)
        if now - last >= self.dedup_seconds:
            self.last_sent[plate] = now
            return True
        return False
import time
from collections import deque, Counter

class PlateVoter:
    def __init__(self, window: int = 12, confirm_hits: int = 4, dedup_seconds: int = 10):
        self.window = window
        self.confirm_hits = confirm_hits
        self.votes = deque(maxlen=window)
        self.last_sent = {}  # plate -> last_ts
        self.dedup_seconds = dedup_seconds

    def push(self, plate: str):
        self.votes.append(plate)

    def best(self):
        if not self.votes:
            return None, 0
        c = Counter(self.votes)
        plate, hits = c.most_common(1)[0]
        return plate, hits

    def should_confirm(self) -> bool:
        plate, hits = self.best()
        return plate is not None and hits >= self.confirm_hits

    def can_send(self, plate: str) -> bool:
        now = time.time()
        last = self.last_sent.get(plate, 0)
        if now - last >= self.dedup_seconds:
            self.last_sent[plate] = now
            return True
        return False
