from .inputs import Rejection, number, names
from .intervals import LIMIT
from .readers import borrow, versions


def locate(c, body):
    ids = body.get("ids")
    if not isinstance(ids, list) or not 1 <= len(ids) <= 512:
        raise Rejection("点查需要 1 至 512 个编号")
    with borrow(c, names(body)) as items:
        hits = []
        for value in ids:
            offset, bit = divmod(number(value, 0, LIMIT - 1), 8)
            hits.append([p.name for p in items if p.area[offset] & (1 << bit)])
        return dict(versions=versions(items), hits=hits)
