"""Check fixed file inputs before acquiring a slot. Run under run_capped.py.

This is a read-only preflight. It does not execute the discovered runners.
A pin is a literal SHA-256 compared with bytes. A snapshot binds a canonical
serialization of several inputs. Use --selected EXPECTED FILE for each
plan-selected input. Unselected editions and generated outputs stay in the
inventory. The caller must still verify its exact plan at use.
"""
import argparse
import ast
import base64
from collections import Counter
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import sys
import zlib

ROOT = Path(__file__).resolve().parents[1]
REVIEWS = Path.home() / ".codex/reviews"
HEX = re.compile(r"(?<![0-9A-Fa-f])[0-9A-Fa-f]{64}(?![0-9A-Fa-f])")
CODE = {".py", ".ml", ".mli", ".c", ".h", ".ps1", ".sh", ".cmd", ".bat", ".rs"}
MAX_ENTRIES = 20000
MAX_BYTES = 64 << 20
MAX_PINS = 4096


class Capped(Exception):
    pass


def read(path):
    if path.name.lower() in {"auth.json", ".credentials.json"}:
        raise ValueError("excluded path")
    with path.open("rb") as stream:
        size = os.fstat(stream.fileno()).st_size
        if size >= MAX_BYTES:
            raise Capped(str(path))
        data = stream.read(size + 1)
    if len(data) != size:
        raise ValueError(f"size changed during read: {path}")
    return data


def sha(data):
    return sha256(data).hexdigest()


def emit(**row):
    print(json.dumps(row, sort_keys=True))


def discover(root, limit, scanner):
    scanner_text = None
    stack = [root]
    count = 0
    found = {}
    total = 0
    while stack:
        folder = stack.pop()
        with os.scandir(folder) as entries:
            for entry in entries:
                count += 1
                if count >= limit:
                    raise Capped("directory entries")
                if entry.name in (".git", ".lake", "__pycache__"):  # .lake holds only what Lake built
                    continue
                p = Path(entry.path)
                if entry.is_symlink() or p.is_junction():
                    raise ValueError(f"indirect entry {p}")
                if entry.is_dir():
                    stack.append(p)
                elif p.suffix.lower() in CODE:
                    text = read(p).decode("utf-8-sig")
                    if p == scanner:
                        scanner_text = text
                    hits = Counter(HEX.findall(text))
                    total += sum(hits.values())
                    if total >= MAX_PINS:
                        raise Capped("code literals")
                    if hits:
                        found[p.relative_to(root).as_posix()] = hits
    if scanner_text is None:
        raise ValueError("missing scanner source")
    return found, count, total, scanner_text


def literals(path):
    tree = ast.parse(read(path), filename=str(path))
    result = {}
    for node in tree.body:
        if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
            name = node.targets[0].id
            try:
                value = ast.literal_eval(node.value)
            except (TypeError, ValueError):
                if name != "REFERENCE_DIAGNOSTICS":
                    continue
                value = [v.value for v in ast.walk(node.value) if isinstance(v, ast.Constant)]
            if name in result:
                raise ValueError("duplicate assignment " + name)
            result[name] = value
    return result


def digest_table(path, name, count):
    # The one module-level dictionary called name, its source text and entries.
    text = read(path).decode("utf-8-sig")
    tables = [node.value for node in ast.parse(text, filename=str(path)).body
              if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == name for t in node.targets)]
    if len(tables) != 1 or not isinstance(tables[0], ast.Dict) or len(tables[0].keys) != count:
        raise ValueError(f"expected one {name} table of {count} entries")
    return text, list(zip(tables[0].keys, tables[0].values, strict=True))


def written_digest(text, node):
    # As for the scanner TOOLS: only a digest written as one plain literal.
    # A split or escaped one could borrow an occurrence from elsewhere.
    digest = node.value if isinstance(node, ast.Constant) else None
    if (not isinstance(digest, str) or not HEX.fullmatch(digest)
            or ast.get_source_segment(text, node) not in ("'" + digest + "'", '"' + digest + '"')):
        raise ValueError("expected one start digest literal")
    return digest


