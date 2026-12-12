import ctypes as ct
from pathlib import Path
import os, resource
from .pages import PAGE, TOTAL
from .intervals import SIZE

_resident = ct.CDLL(None, use_errno=True).mincore
_resident.argtypes = [ct.c_void_p, ct.c_size_t, ct.POINTER(ct.c_ubyte)]


def census(area):
    vec = (ct.c_ubyte * TOTAL)()
    if _resident(ct.addressof(ct.c_char.from_buffer(area)), SIZE, vec):
        code = ct.get_errno()
        raise OSError(code, os.strerror(code))
    return {i for i, x in enumerate(vec) if x & 1}


def memory():
    fields = {}
    for line in Path("/proc/self/smaps_rollup").read_text().splitlines():
        name, _, value = line.partition(":")
        if name in ("Anonymous", "Rss", "Swap"):
            fields[name] = int(value.split()[0])
    stats = resource.getrusage(resource.RUSAGE_SELF)
    return dict(
        kib=fields,
        page_bytes=PAGE,
        pages=TOTAL,
        minor=stats.ru_minflt,
        major=stats.ru_majflt,
        pid=os.getpid(),
    )
