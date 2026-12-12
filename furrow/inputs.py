import re


class Rejection(Exception):
    def __init__(self, message, status=400):
        super().__init__(message)
        self.status = status


def number(value, low=0, high=2**63 - 1):
    if type(value) is not int or not low <= value <= high:
        raise Rejection(f"需要 {low} 至 {high} 范围内的整数")
    return value


def term(value):
    if not isinstance(value, str) or not re.fullmatch(r"[a-z][a-z0-9_-]{0,23}", value):
        raise Rejection("词名以小写字母开头，限 24 个小写字母、数字、横线或下划线")
    return value


def names(body):
    items = body.get("terms")
    if not isinstance(items, list) or not 1 <= len(items) <= 8:
        raise Rejection("请选择一至八个词")
    result = [term(t) for t in items]
    if len(set(result)) != len(result):
        raise Rejection("选词重复")
    return result
