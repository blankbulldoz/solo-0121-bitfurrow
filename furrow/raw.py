from .inputs import term
from .readers import borrow
from .intervals import SIZE


def stream(handler, c, name):
    with borrow(c, [term(name)]) as (item,):
        handler.send_response(200)
        handler.send_header("Content-Type", "application/octet-stream")
        handler.send_header("Content-Length", str(SIZE))
        handler.send_header(
            "Content-Disposition", f'attachment; filename="{name}-{item.version}.bits"'
        )
        handler.send_header("X-Word-Version", str(item.version))
        handler.send_header("X-Word-SHA256", item.digest)
        handler.send_header("Cache-Control", "no-store")
        handler.end_headers()
        for offset in range(0, SIZE, 65536):
            handler.wfile.write(item.area[offset : offset + 65536])
        return dict(version=item.version)
