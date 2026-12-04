"""Budget a single ordered sequence of complete candidates."""


from record_units import UNITS, incomplete_field


class GateError(Exception):
    def __init__(self, status, check, **evidence):
        self.record = {"status": status, "check": check, **evidence}
        super().__init__(check)


def frontier(items, limit, check, *, location=None, missing=None):
    """Read one candidate, charge it, then let the caller examine it before advancing.

    The provider yields only a complete candidate. It ends at EOF and raises
    GateError at unreadable data. A caller can return or break on a match.
    """
    if type(limit) is not int or limit < 0:
        raise ValueError("invalid frontier limit")
    spec = UNITS.get(check)
    source = iter(items)
    index = 0
    while True:
        try:
            item = next(source)
            if spec is not None and spec.kind != "atom":
                missing_field = incomplete_field(spec, check, item)
                if missing_field is not None:
                    details = {"field": missing_field}
                    if check == "build command count":
                        details["command"] = index
                    raise GateError("INCOMPLETE", spec.error, **details)
        except StopIteration:
            if missing:
                where = location(index) if location else {}
                raise GateError("INCOMPLETE", missing, index=index, **where)
            return
        except GateError as fault:
            fault.record.setdefault("index", index)
            if location:
                for key, value in location(index).items():
                    fault.record.setdefault(key, value)
            raise
        if index == limit:
            where = location(index) if location else {}
            raise GateError("CAPPED", check, index=index, actual=index+1, limit=limit, **where)
        yield item
        index += 1
