"""Deterministic in-domain reducer for the card 0193 paper-model documents.

The predicate is supplied by the caller. It must be bounded and return whether
the particular difference still occurs. No compiler is imported or invoked.
"""
from copy import deepcopy
import json
from time import monotonic

from model import Caps, evaluate

OBSERVERS = ("ordinary", "linked-exact")
MAX_DOCUMENT_BYTES = 262_144
MAX_ATTEMPTS = 1_024
_MALFORMED = (KeyError, IndexError, TypeError, ValueError, AttributeError,
              RecursionError, OverflowError)


def document_bytes(document):
    # Output names and written order are part of the experiment.
    return json.dumps(document, ensure_ascii=False, separators=(",", ":"),
                      allow_nan=False).encode("utf-8", "strict")


def _descriptors(doc):
    return doc["context"]["descriptors"]


def _class_signature(doc, caps, allow_single_ground):
    """Keep each observer's original admitted/singleton-ground boundary."""
    result = []
    try:
        if _descriptors(doc)["profile"] not in {"a3a-pair", "a3b-pair", "b8-pair"}:
            return None
        for observer in OBSERVERS:
            out = evaluate(deepcopy(doc), observer, caps=caps, evidence=False)
            if out["status"] == "classified":
                result.append(("classified",))
            elif out["status"] == "pre-entry" and allow_single_ground:
                result.append(("pre-entry", out["report"]["category"], out["report"]["cause"]))
            else:
                return None
    except _MALFORMED:
        return None
    return tuple(result)


def _children(node):
    k = node[0]
    if k in ("local", "literal"):
        return ()
    if k in ("let", "get"):
        return node[1:]
    if k in ("call", "prim"):
        return node[2]
    if k == "tuple":
        return node[1]
    if k in ("case", "length"):
        return node[-1:]
    if k == "case_of":
        return (node[1], *(arm[1] for arm in node[3]),
                *((node[4],) if node[4] is not None else ()))
    raise ValueError("outside supported document syntax")


def _prune_sites(definition):
    sites = definition["sites"]
    todo = [definition["root"]] if "root" in definition else [r["body"] for r in definition["rules"]]
    kept = set()
    while todo:
        s = todo.pop()
        if s not in kept:
            kept.add(s)
            todo.extend(_children(sites[s]))
    definition["sites"] = {s: n for s, n in sites.items() if s in kept}


def _used_definitions(doc):
    program = doc["program"]
    defs = program["definitions"]
    todo, live = [program["entry"]], set()
    while todo:
        d = todo.pop()
        if d in live:
            continue
        live.add(d)
        todo.extend(n[1] for n in defs[d]["sites"].values() if n[0] == "call")
    return live


def _prune_pool(doc):
    pool = doc["pool"]
    q = list(doc["admissions"].values()) + doc["builtin_pool"]
    for d in doc["program"]["definitions"].values():
        q.extend(n[1] for n in d["sites"].values() if n[0] == "literal")
    if _descriptors(doc)["profile"] == "b8-pair":
        # B8 requires the supplied empty tuple and option.0(empty) even if not used.
        empty = [k for k, v in pool.items() if v == ["tuple", []]]
        q += empty
        q += [k for k, v in pool.items() if isinstance(v, list) and
              len(v) == 5 and v[:4] == ["case", "option", 2, 0] and v[4] in empty]
    kept = set()
    while q:
        label = q.pop()
        if label in kept:
            continue
        kept.add(label)
        value = pool[label]
        if not isinstance(value, list):
            continue
        if value[0] == "tuple":
            q.extend(value[1])
        elif value[0] == "case":
            q.append(value[4])
    doc["pool"] = {k: v for k, v in pool.items() if k in kept}


