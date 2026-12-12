from .inputs import term, number, Rejection
from .intervals import normalize
from .posting import Posting


def publish(c, body):
    name = term(body.get("name"))
    expected = number(body.get("expected"))
    ranges = normalize(body.get("ranges"))
    with c.writer:
        with c.lock:
            old = c.match(name, expected)
            if len(c.live) + len(c.draining) >= 16:
                raise Rejection("没有空图位，请等待读请求退出或撤词", 409)
            c.building = 1
        try:
            item = Posting(name, c.sequence + 1, ranges, c.policy.current)
        except Exception:
            with c.lock:
                c.building = 0
            raise
        with c.lock:
            c.sequence = item.version
            c.live[name] = item
            c.building = 0
            if old:
                c.retire(old)
            return item.describe()


def remove(c, body):
    name = term(body.get("name"))
    with c.writer, c.lock:
        item = c.match(name, number(body.get("expected"), 1))
        del c.live[name]
        c.retire(item)
        return dict(removed=item.version, draining=item.readers)
