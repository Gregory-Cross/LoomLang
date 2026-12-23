#!/usr/bin/env python3
"""Independent D1 decoder, based only on the supplied frame description."""
import base64
import copy
import json
import sys

MISSING = object()


def require(predicate, reason):
    if not predicate:
        raise ValueError(reason)


def rebuild(previous, patch):
    if patch is None:
        require(previous is not MISSING, "copy needs an object")
        return copy.deepcopy(previous)

    require(isinstance(patch, list) and patch, "invalid patch")
    op = patch[0]
    if op == "v":
        require(len(patch) == 2, "replacement shape")
        return copy.deepcopy(patch[1])
    if op == "o":
        require(len(patch) == 3 and type(previous) is dict, "dictionary patch")
        removed, changes = patch[1:]
        require(type(removed) is list and type(changes) is list, "object operands")
        obj = copy.deepcopy(previous)
        for key in removed:
            require(type(key) is str and key in obj, "removed key absent")
            del obj[key]
        for change in changes:
            require(type(change) is list and len(change) == 2, "object change")
            key, subpatch = change
            require(type(key) is str, "object key")
            obj[key] = rebuild(obj.get(key, MISSING), subpatch)
        return obj
    if op == "a":
        require(len(patch) == 4 and type(previous) is list, "array patch")
        length, changes, suffix = patch[1:]
        require(type(length) is int and length >= 0, "invalid array length")
        require(type(changes) is list and type(suffix) is list, "array operands")
        arr = copy.deepcopy(previous[:length])
        for change in changes:
            require(type(change) is list and len(change) == 2, "array change")
            index, subpatch = change
            require(type(index) is int and 0 <= index < len(arr), "array index")
            arr[index] = rebuild(arr[index], subpatch)
        arr.extend(copy.deepcopy(suffix))
        require(len(arr) == length, "array result length")
        return arr
    raise ValueError("unknown patch")


def decode(frames):
    previous = MISSING
    for expected, frame in enumerate(frames, 1):
        require(type(frame) is list and len(frame) == 4, "frame shape")
        version, i, predecessor, patch = frame
        require(version == "D1" and type(i) is int and i == expected
                and type(predecessor) is int and predecessor == i-1, "frame chain")
        if type(patch) is list and patch and patch[0] == "raw":
            require(len(patch) == 2 and type(patch[1]) is str, "raw shape")
            line = base64.b64decode(patch[1], validate=True)
            previous = MISSING
        else:
            previous = rebuild(previous, patch)
            line = (json.dumps(previous, ensure_ascii=False, separators=(",", ":"),
                               allow_nan=False) + "\n").encode("utf-8")
        yield line


def main():
    for line in decode(json.loads(line) for line in sys.stdin):
        sys.stdout.buffer.write(line)


if __name__ == "__main__":
    main()
