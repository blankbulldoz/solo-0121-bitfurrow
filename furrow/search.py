from .algebra import combine
from .inputs import number, names
from .intervals import window, LIMIT
from .readers import borrow, versions


def nth(x, n):
    bit_offset = 0
    while x.bit_length() > 64:
        width = x.bit_length() // 2
        low = x & ((1 << width) - 1)
        count = low.bit_count()
        if n <= count:
            x = low
        else:
            n -= count
            x >>= width
            bit_offset += width
    for _ in range(n - 1):
        x &= x - 1
    return bit_offset + (x & -x).bit_length() - 1


def query(c, body, ranked=False):
    rank = number(body.get("rank"), 1, LIMIT) if ranked else None
    limit = number(body.get("limit", 12), 0, 64)
    total = 0
    head = []
    with borrow(c, names(body)) as items:
        for base, x in combine(items, body.get("op", "and"), *window(body)):
            count = x.bit_count()
            if ranked and total + count >= rank:
                return dict(versions=versions(items), id=base + nth(x, rank - total))
            total += count
            if not ranked:
                while x and len(head) < limit:
                    head.append(base + (x & -x).bit_length() - 1)
                    x &= x - 1
        if ranked:
            return dict(versions=versions(items), id=None)
        return dict(versions=versions(items), count=total, head=head)
