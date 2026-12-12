from collections import deque
from .inputs import number, Rejection


class Policy:
    def __init__(self):
        self.history = deque([dict(epoch=1, mode="warm")], maxlen=32)

    @property
    def current(self):
        return self.history[-1]

    def check(self, body):
        if number(body.get("epoch"), 1) != self.current["epoch"]:
            raise Rejection("配置代已变化", 409)

    def change(self, body, restore=False):
        self.check(body)
        mode = body.get("mode")
        if restore:
            target = number(body.get("target"), 1)
            record = next((x for x in self.history if x["epoch"] == target), None)
            if not record:
                raise Rejection("找不到该历史代", 404)
            mode = record["mode"]
        if mode not in ("warm", "lean"):
            raise Rejection("未知档位")
        self.history.append(dict(epoch=self.current["epoch"] + 1, mode=mode))
        return self.current
