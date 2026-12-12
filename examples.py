from urllib.request import Request, urlopen
from urllib.error import HTTPError
from contextlib import contextmanager
from threading import Thread
import json, sys
from furrow.httpd import Server
from furrow.pages import PAGE, TOTAL


# 每个物理页取一位，或把同量编号集中到头部。
def sample(kind):
    return {
        "cluster": [[0, TOTAL]],
        "scatter": [[i * PAGE * 8, i * PAGE * 8 + 1] for i in range(TOTAL)],
        "solid": [[0, 1 << 26]],
        "edge": [[7, 10], [32767, 32770], [(1 << 26) - 1, 1 << 26]],
    }[kind]


class Client:
    def __init__(self, root):
        self.root = root + "/furrow/"

    def call(self, action, **data):
        req = Request(
            self.root + action,
            json.dumps(data).encode(),
            {"Content-Type": "application/json"},
        )
        with urlopen(req, timeout=30) as response:
            return json.load(response)

    def raw(self, name):
        return urlopen(self.root + "raw/" + name, timeout=30)

    def mount(self, name, kind, expected=0):
        return self.call("publish", name=name, ranges=sample(kind), expected=expected)


@contextmanager
def local():
    with Server(("127.0.0.1", 0)) as server:
        runner = Thread(target=server.serve_forever, args=(0.025,), daemon=True)
        runner.start()
        try:
            yield Client("http://127.0.0.1:" + str(server.server_port))
        finally:
            server.shutdown()
            runner.join()


def visit(client, action):
    call = client.call
    first = client.mount("clay", "cluster")
    client.mount("reed", "scatter")
    pair = ["clay", "reed"]
    ref = dict(name="clay", expected=first["version"])
    if action == "publish":
        return first
    if action == "replace":
        return client.mount("clay", "edge", 1)
    if action == "remove":
        return call("remove", **ref)
    if action == "search":
        return [call(action, terms=pair, op=op) for op in ("and", "or", "minus")]
    if action == "rank":
        return call(action, terms=pair, op="or", rank=TOTAL + 1)
    if action == "locate":
        return call(action, terms=pair, ids=[0, 1, PAGE * 8, 0])
    if action in ("verify", "footprint"):
        return call(action, name="clay")
    if action == "raw":
        from hashlib import sha256

        with client.raw("clay") as response:
            client.mount("clay", "edge", 1)
            return dict(
                version=response.headers["X-Word-Version"],
                digest=sha256(response.read()).hexdigest(),
                current=call("verify", name="clay"),
            )
    if action in ("configure", "tune", "restore"):
        new = call("configure", epoch=1, mode="lean")
        if action == "configure":
            return new
        if action == "restore":
            return call("restore", epoch=2, target=1)
        return [
            call("footprint", name="clay"),
            call("tune", epoch=2, **ref),
            call("footprint", name="clay"),
        ]
    if action == "journal":
        try:
            client.mount("clay", "edge")
        except HTTPError as e:
            print(e.code, e.read().decode())
    return call(action)


if __name__ == "__main__":
    with local() as client:
        print(json.dumps(visit(client, sys.argv[1]), ensure_ascii=False))
