from .inputs import Rejection


def combine(items, op, start, end):
    if op not in ("and", "or", "minus"):
        raise Rejection("不支持的集合运算")
    # 始终限制在一个小片内，避免按整图大小分配每个中间结果。
    for offset in range(start // 8, (end + 7) // 8, 32768):
        stop = min(offset + 32768, (end + 7) // 8)
        x = int.from_bytes(items[0].area[offset:stop], "little")
        for item in items[1:]:
            y = int.from_bytes(item.area[offset:stop], "little")
            if op == "and":
                x &= y
            elif op == "or":
                x |= y
            else:
                x &= ~y
        base = offset * 8
        if start > base:
            x &= ~((1 << (start - base)) - 1)
        if end < stop * 8:
            x &= (1 << (end - base)) - 1
        if x:
            yield base, x
