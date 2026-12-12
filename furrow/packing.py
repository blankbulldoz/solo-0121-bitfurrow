from mmap import PAGESIZE


def fill(bitmap, start, end):
    # 边缘字节可能还含有上一段的编号。
    left, bit = divmod(start, 8)
    right, tail = divmod(end, 8)
    if left == right:
        bitmap[left] |= (1 << tail) - (1 << bit)
        return
    if bit:
        bitmap[left] |= 256 - (1 << bit)
        left += 1
    for offset in range(left, right, 65536):
        count = min(65536, right - offset)
        bitmap[offset : offset + count] = b"\xff" * count
    if tail:
        bitmap[right] |= (1 << tail) - 1


def occupied(ranges):
    pages = set()
    for a, b in ranges:
        pages.update(range(a // (8 * PAGESIZE), (b - 1) // (8 * PAGESIZE) + 1))
    return frozenset(pages)
