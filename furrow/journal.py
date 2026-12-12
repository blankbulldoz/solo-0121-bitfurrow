from collections import deque
from time import monotonic_ns
from threading import Lock


class Journal:
    def __init__(self):
        self.lock = Lock()
        self.seq = 0
        self.active = {}
        self.recent = deque(maxlen=128)

    def begin(self, action):
        with self.lock:
            self.seq += 1
            self.active[self.seq] = dict(
                seq=self.seq, action=action, start_ns=monotonic_ns()
            )
            return self.seq

    def finish(self, key, status, result):
        with self.lock:
            row = self.active.pop(key)
            for field in ("versions", "version", "epoch", "removed"):
                if field in result:
                    row[field] = result[field]
            row.update(
                status=status, ms=round((monotonic_ns() - row["start_ns"]) / 1e6, 3)
            )
            self.recent.append(row)

    def read(self):
        with self.lock:
            return dict(
                active=list(map(dict, self.active.values())), recent=list(self.recent)
            )
