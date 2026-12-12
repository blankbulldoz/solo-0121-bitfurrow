from .inputs import Rejection, number

LIMIT = 1 << 26
SIZE = LIMIT // 8


def window(body):
    lo = number(body.get("start", 0), 0, LIMIT - 1)
    return lo, number(body.get("end", LIMIT), lo + 1, LIMIT)


def normalize(ranges):
    if not isinstance(ranges, list) or len(ranges) > 4096:
        raise Rejection("最多输入 4096 段")
    checked = []
    for row in ranges:
        if not isinstance(row, list) or len(row) != 2:
            raise Rejection("每段需要两个端点")
        a = number(row[0], 0, LIMIT - 1)
        checked.append((a, number(row[1], a + 1, LIMIT)))
    result = []
    for a, b in sorted(checked):
        if result and a <= result[-1][1]:
            result[-1] = (result[-1][0], max(b, result[-1][1]))
        else:
            result.append((a, b))
    return result