def unique(items):
    if len(dict(items)) != len(items):
        raise ValueError("duplicate JSON field")
    return dict(items)


def member(data, name):
    if not data.startswith(b"!<arch>\n"):
        raise ValueError("archive signature")
    offset, names = 8, b""
    for _ in range(10000):
        if offset == len(data):
            raise ValueError("missing archive member " + name)
        head = data[offset:offset + 60]
        if head[58:] != b"`\n":
            raise ValueError("archive header")
        size = int(head[48:58])
        start = offset + 60
        if size < 0 or start + size > len(data):
            raise ValueError("archive size")
        key = head[:16].rstrip()
        if key == b"//":
            names = data[start:start + size]
        elif key.startswith(b"/") and key[1:].isdigit():
            key = names[int(key[1:]):].split(b"/\n", 1)[0]
        if key.rstrip(b"/") == name.encode():
            return data[start:start + size]
        offset = start + size + size % 2
    raise Capped("archive members")


def normal_snapshot(c, driver, tool, members):
    # driver_build.snapshot_bytes, normal variant only. Do not invoke ocamlopt.
    core = driver["CORE"]
    modules = [stem + ext for stem in core for ext in (".mli", ".ml")]
    modules.extend(["sha256.ml", *driver["DRIVER"]])
    record = dict(schema="loom-b-build-inputs/1", variant="normal",
                  sources={n: sha(read(c / "src" / n)) for n in modules},
                  build_commands={n: sha(read(c / n)) for n in ("build.py", "naturals_build.py", "driver_build.py")},
                  driver_contract_sha256=sha(read(c / "DRIVER.md")),
                  contract_manifest_sha256=driver["PAPER_SHA256"], contract_members=members,
                  ocaml_version="5.5.2", ocamlopt_sha256=sha(read(tool / "ocaml/bin/ocamlopt.exe")),
                  warning_flags=driver["FLAGS"], link_modules=[*core, "sha256", "driver_identity", "run_record", "driver"])
    return (json.dumps(record, sort_keys=True, separators=(",", ":")) + "\n").encode()


def written_inputs(raw, edition):
    # Mirror stage5.trusted and edition_bytes without importing the checker.
    # Only the authenticated baseline can supply expected tool bytes.
    table = json.loads(raw, object_pairs_hook=unique)
    if len(table) >= MAX_PINS:
        raise Capped("written-order records")
    remaining = MAX_BYTES

    def unpack(key):
        nonlocal remaining
        decoder = zlib.decompressobj()
        data = decoder.decompress(base64.b64decode(table[key], validate=True), remaining)
        remaining -= len(data)
        if not remaining or decoder.unconsumed_tail:
            raise Capped("written-order decoded bytes")
        if not decoder.eof or decoder.unused_data:
            raise ValueError("incomplete or trailing written-order record")
        return data

    checker = unpack("checker").replace(b"BASELINE = '@BASELINE@'",
                                        ("BASELINE = '" + edition["BASELINE"] + "'").encode(), 1)
    checker = checker.replace(b"ROWS = None", ("ROWS = " + repr(edition["ROWS"])).encode(), 1)
    reference = json.loads(unpack("edition"), object_pairs_hook=unique)
    tools = reference["tools"]
    if set(tools) != {"scan2.ml", "controls2.ml", "stage5.py"} or tools["stage5.py"] != "@CHECKER@":
        raise ValueError("unexpected written-order tools")
    tools["stage5.py"] = sha(checker)
    for key in table:
        if key not in ("checker", "edition") and sha(unpack(key)) != key:
            raise ValueError("invalid written-order blob " + key)
    if any(tools[name] not in table for name in ("scan2.ml", "controls2.ml")):
        raise ValueError("missing written-order tool blob")
    encoded = (json.dumps(reference, indent=2, ensure_ascii=False) + "\n").encode()
    return {**tools, "edition5.json": sha(encoded)}


