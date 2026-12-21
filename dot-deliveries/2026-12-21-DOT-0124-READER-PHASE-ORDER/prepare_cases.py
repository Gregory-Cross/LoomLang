"""Prepare the fixed inputs and predeclare expected outcomes. No reader/model is run."""
from hashlib import sha256
from itertools import product
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def position(offset, line, column):
    return {"source_offset": offset, "line": line, "column": column}


def refuse(phase, code, at, **facts):
    return {"status": "source_refusal", "phase": phase, "code": code,
            "position": at, "facts": facts}


def limit_fault(n):
    return {"status": "tool_fault", "phase": "read", "code": "tool.source_limit",
            "facts": {"limit": n, "observed_at_least": n + 1}}


def accepted(eof):
    return {"status": "ok", "phase": "parse", "code": "ok",
            "eof": eof, "definitions": ["f", "g"]}


def token(spelling):
    return {"kind": "Token", "spelling": spelling}


def write_json(name, value):
    with (HERE / name).open("w", encoding="utf-8", newline="\n") as output:
        output.write(json.dumps(value, indent=2, ensure_ascii=True) + "\n")


separators = [("lf", b"\n"), ("cr", b"\r"), ("crlf", b"\r\n"), ("tab", b"\t")]
fragments = [("valid", b"def g[y]=y"), ("syntax", b"def g[y]=]"), ("zero", b"def g[y]=01")]
suffixes = [("empty", b""), ("at", b"@"), ("eacute", bytes.fromhex("c3a9")),
            ("incomplete", bytes.fromhex("c3"))]
sources = []
predictions = []


def source(sid, raw, role, **labels):
    assert len(raw) <= 128
    sources.append({"id": sid, "role": role, "bytes_hex": raw.hex(),
                    "size": len(raw), "sha256": sha256(raw).hexdigest(), **labels})


def predict(sid, label, limit, expected):
    predictions.append({"id": sid + "/" + label, "source_id": sid,
                        "limit": limit, "expected": expected})


for (s_name, sep), (f_name, fragment), (x_name, suffix) in product(
        separators, fragments, suffixes):
    sid = f"M.{s_name}.{f_name}.{x_name}"
    raw = b"def f[x]=x" + sep + fragment + b" " + suffix
    source(sid, raw, "matrix", separator=s_name, fragment=f_name, suffix=x_name)

    # By construction the first declaration is ten ASCII bytes. The second
    # declaration has a nine-byte header and either one or two body bytes.
    # Both possible reported source loci are inside ASCII prefixes. The only
    # multiline part of a matrix prefix is the chosen delimiter.
    g_offset = 10 + len(sep)
    g_line, g_column = (1, 12) if s_name == "tab" else (2, 1)
    body_width = 2 if f_name == "zero" else 1
    body_at = position(g_offset + 9, g_line, g_column + 9)
    tail_at = position(g_offset + 10 + body_width, g_line, g_column + 10 + body_width)
    if x_name == "incomplete":
        result = refuse("decode", "read.encoding", tail_at)
    elif f_name == "zero":
        result = refuse("tokenize", "read.noncanonical_natural", body_at, token="01")
    elif x_name in ("at", "eacute"):
        result = refuse("tokenize", "read.character", tail_at,
                        code_point=64 if x_name == "at" else 233)
    elif f_name == "syntax":
        result = refuse("parse", "read.syntax", body_at, expected="expression",
                        actual=token("]"))
    else:
        result = accepted(tail_at)
    predict(sid, "exact", len(raw), result)
    predict(sid, "one_less", len(raw) - 1, limit_fault(len(raw) - 1))


eof = {"kind": "End_of_source"}
# Positions are the independently worked constants for these controls. All but
# X11 use a limit equal to their own byte length.
extras = [
    ("X01.scalar-then-incomplete", bytes.fromhex("c3a9c3"), None,
     refuse("decode", "read.encoding", position(2, 1, 2))),
    ("X02.scalars-crlf-malformed-tail", bytes.fromhex("f09f98800d0a09c3a9e228a1"), None,
     refuse("decode", "read.encoding", position(9, 2, 3))),
    ("X03.ascii-then-scalar", bytes.fromhex("40c3a9"), None,
     refuse("tokenize", "read.character", position(0, 1, 1), code_point=64)),
    ("X04.scalar-then-ascii", bytes.fromhex("c3a940"), None,
     refuse("tokenize", "read.character", position(0, 1, 1), code_point=233)),
    ("X05.digits-word", b"def f[]=12tail_3", None,
     refuse("parse", "read.syntax", position(10, 1, 11), expected="def",
            actual=token("tail_3"))),
    ("X06.zero-run-word", b"def f[]=00012tail_3", None,
     refuse("tokenize", "read.noncanonical_natural", position(8, 1, 9), token="00012")),
    ("X07.arg-close-eof-crlf", b"def f[]=g[x\r\n", None,
     refuse("parse", "read.syntax", position(13, 2, 1), expected=", or ]", actual=eof)),
    ("X08.arg-close-eof-two-lines", b"def f[]=g[x\r\n\n", None,
     refuse("parse", "read.syntax", position(14, 3, 1), expected=", or ]", actual=eof)),
    ("X09.bom", bytes.fromhex("efbbbf") + b"def f[x]=x", None,
     refuse("tokenize", "read.character", position(0, 1, 1), code_point=65279)),
    ("X10.first-arg-eof", b"def f[]=g[ \r\n\t", None,
     refuse("parse", "read.syntax", position(14, 2, 2),
            expected="expression or ]", actual=eof)),
    ("X11.overshoot-by-four", b"def f[]=g[x" + bytes.fromhex("c3"), 8, limit_fault(8)),
]
for sid, raw, limit, expected in extras:
    source(sid, raw, "additional")
    predict(sid, "exact" if limit is None else "explicit", len(raw) if limit is None else limit,
            expected)

assert len(sources) == 59 and len(predictions) == 107
write_json("SYNTHETIC.json", {
    "schema_version": 1,
    "scope": "fixed synthetic read_bytes inputs only; hex encodes the complete original bytes",
    "sources": sources,
})
write_json("PREDICTIONS.json", {
    "schema_version": 1,
    "standing": "INFERENCE from the pinned source; constructed before running the checker",
    "expected_counts": {"ok": 4, "read.character": 19, "read.encoding": 14,
                        "read.noncanonical_natural": 13, "read.syntax": 8,
                        "tool.source_limit": 49},
    "decisions": predictions,
})
print("Prepared 48 matrix inputs and 11 additional inputs; 107 planned decisions. No model run.")
