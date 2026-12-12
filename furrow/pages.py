import mmap
from .intervals import SIZE

PAGE = mmap.PAGESIZE
TOTAL = SIZE // PAGE


def allocate():
    area = mmap.mmap(-1, SIZE, flags=mmap.MAP_PRIVATE | mmap.MAP_ANONYMOUS)
    area.madvise(mmap.MADV_NOHUGEPAGE)
    return area


def empty_spans(used):
    start = 0
    for index in sorted(used) + [TOTAL]:
        if start < index:
            yield start * PAGE, index * PAGE
        start = index + 1


def apply(area, used, mode):
    for first, last in empty_spans(used):
        if mode == "warm":
            for i in range(first, last, PAGE):
                area[i] = 0
        else:
            area.madvise(mmap.MADV_DONTNEED, first, last - first)
    return TOTAL - len(used)