def check(root, limit, selected):
    c = root / "compiler"
    scanner = c / "m2/development/c_forms.py"
    pending, entries, total, scanner_text = discover(root, limit, scanner)
    ref = root / "reference/ocaml"
    tool = Path(re.search(r'^TOOLCHAIN = Path\(r"([^"]+)"\)', read(c / "build.py").decode(), re.M)[1])
    con = literals(c / "conformance_data.py")
    driver = literals(c / "driver_build.py")
    paper = REVIEWS / "2026-11-17-CODEX-D-MILESTONE-B-FORMS-R1"
    plan = REVIEWS / "2026-11-17-CODEX-A-FIRST-MILESTONE-PLAN-OCAML"
    design = root / "docs/design/DESIGN-TEXT-R20.md"
    if not design.exists():
        design = REVIEWS / "2026-11-18-CODEX-F-R20-Q-FIXES/REPLAY-COPY.NOT-THE-REPOSITORY-FILE.DESIGN-TEXT-R20.md"
    results = Counter()

    def account(source, digest):
        key = source.relative_to(root).as_posix()
        if not HEX.fullmatch(digest) or pending.get(key, {}).get(digest, 0) < 1:
            raise ValueError(f"missing literal in {source}: {digest}")
        pending[key][digest] -= 1

    def pin(source, constant, expected, path, data=None, size=None, *, file_bytes=False):
        if source.suffix in CODE:
            account(source, expected)
        if sum(results.values()) >= MAX_PINS - 1:
            raise Capped("checked pins")
        try:
            raw = read(path) if data is None else data
            actual = sha(raw)
            same = actual == expected and (size is None or len(raw) == size)
        except OSError as error:
            actual, same = str(error), False
        state = "equal" if same else "different"
        results[state] += 1
        emit(source=str(source), constant=constant, path=str(path), expected=expected, actual=actual, state=state,
             basis="derived" if data is not None and not file_bytes else "file")
        return same

    # The development scanner checks these two fixed files before preprocessing.
    # Read the Path literals without importing the scanner or evaluating calls.
    paths = (tool / "msys64/mingw64/bin/gcc.exe",
             tool / "msys64/mingw64/lib/gcc/x86_64-w64-mingw32/16.2.0/cc1.exe")
    tables = [node.value for node in ast.parse(scanner_text, filename=str(scanner)).body
              if isinstance(node, ast.Assign) and len(node.targets) == 1
              and isinstance(node.targets[0], ast.Name) and node.targets[0].id == "TOOLS"]
    if len(tables) != 1 or not isinstance(tables[0], ast.Tuple):
        raise ValueError("expected one scanner TOOLS tuple")
    if len(tables[0].elts) != len(paths):
        raise ValueError("expected two scanner tool entries")
    verified_tools = []
    for path, row in zip(paths, tables[0].elts, strict=True):
        match row:
            case ast.Tuple(elts=[
                ast.Call(func=ast.Name(id="Path"), args=[ast.Constant(value=str(name))], keywords=[]),
                ast.Constant(value=str(digest)) as literal,
            ]) if name == str(path):
                # Adjacent strings fold into one Constant. Require its own
                # contiguous occurrence in the same text discover counted.
                span = ast.get_source_segment(scanner_text, literal)
                if not HEX.fullmatch(digest) or span not in ("'" + digest + "'", '"' + digest + '"'):
                    raise ValueError("expected one scanner digest literal for " + path.name)
                verified_tools.append((path, digest))
            case _:
                raise ValueError("unexpected scanner tool entry for " + path.name)

    for path, digest in verified_tools:
        pin(scanner, "TOOLS." + path.name, digest, path)

    shelf = root / "examples/run.py"
    pin(shelf, "CAT_SHA", literals(shelf)["CAT_SHA"], root / "examples/catalogue.json")
    second = root / "contrib/second-set/run.py"
    pin(second, "ANSWERS", literals(second)["ANSWERS"], root / "contrib/second-set/answers.jsonl")

    data_py = c / "conformance_data.py"
    catalog = c / "fixtures/conformance/claims.json"
    contract = c / "CONFORMANCE.md"
    driver_py = c / "driver_build.py"
    manifest = paper / "OUTPUT_BINDINGS.json"
    pin(data_py, "CONTRACT_SHA256", con["CONTRACT_SHA256"], contract)
    pin(data_py, "CATALOG_SHA256", con["CATALOG_SHA256"], catalog)
    pin(driver_py, "PAPER_SHA256", driver["PAPER_SHA256"], manifest)
    helper = c / "naturals_build.py"
    pin(helper, "HELPER_SHA256", literals(helper)["HELPER_SHA256"], c / "build.py")
    index = json.loads(read(manifest), object_pairs_hook=unique)
    names = ("FORMS.md", "CHARGES.md", "OUTCOMES.md", "FIXTURES.txt")
    members = {item["path"]: item["sha256"] for item in index if item["path"] in names}
    for name in names:
        pin(manifest, name, members[name], paper / name)
    snap = normal_snapshot(c, driver, tool, members)
    pin(data_py, "BASE_SNAPSHOT", con["BASE_SNAPSHOT"], c / "BUILD-SNAPSHOT.json", snap)
    cat = json.loads(read(catalog), object_pairs_hook=unique)
    targets = dict(rules_file=root / "docs/spec/RULES-EVALUATOR.md", design_file=design,
                   readiness=plan / "SPEC-READINESS.json", plan=plan / "PLAN.md",
                   contract_manifest=manifest, paper=paper / "FIXTURES.txt",
                   driver_fixtures=c / driver["FIXTURES"], new_fixtures=c / "fixtures/conformance/cases.jsonl",
                   oracle=c / "natural_oracle.py", driver_contract=c / "DRIVER.md", driver_build=driver_py)
    if {k for k in cat if k.endswith("_sha256")} != {k + "_sha256" for k in targets}:
        raise ValueError("unclassified catalog pin")
    for key, p in targets.items():
        pin(catalog, key + "_sha256", cat[key + "_sha256"], p)
    docs = [design, targets["rules_file"], targets["plan"], targets["readiness"], manifest,
            *(paper / n for n in names), c / "DRIVER.md", driver_py, targets["driver_fixtures"],
            targets["oracle"], targets["new_fixtures"], catalog]
    text = read(contract).decode()
    for p, (label, digest) in zip(docs, re.findall(r"^\| ([^|]+) \| `([a-f0-9]{64})` \|", text, re.M), strict=True):
        pin(contract, label, digest, p)
    snap_digest = re.search(r"has snapshot `([a-f0-9]{64})`", text)[1]
    pin(contract, "normal snapshot", snap_digest, c / "BUILD-SNAPSHOT.json", snap)
    scope = c / "fixtures/scope/b-scope.json"
    view = json.loads(read(scope), object_pairs_hook=unique)
    if len(view["source_sha256"]) != 8 or view["disposition"] != literals(c / "scope_trace.py")["DISPOSITION_R2"]:
        raise ValueError("scope inputs or disposition differ")
    for name, digest in view["source_sha256"].items():
        if not (root / name).resolve().is_relative_to(root):
            raise ValueError("nonlocal scope source")
        pin(scope, name, digest, root / name)

    for stem, key in (("checker", "RUNTIME_R1"), ("lowerer", "RUNTIME_PINS")):
        source = c / "m1" / stem / ("build_" + stem + ".py")
        table = literals(source)[key]
        if len(table) != (10 if stem == "checker" else 2):
            raise ValueError("incomplete runtime pins")
        for name, digest in table.items():
            pin(source, key + "." + name, digest, c / "m1/runtime" / name)
    checker = c / "m1/checker/m1_check.ml"
    pin(checker, "runtime_pin", re.search(r'let runtime_pin = "(\w+)"', read(checker).decode())[1],
        c / "m1/runtime/INTERFACE.md")
    profile = c / "m1/machine/production_profile.py"
    obj = literals(profile)["MANIFEST_OBJECT"]
    pin(profile, "MANIFEST_OBJECT", obj["sha256"], Path(obj["path"]), size=obj["bytes"])
    startup = c / "m1/machine/startup_storage.py"
    for name, row in literals(startup)["STARTUP_OBJECTS"].items():
        path = tool / "msys64/mingw64/lib" / row["input"]
        pin(startup, name + ".input_sha256", row["input_sha256"], path)
        raw = read(path)
        pin(startup, name + ".object_sha256", row["object_sha256"], path,
            raw if path.name == name else member(raw, name))

    run = ref / "run.py"
    tables = literals(run)
    for key, base, count in (("TOOLCHAIN_LOCK", tool, 191), ("LINK_INPUT_LOCK", tool, 25),
                             ("SOURCE_LOCK", ref / "src", 17)):
        rows = tables[key].splitlines()
        if len(rows) != count:
            raise ValueError("incomplete " + key)
        for row in rows:
            digest, size, name = row.split(" ", 2)
            if not (base / name).resolve().is_relative_to(base):
                raise ValueError("invalid lock path")
            pin(run, key + "." + name, digest, base / name, size=int(size))
    for variant, row in tables["SWITCH_LOCKS"].items():
        digest, size, _ = row.split()
        pin(run, "SWITCH_LOCKS." + variant, digest, ref / "src" / ("probe_switch_" + variant + ".ml"), size=int(size))
    for name, (size, digest) in dict(tables["SITE_TABLES"], guard=tables["GUARD_SITES"]).items():
        pin(run, name + "-sites", digest, ref / "src" / (name + "-sites.json"), size=size)
    program = read(run).decode()
    for name in ("b15-program", "b8-program", "b16-admission", "b13-certificate", "b13-program", "b13-author"):
        file = name + "-starts.json"
        match = re.search(re.escape('"' + file + '"') + r'[^"\n]{0,80}(?:\n[^\n]{0,80})?.{0,50}?"([a-f0-9]{64})"', program)
        if not match:
            raise ValueError("no fixture binding " + file)
        pin(run, file, match[1], ref / file)
    stream = c / "m2/development/stream_reference.py"
    pin(stream, "RUNNER_SHA256", literals(stream)["RUNNER_SHA256"], run)
    graph = ref / "src/resolved_graph.ml"
    for name, digest in zip(("add", "sub"), HEX.findall(read(graph).decode()), strict=True):
        pin(graph, name, digest, ref / (name + "-descriptor.json"))
    stage = ref / "tools/written-order/stage5.py"
    baseline = stage.with_name("baseline5.txt")
    edition = literals(stage)
    raw = read(baseline)
    authenticated = pin(stage, "BASELINE", edition["BASELINE"], baseline, raw, file_bytes=True)
    for i, (digest, row) in enumerate(zip(edition["ROWS"], raw.split(b"\n"), strict=True)):
        authenticated &= pin(stage, f"ROWS[{i}]", digest, baseline, row)
    if authenticated:
        for name, expected in written_inputs(raw, edition).items():
            pin(baseline, "written-order." + name, expected, stage.with_name(name))

    # A-1 start digests: SHA-256 of the raw bytes of one frozen start file.
    # call_twins.py names the start beside each digest. The recorder keys its
    # table by digest, so its order is fixed here. Read all before any pin.
    batch = {"G07": "addenda/POP2", "G25": "addenda/POP2", "IX0L": "addenda/POP2", "NC1": "addenda/POP4",
             "LET3": "addenda/POP5", "LET4": "addenda/POP5",
             **dict.fromkeys(("DC2", "DC3", "DC5", "DC6", "DC7", "G17", "G34", "TJ35"), "batch-C"),
             **dict.fromkeys(("TI06", "PO1", "B4-G38", "PP1"), "addenda/E2-A2A")}
    starts = []
    twin_py = c / "m2/machine/call_twins.py"
    text, plants = digest_table(twin_py, "STARTS", 37)
    for plant, bound in plants:
        if not isinstance(plant, ast.Constant) or not isinstance(bound, ast.Dict):
            raise ValueError("unexpected STARTS entry")
        for start, node in zip(bound.keys, bound.values, strict=True):
            if not isinstance(start, ast.Constant) or not str(start.value).isalnum():
                raise ValueError("unexpected STARTS start")
            # The file TJ35 names DC6 as its start and differs only in its grant.
            file = "TJ35" if plant.value in ("TJ1", "TJ1p") else start.value
            starts.append((twin_py, f"STARTS[{plant.value}].{start.value}", written_digest(text, node), file))
    if len(starts) != 42:
        raise ValueError("review changed STARTS table")
    recorder = c / "m2/development/a1_recording.py"
    order = ("LET3", "LET4", "AG01", "G08", "CB4", "G07", "CB2", "G19", "G25", "NC1", "CB1", "G05",
             "DC6", "DC5", "DC3", "G34", "DC2", "TI06", "PO1", "B4-G38", "PP1")
    text, recorded = digest_table(recorder, "_PLANTS", len(order))
    for start, (node, _) in zip(order, recorded, strict=True):
        starts.append((recorder, "_PLANTS." + start, written_digest(text, node), start))
    for source, constant, digest, start in starts:
        pin(source, constant, digest, c / "m2/frozen/A1" / batch.get(start, "batch-B") / "starts" / (start + ".json"))

    # Account for remaining code literals by named family, never silently
    # absorb new bindings in a known file. These have no fixed file target.
    def classify(path, key, group, reason):
        for digest in HEX.findall(repr(group)):
            if reason == dynamic and digest in selected:
                pin(path, key, digest, selected[digest])
                supplied.add(digest)
                continue
            account(path, digest)
            emit(source=str(path), constant=key, expected=digest, state="inventory", reason=reason)
            results["inventory"] += 1

    supplied = set()
    dynamic = "external edition or module selected by the invoking plan"
    derived = "generated output, transformed source or image range"
    # Subject identities are keys. The corresponding section, image and
    # unwind digests are values, not files selected by the caller.
    m1 = literals(profile)
    sections, faults = m1["SECTIONS"], m1["FAULT_BUILDS"]
    if any(subject not in sections for subject, variant in faults):
        raise ValueError("unknown M1 fault subject")
    for subject, values in sections.items():
        if not HEX.fullmatch(subject):
            raise ValueError("invalid M1 subject digest")
        classify(profile, "SECTIONS.subject", subject, dynamic)
        classify(profile, "SECTIONS.sections", values, derived)
    for (subject, variant), values in faults.items():
        key = f"FAULT_BUILDS[{variant}].subject"
        # Every fault key aliases a SECTIONS key already checked or listed.
        account(profile, subject)
        state = "alias" if subject in supplied else "inventory"
        emit(source=str(profile), constant=key, expected=subject, state=state,
             reason=dynamic, alias_of="SECTIONS.subject")
        results[state] += 1
        classify(profile, "FAULT_BUILDS.image_and_unwind", values, derived)

    g2 = c / "m2/machine/production_profile.py"
    m2 = literals(g2)
    twins = literals(c / "m2/development/twins.py")
    if (m2["M1_RUNTIME_DIGEST"] != literals(profile)["RUNTIME_DIGEST"]
            or (m2["MAPPING"], m2["ARCHIVE"]) != (twins["MAP_SHA"], twins["ZIP_SHA"])):
        raise ValueError("M2 runtime or archive editions disagree")
    tests = c / "m2/editions/E3/tests/run.py"
    pin(tests, "SEAL", literals(tests)["SEAL"], tests.with_name("set.json"))
    pin(g2, "RUNTIME_DIGEST", m2["RUNTIME_DIGEST"], Path(os.environ["SystemRoot"]) / "System32" / m2["RUNTIME_MODULE"])
    for file, keys, reason in (
        (run, ("REGULAR_SOURCES", "PROBE_SOURCES", "REFERENCE_IMAGES", "REFERENCE_RECORDS",
               "REFERENCE_DIAGNOSTICS", "PROGRAM_DIAGNOSTICS"), derived),
        (profile, ("MANIFEST_LEAF",), derived),
        (profile, ("RUNTIME_DIGEST",), dynamic),
        (c / "m1/checker/build_checker.py", ("RUNTIME_PATCH",), dynamic),
        (c / "m1/printer/m1_editions.py", ("EDITIONS",), dynamic),
        (c / "m2/development/twins.py", ("MAP_SHA", "ZIP_SHA"), dynamic),
        (g2, ("M1_RUNTIME_DIGEST", "MAPPING", "ARCHIVE"), dynamic),
        (c / "scope_trace.py", ("DISPOSITION_R2",), "outside decision record identity"),
        (c / "m2/development/a1_offer.py", ("FROZEN_E3",), "SHA-256 of the sorted subject digests of the frozen E3 starts"),
        (c / "m2/development/e3_offer.py", ("REFERENCE_STREAMS",), "SHA-256 over the evaluator's streams of the E3 cases that run"),
        (c / "m2/integration/p2_verify_test.py", ("RECORD_DIGESTS",), "SHA-256 of three written subject records"),
        (c / "m2/development/a4_ends.py", ("REFERENCE",), "SHA-256 of the evaluator's streams at its limits"),
    ):
        table = literals(file)
        for key in keys:
            classify(file, key, table[key], reason)
    for file, key in (("lowerer/m1_lower_input.ml", "index_sha256"), ("m1_control.ml", "twins_pin"),
                      ("m1_packet.ml", "expectation_pin")):
        path = c / "m1" / file
        classify(path, key, re.search(r'let ' + key + r' = "(\w+)"', read(path).decode())[1], dynamic)
    gate = ref / "tools/source-gate/guard_tree.ml"
    rows = HEX.findall(read(gate).decode())
    if len(rows) != 24:
        raise ValueError("review changed declaration-slice table")
    classify(gate, "guard_tree", rows, "BLAKE2b-256 of declaration slices")
    once = c / "m2/development/a1_once.py"
    rows = HEX.findall(read(once).decode())
    if len(rows) != 7:
        raise ValueError("review changed the reference digests of a1_once.py")
    classify(once, "KEPT", rows, "SHA-256 of the evaluator's streams of two starts, whole and stopped")
    later = root / "reference/lean/E4/checks/later.py"
    found = HEX.findall(read(later).decode())
    if len(found) != 1:
        raise ValueError("expected one evaluator digest in later.py")
    pin(later, "evaluator", found[0], ref / "src/program.ml")
    if set(selected) != supplied:
        raise ValueError("unused selected input")
    for path, counts in sorted(pending.items()):
        for value in counts.elements():
            emit(source=path, constant="unclassified", expected=value, state="unresolved")
            results["unresolved"] += 1
    status = "DIFFERENT" if results["different"] or results["unresolved"] else "PASS"
    emit(status=status, entries=entries, code_literals=total, counts=dict(results))
    return 0 if status == "PASS" else 1


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--max-entries", type=int, default=MAX_ENTRIES)
    parser.add_argument("--selected", nargs=2, action="append", default=[], metavar=("EXPECTED", "FILE"),
                        help="check a caller-selected external edition by its code digest")
    args = parser.parse_args()
    try:
        if len(args.selected) >= MAX_PINS:
            raise Capped("selected inputs")
        paths = unique([(key, Path(value)) for key, value in args.selected])
        return check(ROOT, min(MAX_ENTRIES, args.max_entries), paths)
    except Capped as error:
        emit(status="CAPPED", reason=str(error))
        return 2
    except (OSError, ValueError, KeyError, TypeError, IndexError, SyntaxError, AttributeError, RecursionError, zlib.error) as error:
        emit(status="INCOMPLETE", reason=str(error))
        return 2


if __name__ == "__main__":
    sys.exit(main())
