"""Compile exact staged bytes and translate the resulting typed-tree locations."""
from bisect import bisect_left, bisect_right
from contextlib import nullcontext
import hashlib
import os
from pathlib import Path
import re
import subprocess
from tempfile import mkdtemp, TemporaryDirectory


STATE_LIMIT = 845_297
DEFAULT_ROOT = Path(r"C:\LoomBuild\toolchains\ocaml-check-20261117-1500")
HELPER = Path(__file__).with_name("guard_tree.ml").resolve()
USES = {"ignore-argument", "wildcard-binding", "sequence-statement",
        "unread-binding", "only-discarded-reads"}


class StateLimit(ValueError):
    def __init__(self, counter, count, detail=None):
        self.counter = counter
        self.count = count
        message = f"CAPPED {counter.replace('_', ' ')}"
        super().__init__(message if detail is None else f"{message} in {detail}")


def check_state_count(counts, counter, count, detail=None):
    if counts is not None:
        counts[counter] = max(count, counts.get(counter, 0))
    if count >= STATE_LIMIT:
        raise StateLimit(counter, count, detail)


def compile_tree(inputs, ocaml_root):
    root = Path(ocaml_root or os.environ.get("LOOM_OCAML_TOOLCHAIN") or DEFAULT_ROOT).resolve()
    bin_dir = root / "ocaml" / "bin"
    lib = root / "ocaml" / "lib" / "ocaml"
    compiler_libs = lib / "compiler-libs"
    names = sorted(inputs)
    if not 0 < len(names) <= 18 or any(not re.fullmatch(r"[a-z][a-z0-9_]*\.mli?", name) for name in names):
        raise ValueError("invalid compilation unit list")
    # Explicit scratch belongs to the caller. The system-temp default is transient.
    parent = os.environ.get("LOOM_GATE_SCRATCH")
    storage = (nullcontext(mkdtemp(prefix="typed-gate-", dir=parent)) if parent else
               TemporaryDirectory(prefix="typed-gate-"))
    with storage as workspace:
        directory = Path(workspace).resolve()
        for name in names:
            (directory / name).write_bytes(inputs[name])
        env = {key: os.environ[key] for key in ("SystemRoot", "WINDIR") if key in os.environ}
        env.update(OCAMLLIB=str(lib), TEMP=str(directory), TMP=str(directory),
                   PATH=os.pathsep.join(map(str, (bin_dir, root / "msys64/mingw64/bin",
                   Path(env.get("SystemRoot", r"C:\Windows")) / "System32"))))

        def run(command, step):
            try:
                proc = subprocess.run(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                      stdin=subprocess.DEVNULL, cwd=directory, env=env, timeout=60)
            except subprocess.TimeoutExpired as error:
                raise ValueError(f"CAPPED OCaml {step} time") from error
            if proc.returncode:
                detail = proc.stderr.decode("utf-8", errors="replace").strip()[:2000]
                reached = re.fullmatch(r"CAPPED\t(typed_traversal|typed_inventory)\t([0-9]+)", detail)
                if step == "typed tree" and proc.returncode == 2 and reached:
                    counter, observed = reached.groups()
                    if int(observed) == STATE_LIMIT:
                        raise StateLimit(counter, int(observed))
                prefix = "CAPPED" if "CAPPED" in detail else "refused"
                raise ValueError(f"{prefix} OCaml {step} (exit {proc.returncode}): {detail}")
            return proc.stdout

        order = run([bin_dir / "ocamldep.exe", "-sort", *names], "dependency order").decode("ascii").split()
        if sorted(order) != names:
            raise ValueError("incomplete compilation order")
        run([bin_dir / "ocamlc.exe", "-w", "-a", "-bin-annot", "-bin-annot-occurrences",
             "-c", *order], "type check")
        return run([bin_dir / "ocaml.exe", "-noinit", "-noprompt", "-I", compiler_libs,
                    compiler_libs / "ocamlcommon.cma", HELPER, str(STATE_LIMIT), *order], "typed tree")


