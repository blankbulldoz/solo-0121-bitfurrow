from hashlib import sha256
from .pages import allocate, apply
from .packing import fill, occupied


class Posting:
    def __init__(self, name, version, ranges, policy):
        self.name, self.version = name, version
        self.area = allocate()
        self.used = occupied(ranges)
        self.count = sum(b - a for a, b in ranges)
        self.readers = 0
        self.retired = False
        try:
            for a, b in ranges:
                fill(self.area, a, b)
            self.digest = sha256(self.area).hexdigest()
            apply(self.area, self.used, policy["mode"])
            self.policy = policy
        except Exception:
            self.area.close()
            raise

    def describe(self):
        return dict(
            name=self.name,
            version=self.version,
            count=self.count,
            sha256=self.digest,
            used=len(self.used),
            readers=self.readers,
            retired=self.retired,
            **self.policy
        )
