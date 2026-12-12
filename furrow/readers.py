from contextlib import contextmanager


@contextmanager
def borrow(catalog, names):
    with catalog.lock:
        items = [catalog.lookup(n) for n in names]
        for item in items:
            item.readers += 1
    try:
        yield items
    finally:
        with catalog.lock:
            for item in items:
                item.readers -= 1
                if item.retired and not item.readers:
                    catalog.draining.pop(item.version)
                    item.area.close()


def versions(items):
    return {item.name: item.version for item in items}