def parse_all(inputs, ocaml_root=None, providers=None, coverage=None, unresolved=None, extras=None,
              *, state_counts=None):
    lines = compile_tree(inputs, ocaml_root).decode("ascii").splitlines()
    check_state_count(state_counts, "typed_response_lines", len(lines))
    if not lines:
        raise ValueError("CAPPED or incomplete compiler tree response")
    end = lines.pop().split("\t")
    if len(end) != 3 or end[:2] != ["END", str(len(inputs))] or int(end[2]) < 0:
        raise ValueError("incomplete compiler tree response")
    check_state_count(state_counts, "typed_traversal", int(end[2]))
    calls = set()
    findings = {}
    unproven = {}
    references = {}
    for line in lines:
        tag, file, at, *details = line.split("\t")
        key = file, int(at)
        if file not in inputs or not (tag == "A" and key[1] == 0 or 0 <= key[1] < len(inputs[file])):
            raise ValueError("compiler location outside the supplied source")
        if tag == "A" and key[1] == 0 and len(details) == 8:
            counts = tuple(map(int, details))
            if any(value < 0 for value in counts):
                raise ValueError("invalid generic inventory counts")
            check_state_count(state_counts, "typed_inventory", max(counts), file)
            if coverage is not None:
                if file in coverage:
                    raise ValueError("repeated generic inventory")
                coverage[file] = counts
        elif tag in {"M", "D", "Z", "S", "L", "Y"}:
            if tag == "M" and len(details) == 1 and key[1] < int(details[0]) <= len(inputs[file]):
                record = int(details[0])
            elif tag == "L" and len(details) == 2 and key[1] < int(details[0]) <= len(inputs[file]):
                record = (int(details[0]), details[1])
            elif tag == "D" and len(details) == 3 and details[0] in inputs:
                owner, first, last = details
                first, last = int(first), int(last)
                if not 0 <= first < last <= len(inputs[owner]):
                    raise ValueError("consumer definition outside source")
                record = (owner, first, last)
            elif tag == "Z" and details in (["bound"], ["unresolved"]):
                record = details[0]
            elif tag in {"S", "Y"} and not details:
                record = True
            else:
                raise ValueError("invalid consumer or parsed payload record")
            if extras is not None:
                extras.append((tag, key, record))
        elif tag == "Q" and len(details) == 1:
            end_offset = int(details[0])
            if not key[1] < end_offset <= len(inputs[file]):
                raise ValueError("unresolved occurrence outside staged source")
            if unresolved is not None:
                unresolved[file].append((key[1], end_offset))
        elif tag == "P" and len(details) == 1:
            end_offset = int(details[0])
            if not key[1] < end_offset <= len(inputs[file]):
                raise ValueError("provider outside staged source")
            if providers is not None:
                providers[file].append(hashlib.sha256(inputs[file][key[1]:end_offset]).hexdigest())
        elif tag == "I" and len(details) == 1 and key not in references and details[0] in {
                "guard-typed-reference", "unresolved-guard-identity", "guard-value-reference", "indirect-guard-application",
                "possible-guard-value-reference", "partial-guard-application", "guard-module-reference",
                "guard-constructor-reference", "guard-record-field-reference"}:
            references[key] = details[0]
        elif tag == "C" and not details and key not in calls:
            calls.add(key)
        elif tag == "F" and len(details) >= 2 and details[0] in USES and key in calls and key not in findings:
            findings[key] = details[0], tuple(map(int, details[1:]))
        elif tag in {"U", "E"} and details and (key in calls) == (tag == "U") and key not in unproven:
            reason, *locations = details
            if reason not in {"function-argument", "other-expression", "match-without-boolean-test",
                              "other-binding-pattern", "wildcard-binding", "ignore-argument",
                              "sequence-statement", "unread-binding", "exported-binding",
                              "cyclic-binding", "binding-with-unproven-read", "partial-guard-application",
                              "escaping-guard-function", "eager-fold-default",
                              "partial-call-without-full-call", "tuple-column-with-refutable-sibling"}:
                raise ValueError("unexpected unproven consumer reason")
            sites = []
            for location in locations:
                unit, number = location.rsplit(":", 1)
                offset = int(number)
                if unit not in inputs or not 0 <= offset < len(inputs[unit]):
                    raise ValueError("binding reader outside staged source")
                sites.append((unit, offset))
            unproven[key] = reason, sites
        else:
            raise ValueError(f"unexpected compiler tree response {line[:180]!r}")
    if coverage is not None and set(coverage) != set(inputs):
        raise ValueError("incomplete generic inventory")
    return calls, findings, unproven, references


