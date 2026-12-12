"""对隔离实例进行一轮有界的检索与换档，输出可复核的现场读数。"""

import hashlib, json, sys, time, math, threading
from concurrent.futures import ThreadPoolExecutor
from examples import Client, local


def traffic(c, kind="cluster", rounds=24):
    words = ["field" + str(i) for i in range(8)]
    for t in words:
        c.mount(t, kind)
    c.mount("marker", "scatter")
    c.mount("full", "solid")
    cue = threading.Barrier(3)
    start = time.monotonic()

    def elapsed():
        return round((time.monotonic() - start) * 1000, 2)

    def stage(label):
        state = c.call("state")
        mem = c.call("memory")
        return dict(
            point=label,
            ms=elapsed(),
            instance=mem["instance"],
            pid=mem["pid"],
            anon=mem["kib"]["Anonymous"],
            faults=mem["minor"],
            readers=sum(x["readers"] for x in state["draining"]),
            pages=c.call("footprint", name=words[0]),
            epoch=state["policy"]["epoch"],
        )

    def query_loop(op):
        rows = []
        cue.wait()
        for _ in range(rounds):
            begin = elapsed()
            out = c.call("search", terms=["field0", "marker"], op=op)
            rows.append([begin, elapsed(), out["versions"]["field0"], out["count"]])
        latency = sorted(round(b - a, 2) for a, b, *_ in rows)
        return dict(op=op, p95=latency[math.ceil(len(rows) * 0.95) - 1], rows=rows)

    states = [stage("start")]
    with ThreadPoolExecutor(2) as pool, c.raw("field0") as stream:
        jobs = [pool.submit(query_loop, op) for op in ("and", "minus")]
        cue.wait()
        time.sleep(0.025)
        epoch = c.call("configure", mode="lean", epoch=states[0]["epoch"])["epoch"]
        states.append(stage("configured"))
        versions = {x["name"]: x["version"] for x in c.call("state")["terms"]}
        for t in words:
            c.call("tune", name=t, expected=versions[t], epoch=epoch)
        states.append(stage("applied"))
        phase = c.mount("field0", "edge", versions["field0"])
        states.append(stage("replaced"))
        old = dict(
            version=stream.headers["X-Word-Version"],
            sha=stream.headers["X-Word-SHA256"],
            actual=hashlib.sha256(stream.read()).hexdigest(),
        )
        results = [job.result() for job in jobs]
    states.append(stage("end"))
    return dict(kind=kind, states=states, download=old, new=phase, queries=results)


if __name__ == "__main__":
    kind = sys.argv[1] if len(sys.argv) > 1 else "cluster"
    if len(sys.argv) > 2:
        result = traffic(Client(sys.argv[2]), kind)
    else:
        with local() as c:
            result = traffic(c, kind)
    print(json.dumps(result))
