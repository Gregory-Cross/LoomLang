"""Write the public-only input manifest, then bind every other packet file."""
from hashlib import sha256
import json
from pathlib import Path
import sys

PIN = "928720a550f0a51cc93b88a417163b16562f5a94"
SOURCE_DIGESTS = {
    "compiler/READER.md": "f06e77bd2a9331e6ef410593c0286a6ea04d4092af9576cf127379fb4bd6c71c",
    "compiler/src/reader.ml": "48fa4d783fed47b28a58d73fbccf9cff52e5455d84b4579ac32a7b42e5d5a01d",
    "compiler/src/reader.mli": "601b0d7256939eed8369ec9196ef1f97a3cf6431e4fb3d5661a316484187159c",
    "compiler/fixtures/reader/cases.jsonl": "c2eb504de3a307ff8e9c986650c8eb6cb413dc2fa517660b0a9b7619f224c28d",
}
FILES = {
    "REPORT.md", "HANDOFF.md", "COMMANDS.md", "PREDICTIONS.md", "FIXTURES.jsonl",
    "POSITIONS.json", "CHECK_RESULTS.json", "predict_layouts.py", "check_layouts.py",
    "inspect_examples.py", "seal_packet.py", "logs/00-input-verification.txt",
    "logs/10-predictions.txt", "logs/20-checks.txt", "logs/30-anchor-checks.txt",
}
INPUT = "INPUT_BINDINGS.json"
OUTPUT = "OUTPUT_BINDINGS.json"
MAX_BYTES = 512 * 1024


def bounded_bytes(path):
    if path.is_symlink() or not path.is_file():
        raise SystemExit(f"not a regular file: {path}")
    with path.open("rb") as f:
        content = f.read(MAX_BYTES + 1)
    if len(content) > MAX_BYTES:
        raise SystemExit(f"CAPPED: packet-size bound exceeded: {path}")
    return content


def encode(doc):
    return (json.dumps(doc, indent=2, ensure_ascii=True) + "\n").encode("utf-8")


def fingerprint(name, raw):
    return {"path": name, "sha256": sha256(raw).hexdigest(), "bytes": len(raw)}


def check_text(path):
    content = bounded_bytes(Path(path))
    content.decode("utf-8", errors="strict")
    if content.startswith(b"\xef\xbb\xbf") or b"\r" in content or not content.endswith(b"\n"):
        raise SystemExit(f"not UTF-8 without BOM, LF-terminated: {path}")
    return content


def main():
    if len(sys.argv) != 2 or sys.argv[1] not in ("--write", "--verify"):
        raise SystemExit("supply --write or --verify")
    write = sys.argv[1] == "--write"
    expected_paths = FILES if write else FILES | {INPUT, OUTPUT}
    root_entries = list(Path(".").iterdir())
    log_entries = list(Path("logs").iterdir())
    actual_paths = {p.as_posix() for p in root_entries if p != Path("logs")}
    actual_paths.update(p.as_posix() for p in log_entries)
    if actual_paths != expected_paths or Path("logs").is_symlink():
        raise SystemExit(("unexpected packet paths", actual_paths ^ expected_paths))

    public = {"commit": PIN, "inputs": [
        {"path": path, "sha256": h} for path, h in sorted(SOURCE_DIGESTS.items())
    ]}
    public_raw = encode(public)
    if write:
        for path, h in SOURCE_DIGESTS.items():
            if sha256(bounded_bytes(Path("../inputs") / path)).hexdigest() != h:
                raise SystemExit("public input changed: " + path)
    else:
        if check_text(INPUT) != public_raw:
            raise SystemExit("wrong public input manifest")

    records = [fingerprint(p, check_text(p)) for p in sorted(FILES)]
    records.append(fingerprint(INPUT, public_raw))
    output_raw = encode({"files": sorted(records, key=lambda r: r["path"])})
    if write:
        with Path(INPUT).open("xb") as file:
            file.write(public_raw)
        with Path(OUTPUT).open("xb") as file:
            file.write(output_raw)
    elif check_text(OUTPUT) != output_raw:
        raise SystemExit("wrong output manifest or changed files")

    print(f"PASS {len(public['inputs'])} public bindings and {len(records)} packet bindings")
    print(fingerprint(OUTPUT, output_raw))


if __name__ == "__main__":
    main()
