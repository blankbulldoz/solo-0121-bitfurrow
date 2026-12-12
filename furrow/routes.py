from uuid import uuid4
from .catalog import Catalog
from .edition import publish, remove
from .journal import Journal
from .inspection import footprint, verify
from .physical import memory
from .tuning import configure, tune
from .search import query
from .probes import locate
from .inputs import Rejection


class Service:
    def __init__(self):
        self.catalog = Catalog()
        self.instance = uuid4().hex
        self.journal = Journal()

    def handle_action(self, action, body):
        c = self.catalog
        if action == "state":
            return dict(instance=self.instance, **c.snapshot())
        if action == "memory":
            return dict(instance=self.instance, **memory())
        if action == "journal":
            return self.journal.read()
        if action == "restore":
            return configure(c, body, True)
        if action == "rank":
            return query(c, body, True)
        routes = dict(
            publish=publish,
            remove=remove,
            configure=configure,
            tune=tune,
            search=query,
            locate=locate,
            footprint=footprint,
            verify=verify,
        )
        if action not in routes:
            raise Rejection("无此操作", 404)
        return routes[action](c, body)