def _decrease(n, keep_positive=False):
    """A finite set: simplest small values and a logarithmic step."""
    low = int(keep_positive)
    return sorted({v for v in (low, 1, n // 2) if low <= v < n})


def _candidates(doc):
    prop = doc["program"]
    defs = prop["definitions"]
    dead = set(defs) - _used_definitions(doc)
    if dead:
        d = deepcopy(doc)
        d["program"]["definitions"] = {k: v for k, v in d["program"]["definitions"].items() if k not in dead}
        yield "drop all unreachable definitions", d
        # Useful if an intentional whole-program property requires one of them.
        for name in sorted(dead):
            d = deepcopy(doc)
            del d["program"]["definitions"][name]
            yield f"drop definition {name}", d
    d = deepcopy(doc)
    _prune_pool(d)
    if len(d["pool"]) < len(doc["pool"]):
        yield "drop unrooted catalogue entries", d
    # B8's originally bound reserved roots remain intact. PI 169 requires
    # the empty tuple and option none in the installed three-root closure.
    if doc["builtin_pool"] and _descriptors(doc)["profile"] != "b8-pair":
        d = deepcopy(doc)
        d["builtin_pool"] = []
        _prune_pool(d)
        yield "drop reserved catalogue roots", d
    decls = doc["declarations"]
    for index, name in enumerate(decls):
        d = deepcopy(doc)
        if isinstance(decls, dict):
            del d["declarations"][name]
        else:
            del d["declarations"][index]
        yield f"drop declaration {index}", d
    sched = doc["context"]["schedule"]
    if isinstance(sched, dict):
        d = deepcopy(doc)
        d["context"]["schedule"] = "no-external-interruption"
        yield "drop optional schedule", d
        for n in _decrease(sched["selection"][2], True):
            d = deepcopy(doc)
            d["context"]["schedule"]["selection"][2] = n
            yield f"decrease scheduled visit to {n}", d
    for n in _decrease(doc["selection"][2], True):
        d = deepcopy(doc)
        d["selection"][2] = n
        yield f"decrease selected visit to {n}", d
    for name, f in defs.items():
        for s, node in f["sites"].items():
            alternatives = [("child " + t, f["sites"][t]) for t in dict.fromkeys(_children(node))]
            if node[0] == "case_of" and node[4] is not None:
                alternatives.append(("fallback only", [*node[:3], [], node[4]]))
            if node[0] == "tuple" and node[1]:
                alternatives.append(("empty tuple", ["tuple", []]))
            if node[0] not in {"local", "literal"}:
                alternatives.extend(("literal " + k, ["literal", k]) for k in doc["pool"])
            for target, new in alternatives:
                d = deepcopy(doc)
                fd = d["program"]["definitions"][name]
                fd["sites"][s] = deepcopy(new)
                _prune_sites(fd)
                yield f"{name}.{s} -> {target}", d
        if "rules" in f and len(f["rules"]) >= 2:
            for i in range(len(f["rules"]) - 1, -1, -1):
                d = deepcopy(doc)
                fd = d["program"]["definitions"][name]
                del fd["rules"][i]
                _prune_sites(fd)
                yield f"drop {name} rule {i}", d
    for axis, value in doc["grant"].items():
        for n in _decrease(value):
            d = deepcopy(doc)
            d["grant"][axis] = n
            yield f"decrease {axis} to {n}", d
    for k, v in doc["pool"].items():
        if type(v) is int:
            ns = _decrease(v)
        elif v[0] == "natural":
            n = int(v[2][::-1], 2)
            ns = sorted({n, *_decrease(n)})
        else:
            continue
        for n in ns:
            d = deepcopy(doc)
            d["pool"][k] = n
            yield f"rewrite natural {k} to {n}", d


def shrink(document, predicate, *, max_attempts=80, caps=Caps(),
           allow_single_ground=False, deadline=None):
    """Return the original or a validated, smaller witness and a bounded log.

    Attempts count every generated candidate, even duplicate/not smaller or
    invalid; predicate_calls includes the initial test. At most max_attempts
    candidate attempts and max_attempts + 1 predicate calls occur. Degree of
    minimality: a fixpoint is over the deterministic candidates above only.
    Deadline, if supplied, is in time.monotonic() units and checked between
    operations; bound a blocking predicate separately.
    """
    if type(max_attempts) is not int or not 0 <= max_attempts <= MAX_ATTEMPTS:
        raise ValueError("max_attempts must be an integer in 0..1024")
    current = document
    result = {"document": current, "initial_bytes": None, "final_bytes": None,
              "attempts": 0, "max_attempts": max_attempts, "predicate_calls": 0,
              "invalid_candidates": 0, "duplicates_or_not_smaller": 0,
              "predicate_rejections": 0, "reductions": [], "stop": None,
              "admission_class": None}

    def done(why):
        result["stop"] = why
        result["document"] = current
        return result

    def timed():
        return deadline is not None and monotonic() >= deadline

    def probe(d):
        result["predicate_calls"] += 1
        return bool(predicate(deepcopy(d)))

    if timed():
        return done("deadline")
    try:
        before = document_bytes(current)
        if len(before) <= MAX_DOCUMENT_BYTES:
            current = deepcopy(current)
    except _MALFORMED:
        return done("invalid-initial")
    result.update(initial_bytes=len(before), final_bytes=len(before))
    if len(before) > MAX_DOCUMENT_BYTES:
        return done("input-byte-cap")
    sig = _class_signature(current, caps, allow_single_ground)
    if sig is None:
        return done("invalid-initial")
    result["admission_class"] = sig
    desc = _descriptors(current)
    if timed():
        return done("deadline")
    if not probe(current):
        return done("initial-predicate-false")

    seen = {before}
    while result["attempts"] < max_attempts:
        any_reduction = False
        candidates = iter(_candidates(current))
        while result["attempts"] < max_attempts:
            if timed():
                return done("deadline")
            try:
                edit, candidate = next(candidates)
            except StopIteration:
                return done("transform-fixpoint")
            result["attempts"] += 1
            after = document_bytes(candidate)
            if len(after) >= len(before) or after in seen:
                result["duplicates_or_not_smaller"] += 1
                continue
            seen.add(after)
            if _descriptors(candidate) != desc or _class_signature(candidate, caps, allow_single_ground) != sig:
                result["invalid_candidates"] += 1
                continue
            if timed():
                return done("deadline")
            if not probe(candidate):
                result["predicate_rejections"] += 1
                continue
            result["reductions"].append(
                {"edit": edit, "bytes_before": len(before), "bytes_after": len(after)})
            result["final_bytes"] = len(after)
            current, before = candidate, after
            any_reduction = True
            break
        if not any_reduction:
            return done("attempt-cap")
    return done("attempt-cap")
