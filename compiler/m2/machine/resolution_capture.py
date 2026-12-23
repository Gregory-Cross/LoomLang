"""Dormant capture of one resolution, optionally consumed by calls lowering. No validation or custody is implied."""
from dataclasses import dataclass
from types import MappingProxyType
import hashlib
import json
import re


def _check(ok, reason):
    if not ok:
        raise ValueError(reason)


@dataclass(frozen=True)
class Capture:
    start: bytes
    resolution: bytes
    definitions: tuple
    nodes: tuple
    dependency_order: tuple
    # Internal definition order. Each row holds its original key interval
    # and then the original key intervals of its sites in internal order.
    coordinates: tuple

    def resolution_link(self):
        return dict(role="resolution", path="resolution.json", bytes=len(self.resolution),
                    sha256=hashlib.sha256(self.resolution).hexdigest())


def _members(raw, data):
    """Walk already decoded, unique, unescaped JSON in lockstep with its key tokens."""
    tokens = re.finditer(rb'("[^"\\]*")([ \t\r\n]*:)?', raw)
    keys = (token for token in tokens if token[2] is not None)
    stack = [iter(((None, None, data),))]
    while stack:
        row = next(stack[-1], None)
        if row is None:
            stack.pop()
            continue
        owner, key, value = row
        if key is not None:
            match = next(keys, None)
            _check(match is not None and match[1][1:-1] == key.encode("utf-8"), "key alignment")
            yield owner, key, value, match.span(1)
        if type(value) is dict:
            stack.append(iter(_items(value)))
        elif type(value) is list:
            stack.append(((None, None, child) for child in value))
    _check(next(keys, None) is None, "surplus key")


def _items(obj):
    for key, value in obj.items():
        yield obj, key, value


# The forms that a site can have. An analysis has arms in an array of arrays.
E2_FORMS = ("let", "literal", "local", "call", "tuple")
FORMS = {"a2-pair": E2_FORMS, "a2-tuple-pair": E2_FORMS, "a3a-pair": (*E2_FORMS, "prim", "get", "length", "case")}
FORMS["a3b-pair"] = (*FORMS["a3a-pair"], "case_of")


def _frozen(value):
    return tuple(map(_frozen, value)) if type(value) is list else value


def freeze_sites(sites, trace):
    """Validated syntax: a site is an array of atoms and of arrays of site names, and an analysis has one more level."""
    frozen = {}
    for key, value in sites.items():
        row = _frozen(value)
        frozen[key] = row
        if trace is not None:
            trace.sites[id(row)] = trace.sites.pop(id(value))
    result = MappingProxyType(frozen)
    if trace is not None:
        trace.functions[id(result)] = trace.functions[id(sites)]
        trace.owners[id(result)] = id(sites)
    return result


class Trace:
    """Private per-invocation construction state. Hold decoded objects until freeze."""

    def __init__(self, raw, data):
        _check(type(raw) is bytes and b"\\" not in raw, "unescaped original bytes required")
        _check(not {"format", "observer", "subject"}.intersection(data), "original start required")
        forms = FORMS.get(data["context"]["descriptors"]["profile"])
        _check(forms is not None, "capture profile")
        definitions = data["program"]["definitions"]
        _check(type(definitions) is dict and len(definitions) > 1, "multi-definition capture only")
        self.raw = raw
        self.data = data
        self.functions = {}
        self.owners = {}
        self.sites = {}
        self.assigned = {}
        for obj, key, value, span in _members(raw, data):
            if obj is definitions:
                _check(type(value) is dict and type(value.get("sites")) is dict, "definition")
                token = id(value["sites"])
                self.functions[token] = (len(self.functions), key, tuple(value["parameters"]), span)
            elif id(obj) in self.functions:
                _check(type(value) is list and value and value[0] in forms, "unsupported capture form")
                self.sites[id(value)] = (id(obj), key, span)
        _check(len(self.functions) == len(definitions), "definition coverage")
        for fn in definitions.values():
            for ordinal, item in enumerate(fn["sites"].values()):
                self.sites[id(item)] += (ordinal,)

    def assign(self, owner, number, item):
        _check(number not in self.assigned, "duplicate assignment")
        self.assigned[number] = (owner, self.sites[id(item)])

    def freeze(self, written, definitions, nodes, order):
        _check(len(self.assigned) == len(self.sites) == len(nodes) - 1, "assignment coverage")
        records, coordinates = [], []
        for owner, (source, definition) in enumerate(zip(written, definitions, strict=True)):
            token = id(source.sites)
            dp, name, params, span = self.functions[token]
            _check(name == definition.name and params == source.parameters, "definition identity")
            local = {number: k for k, number in enumerate(definition.sites)}
            sites, positions = [], []
            for number in definition.sites:
                actual, (parent, key, interval, sp) = self.assigned[number]
                node = nodes[number]
                _check(parent == self.owners[token] and actual == owner == node.definition and key == node.occ,
                       "site identity")
                args = [local[i] for i in node.args]
                if node.op == "local":
                    binder = nodes[node.binder_site]
                    form = (["local", "param", node.binding] if not node.binder_site
                            else ["local", "let", local[node.binder_site]] if binder.op == "let"
                            else ["local", "arm", local[node.binder_site], binder.binders.index(node.binding)])
                elif node.op == "literal":
                    form = ["literal", node.literal]
                elif node.op == "tuple":
                    form = ["tuple", args]
                elif node.op == "call":
                    form = ["call", node.callee, args]
                elif node.op == "analysis":
                    # The subject, the choice, each arm with its number, and a list with the else or without one.
                    count = len(node.alternatives)
                    _check(len(node.choice) == 1 and len(node.binders) == count and len(args) - 1 - count in (0, 1), "analysis form")
                    form = ["case_of", args[0], *node.choice, [[j, body] for j, body in zip(node.alternatives, args[1:])], args[1 + count:]]
                else:
                    _check(node.op in ("let", "add", "sub", "compare", "get", "length", "case") and (node.op == "case") == (len(node.choice) == 2)
                           and len(args) == (1 if node.op in ("length", "case") else 2), "capture form")
                    form = [node.op, *node.choice, *args]
                sites.append([sp, key, form])
                positions.append(interval)
            records.append([dp, name, params, local[definition.root], sites])
            coordinates.append((span, tuple(positions)))
        wire = json.dumps([0, records], ensure_ascii=False, separators=(",", ":")).encode() + b"\n"
        return Capture(self.raw, wire, definitions, nodes, order, tuple(coordinates))
