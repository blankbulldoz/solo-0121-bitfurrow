import os, sys
from furrow.httpd import Server


def main():
    if not sys.platform.startswith("linux"):
        raise SystemExit("请使用 Linux 环境启动词畦")
    addr = (
        os.getenv("FURROW_HOST", "127.0.0.1"),
        int(os.getenv("FURROW_PORT", "8721")),
    )
    with Server(addr) as server:
        print(f"词畦已就绪 http://{addr[0]}:{addr[1]}", flush=True)
        server.serve_forever()


if __name__ == "__main__":
    main()
