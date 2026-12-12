from .inputs import term, number
from .pages import apply


def configure(c, body, restore=False):
    with c.writer, c.lock:
        return c.policy.change(body, restore)


def tune(c, body):
    name = term(body.get("name"))
    with c.writer:
        with c.lock:
            c.policy.check(body)
            item = c.match(name, number(body.get("expected"), 1))
            goal = c.policy.current
        touched = apply(item.area, item.used, goal["mode"])
        with c.lock:
            item.policy = goal
            return dict(empty_pages=touched, **item.describe())