def parse(inputs, ocaml_root=None):
    return parse_all(inputs, ocaml_root)[:3]


class Locations:
    def __init__(self, raw, unit):
        self.raw = raw
        self.unit = unit
        self.starts = [0] + [i + 1 for i, byte in enumerate(raw) if byte == 10]
        self.positions = [(token.line, token.column) for token in unit.tokens]

    def token(self, offset, sink=False):
        if not 0 <= offset < len(self.raw):
            raise ValueError("compiler evidence outside staged source")
        line = bisect_right(self.starts, offset)
        column = len(self.raw[self.starts[line - 1]:offset].decode("utf-8")) + 1
        index = bisect_left(self.positions, (line, column))
        if (index >= len(self.positions) or
                (self.positions[index] != (line, column) and not (sink and self.unit.text(index) == ";"))):
            raise ValueError(f"unmapped compiler evidence at {self.unit.name}:{line}:{column}")
        return index


def findings(inputs, units, ocaml_root=None, *, state_counts=None):
    coverage = {}
    providers = {f: u.guard_providers for f, u in units.items()}
    unresolved = {f: u.unresolved_occurrences for f, u in units.items()}
    extras = []
    calls, rows, unproven, references = parse_all(inputs, ocaml_root, providers, coverage, unresolved, extras,
                                                  state_counts=state_counts)
    for name, counts in coverage.items():
        units[name].typed_counts = counts
    locations = {file: Locations(raw, units[file]) for file, raw in inputs.items()}
    result = []
    for file, at in calls:
        units[file].typed_calls.add(locations[file].token(at))
    fingerprints = {}
    literals = {}
    named_payloads = set()
    for tag, (file, offset), record in extras:
        unit = units[file]
        if tag == "M":
            continue
        if tag == "L":
            literals.setdefault(file, []).append((offset, *record))
            continue
        root = locations[file].token(offset)
        if tag == "Y":
            named_payloads.add((file, root))
        elif tag == "S":
            unit.ordinary_guards.add(root)
        elif tag == "D":
            owner, first, last = record
            if record not in fingerprints:
                fingerprints[record] = (owner, hashlib.sha256(inputs[owner][first:last]).hexdigest())
            unit.consumers.setdefault(root, set()).add(fingerprints[record])
        elif tag == "Z":
            unit.consumer_open[root] = record

    for file, candidates in literals.items():
        data = inputs[file]
        # Count token-boundary mentions even inside comments and strings.
        # Extra mentions can only prevent this narrow noninterference proof.
        from collections import Counter
        names = Counter(re.findall(rb"[a-zA-Z_][a-zA-Z0-9_']*", data))
        reduced = hashlib.sha256()
        cursor = 0
        for begin, end, name in sorted(candidates):
            if names[name.encode("utf-8")] != 1 or not re.fullmatch(rb"[0-9_]+", data[begin:end]):
                continue
            chunk = data[cursor:begin]
            reduced.update(len(chunk).to_bytes(8, "big") + chunk)
            cursor = end
        reduced.update(data[cursor:])
        units[file].active_digest = reduced.hexdigest()
    for file, index in sorted(named_payloads):
        result.append({"kind": "guard-payload-reference", "use": "parsed-payload-name",
                       **units[file].src(index)})
    for (file, offset), (reason, sites) in rows.items():
        unit = units[file]
        pos = locations[file].token
        root = pos(offset)
        operator = pos(sites[0], sink=True)
        row = {"kind": "discarded-guard-answer", "use": reason, "operator": unit.location(operator),
               **unit.src(root)}
        if reason == "only-discarded-reads":
            row["path"] = [unit.location(pos(point, sink=True)) for point in sites[1:]]
        result.append(row)
    for (file, offset), (reason, sites) in unproven.items():
        unit = units[file]
        row = {"kind": "unproven-guard-consumer", "use": reason,
               **unit.src(locations[file].token(offset))}
        if sites:
            row["path"] = [units[name].location(locations[name].token(at)) for name, at in sites]
        result.append(row)
    for (file, offset), reason in references.items():
        kind = "unresolved-guard-identity" if reason == "unresolved-guard-identity" else "indirect-guard-reference"
        result.append({"kind": kind, "use": reason,
                       **units[file].src(locations[file].token(offset))})
    return result
