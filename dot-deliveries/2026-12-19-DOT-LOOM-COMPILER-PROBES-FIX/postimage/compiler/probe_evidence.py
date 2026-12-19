"""Evidence gates for the reader and checker wrappers, not their OCaml probes."""
from hashlib import sha256


def source_binding(path, intended):
    if intended is None:
        return {"file": path.name, "bytes": None, "sha256": None}
    return {"file": path.name, "bytes": len(intended), "sha256": sha256(intended).hexdigest()}


def verify_sources(directory, bindings):
    """Confirm the independently materialized fixtures at a launch boundary."""
    for name, binding in bindings.items():
        path = directory / binding["file"]
        size = binding["bytes"]
        if size is None:
            if path.exists():
                raise ValueError("unexpected staged source for " + name)
            continue
        digest = sha256()
        count = 0
        with path.open("rb") as source:
            while data := source.read(min(65536, size - count + 1)):
                count += len(data)
                if count > size:
                    break
                digest.update(data)
        if count != size or digest.hexdigest() != binding["sha256"]:
            raise ValueError("staged source differs from intended bytes for " + name)


def checked_answers(compare, rows, expected, actual):
    code, comparison = compare(rows, expected, actual)
    exact = expected.read_bytes() == actual.read_bytes()
    comparison["answer_bytes_exact"] = exact
    if code == 0 and not exact:
        comparison["error"] = "answer bytes differ"
        return 1, comparison
    return code, comparison
