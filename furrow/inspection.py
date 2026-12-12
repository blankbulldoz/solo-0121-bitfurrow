from hashlib import sha256
from .physical import census
from .pages import TOTAL
from .readers import borrow
from .inputs import term, number


def footprint(c, body):
    start = number(body.get("first", 0), 0, TOTAL - 1)
    stop = number(body.get("stop", TOTAL), start + 1, TOTAL)
    with borrow(c, [term(body.get("name"))]) as (item,):
        region = set(range(start, stop))
        seen = census(item.area) & region
        used = item.used & region
        return dict(
            version=item.version,
            resident=len(seen),
            occupied=len(used),
            empty_resident=len(seen - used),
            nonresident_used=len(used - seen),
            first=start,
            stop=stop,
        )


def verify(c, body):
    with borrow(c, [term(body.get("name"))]) as (item,):
        measured = sha256(item.area).hexdigest()
        return dict(
            version=item.version, sha256=measured, match=measured == item.digest
        )
