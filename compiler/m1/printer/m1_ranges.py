"""Attach source roles and generated C symbols to byte intervals in the print map."""
import re


def declarations(source):
    """Partition this closed emitter dialect at its top-level C definitions."""
    starts = []
    for match in re.finditer(rb"^(?:static |typedef |m1_status m1_program_run\()", source, re.MULTILINE):
        start = match.start()
        line = source[start:source.index(b"\n", start)]
        if line == b"typedef struct {":
            name = re.search(rb"^} (printed_[a-z_]+);$", source[start:], re.MULTILINE)
        else:
            name = re.search(rb"\b((?:printed_|loom_m1_|m1_program_run)[a-zA-Z_0-9]*)\s*[\[=(]", line)
        if name is None:
            raise ValueError("unknown top-level printer declaration")
        starts.append((start, name[1].decode("ascii")))
    return [(start, starts[i+1][0] if i+1 < len(starts) else len(source), symbol)
            for i, (start,symbol) in enumerate(starts)]


def annotate(mapping, form, source):
    intervals = declarations(source)

    def visit(value, path):
        # The same interval may describe an instruction and its owner's acquisition.
        # Each path gets its own annotation, including when a parent container is shared.
        if isinstance(value, list):
            return [visit(item, [*path, str(index)]) for index, item in enumerate(value)]
        if not isinstance(value, dict):
            return value
        if "start" not in value or "end" not in value:
            return {key: visit(item, [*path, key]) for key, item in value.items()}
        start, end = value["start"], value["end"]
        if not 0 <= start < end <= len(source):
            raise ValueError("map interval outside program.c")
        symbols = [symbol for left,right,symbol in intervals if start < right and left < end]
        if not symbols:
            raise ValueError("map interval outside the generated declarations")
        return {**value, "artifact": "program.c", "role": "/".join(path), "symbols": symbols}

    for key, value in mapping.items():
        mapping[key] = visit(value, [key])
    rows = {(r["definition"],r["instruction"]):r for r in mapping["instructions"]}
    for definition, arity, instructions, ret in form["defs"]:
        producers = {}
        for i, command in enumerate(instructions):
            row = rows[definition,i]
            origin = row["origin"]
            owner, site, opcode, path = form["origins"][origin]
            row["site"] = site
            row["child_position"] = path[-1][2] if path else None
            if opcode != "entry":
                producers[command[1]] = origin
        # Return moves the existing owner. It has no separately priced origin.
        row = rows[definition,len(instructions)]
        row.update(origin=None, child_position=None, value_origin=producers[ret[1]], site=None)
