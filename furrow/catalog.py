from threading import RLock, Lock
from .policy import Policy
from .inputs import Rejection


class Catalog:
    def __init__(self):
        self.lock = RLock()
        self.writer = Lock()
        self.live = {}
        self.draining = {}
        self.sequence = 0
        self.building = 0
        self.policy = Policy()

    def lookup(self, name):
        if name not in self.live:
            raise Rejection("词未装入", 404)
        return self.live[name]

    def match(self, name, expected):
        old = self.live.get(name)
        if (old.version if old else 0) != expected:
            raise Rejection("词版不符，请刷新", 409)
        return old

    def retire(self, item):
        item.retired = True
        if item.readers:
            self.draining[item.version] = item
        else:
            item.area.close()

    def snapshot(self):
        with self.lock:
            return dict(
                terms=[x.describe() for x in self.live.values()],
                draining=[x.describe() for x in self.draining.values()],
                building=self.building,
                policy=self.policy.current,
                history=list(self.policy.history),
            )
