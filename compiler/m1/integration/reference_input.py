"""Byte reader for the reference interchange grammar, with exact decimal naturals."""
import re


class Natural(bytes):
    """A canonical, unquoted ASCII decimal token."""


class Refusal(ValueError):
    def __init__(self, reason, offset, path):
        super().__init__(reason)
        self.reason = reason
        self.offset = offset
        self.path = "".join("/" + str(part).replace("~", "~0").replace("/", "~1") for part in path)


_LAYOUT = re.compile(rb"[ \t\r\n]*")
_ASCII_TEXT = re.compile(rb'[\x20-\x21\x23-\x5b\x5d-\x7f]+')
_DIGITS = re.compile(rb"[0-9]+")
OPEN_CONTAINERS = 64


class Reader:
    def __init__(self, raw, *, node_budget=None):
        self.raw = raw
        self.pos = 0
        self.node_budget = node_budget

    def charge_node(self):
        if self.node_budget is not None:
            next(self.node_budget)

    def peek(self):
        return self.raw[self.pos] if self.pos < len(self.raw) else -1

    def take(self, byte):
        if self.peek() != byte:
            return False
        self.pos += 1
        return True

    def skip(self):
        self.pos = _LAYOUT.match(self.raw, self.pos).end()

    def fail(self, reason, path):
        raise Refusal(reason, self.pos, path)

    def natural(self, path, leading_zero):
        start = self.pos
        self.pos += 1
        if self.raw[start] == 48 and 48 <= self.peek() <= 57:
            self.fail(leading_zero, path)
        digits = _DIGITS.match(self.raw, self.pos)
        if digits:
            self.pos = digits.end()
        return Natural(self.raw[start:self.pos])

    def scalar(self, path, lead):
        if not 0xc2 <= lead <= 0xf4:
            self.fail("invalid UTF-8", path)
        self.pos += 1
        width = 2 if lead < 0xe0 else 3 if lead < 0xf0 else 4
        low = {0xe0: 0xa0, 0xf0: 0x90}.get(lead, 0x80)
        high = {0xed: 0x9f, 0xf4: 0x8f}.get(lead, 0xbf)
        for _ in range(width - 1):
            if not low <= self.peek() <= high:
                self.fail("invalid UTF-8", path)
            self.pos += 1
            low, high = 0x80, 0xbf

    def string(self, path):
        if not self.take(34):
            self.fail("expected '\"'", path)
        start = self.pos
        while self.pos < len(self.raw):
            lead = self.peek()
            if self.take(34):
                return self.raw[start:self.pos - 1].decode("utf-8")
            if lead == 92:
                self.fail("escape sequences are not accepted", path)
            if lead < 32:
                self.fail("control byte in a string", path)
            if lead < 128:
                self.pos = _ASCII_TEXT.match(self.raw, self.pos).end()
            else:
                self.scalar(path, lead)
        self.fail("unterminated string", path)

    def value(self, path):
        self.skip()
        lead = self.peek()
        if lead in (91, 123):
            if len(path) >= OPEN_CONTAINERS:
                self.fail("nesting bound reached (reader tool limit)", path)
            self.charge_node()
            self.pos += 1
            self.skip()
            if lead == 91:
                items = []
                if self.take(93):
                    return items
                while True:
                    child = (*path, len(items))
                    items.append(self.value(child))
                    self.skip()
                    if self.take(93):
                        return items
                    if not self.take(44):
                        self.fail("expected ',' or ']'", child)
            fields = {}
            if self.take(125):
                return fields
            while True:
                self.skip()
                name = self.string(path)
                child = (*path, name)
                if name in fields:
                    raise Refusal("repeated member " + name, self.pos - 1, child)
                self.skip()
                if not self.take(58):
                    self.fail("expected ':'", child)
                fields[name] = self.value(child)
                self.skip()
                if self.take(125):
                    return fields
                if not self.take(44):
                    self.fail("expected ',' or '}'", child)
        if lead == 34:
            value = self.string(path)
        elif 48 <= lead <= 57:
            value = self.natural(path, "noncanonical natural")
        elif lead == 110:
            for byte in b"null":
                if not self.take(byte):
                    self.fail("expected null", path)
            value = None
        else:
            self.fail("unexpected byte", path)
        self.charge_node()
        return value

    def document(self):
        value = self.value(())
        self.skip()
        if self.pos != len(self.raw):
            self.fail("trailing bytes", ())
        return value

    def standalone_natural(self):
        if not self.raw:
            self.fail("empty", ())
        if not 48 <= self.peek() <= 57:
            self.fail("non-digit", ())
        value = self.natural((), "leading zero")
        if self.pos != len(self.raw):
            self.fail("non-digit", ())
        return value


def encode(value, *, sorted_keys=False):
    """Emit a reader value. The grammar excludes every character needing an escape."""
    def chunks(item):
        if isinstance(item, Natural):
            yield item
        elif isinstance(item, str):
            yield b'"' + item.encode("utf-8") + b'"'
        elif item is None:
            yield b"null"
        elif isinstance(item, list):
            yield b"["
            for i, child in enumerate(item):
                if i:
                    yield b","
                yield from chunks(child)
            yield b"]"
        elif isinstance(item, dict):
            yield b"{"
            for i, key in enumerate(sorted(item) if sorted_keys else item):
                if i:
                    yield b","
                yield from chunks(key)
                yield b":"
                yield from chunks(item[key])
            yield b"}"
        else:
            raise TypeError("outside the reference value grammar")
    return b"".join(chunks(value))
