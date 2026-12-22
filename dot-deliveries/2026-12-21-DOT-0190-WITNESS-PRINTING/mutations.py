"""Single synthetic printer change per arm. No compiler or native execution."""
import unicodedata


def change(d, **entries):
    return {**d, **entries}


def missing(d, *fields):
    return {k: v for k, v in d.items() if k not in fields}


def prefix_terminal(value, d):
    return isinstance(value.get("terminal"), dict)


def formed(value, d):
    return isinstance(value.get("reference"), list) and value["reference"][0] == "formed"


def outcome_state(v, d):
    return d["end"]["kind"]


def completed(v, d):
    return not d["fault"] and v[1] == 0 and bool(v[0])


def rfr(data, value=None, status=None, err=None, order=None):
    return (data[0] if value is None else value, data[1] if status is None else status,
            data[2] if err is None else err, data[3] if order is None else order)


# id, demand, tag, description, reached premise, local replacement
ALWAYS = lambda _v, _d: True
MUTATIONS = [
    ("F01", "D01", "envelope", "Private accesses incorrectly nested in projection", ALWAYS,
     lambda v, d: change(missing(v, "private_projection_accesses"),
                         projection=change(v["projection"], private_projection_accesses=v["private_projection_accesses"]))),
    ("F02", "D02", "object_order", "Written object order instead of byte order", ALWAYS,
     lambda v, d: d["written"]),
    ("F03", "D02", "object_order", "UTF-16 code-unit order instead of UTF-8, choices object", 
     lambda v, d: d["loc"] == ("start_context", "choices") and any(any(ord(c) > 0xFFFF for c in x) for x in v),
     lambda v, d: sorted(v, key=lambda s: s.encode("utf-16-be"))),
    ("F04", "D02", "array_order", "Reverse selection tuple", lambda v, d: d["loc"] == ("start_context", "selection"),
     lambda v, d: v[::-1]),
    ("F05", "D03", "compact_gap", "Extra space on object separators", ALWAYS, lambda v, d: b" "),
    ("F06", "D03", "lf", "CRLF delimiter", ALWAYS, lambda v, d: b"\r\n"),
    ("F07", "D03", "delivery", "UTF-8 BOM before first record", completed,
     lambda v, d: rfr(v, value=b"\xef\xbb\xbf" + v[0])),
    ("F08", "D04", "scalar_utf8", "Normalize allowed strings to NFC",
     lambda v, d: any(unicodedata.combining(c) for c in v), lambda v, d: unicodedata.normalize("NFC", v)),
    ("F09", "D04", "scalar_escape", "Omit quote/backslash escaping",
     lambda v, d: '"' in d["raw"] or "\\" in d["raw"], lambda v, d: d["raw"]),
    ("F10", "D05", "numeric_value", "Print the value through a 32-bit width",
     lambda v, d: v >= (1 << 32), lambda v, d: v & ((1 << 32) - 1)),
    ("F11", "D05", "numeric_value", "Print the value through a 64-bit width",
     lambda v, d: v >= (1 << 64), lambda v, d: v & ((1 << 64) - 1)),
    ("F12", "D05", "digits", "Print a zero with a leading zero", lambda v, d: d["n"] == 0,
     lambda v, d: "0" + v),
    ("F13", "D05", "scalar_kind", "Quote scalar natural result or scalar failure argument", ALWAYS, lambda v, d: str(v)),
    ("F14", "D05", "nested_digits", "Leading zero in nested printed natural", ALWAYS, lambda v, d: "0" + v),
    ("F15", "D06", "access_name", "Give a seeded zero its pool label",
     lambda v, d: v == ["canonical", "natural-zero"], lambda v, d: ["pool", d["ref"]]),
    ("F16", "D06", "context", "Drop conditional canonical-zero declaration",
     lambda v, d: "canonical_zero" in v, lambda v, d: missing(v, "canonical_zero")),
    ("F17", "D06", "access_name", "Use pool-name case for built-in empty tuple",
     lambda v, d: v == ["builtin", "empty-tuple"], lambda v, d: ["pool", d["ref"]]),
    ("F18", "D07", "prefix_event", "Formed counter starts at zero", formed,
     lambda v, d: change(v, reference=["formed", v["reference"][1] - 1])),
    ("F19", "D07", "prefix_event", "Cache hit takes a new formed name",
     lambda v, d: formed(v, d) and v.get("interned"), lambda v, d: change(v, reference=["formed", v["reference"][1] + 1])),
    ("F20", "D07", "prefix_event", "Drop interned flag on hit",
     lambda v, d: v.get("interned") is True, lambda v, d: missing(v, "interned")),
    ("F21", "D07", "prefix_event", "Publish would-be value before Commit",
     lambda v, d: prefix_terminal(v, d) and v["terminal"].get("stop") == "hold",
     lambda v, d: change(v, reference=["formed", 1])),
    ("F22", "D08", "result_content", "Print an internal handle instead of returned content", ALWAYS, lambda v, d: d["ref"]),
    ("F23", "D08", "result_source", "Print only offered root regardless of returned reference", ALWAYS,
     lambda v, d: d["offered"]),
    ("F24", "D09", "tuple_order", "Reverse written tuple positions", ALWAYS, lambda v, d: v[::-1]),
    ("F25", "D09", "expand", "Collapse repeated compound references to labels",
     lambda v, d: d["seen"], lambda v, d: False),
    ("F26", "D09", "tuple_brackets", "Print no marker for an empty tuple", lambda v, d: not d["fields"], lambda v, d: ("", "")),
    ("F27", "D09", "case_payload", "Write the case tag without its payload", ALWAYS, lambda v, d: ""),
    ("F28", "D10", "case_tag", "Drop resolved declaration from printed case tag", ALWAYS,
     lambda v, d: ("choice", v[1])),
    ("F29", "D10", "case_tag", "Conflate case alternatives with case zero", ALWAYS,
     lambda v, d: (v[0], 0)),
    ("F30", "D10", "report_fields", "Drop the choice extra on duplicate/redeclared declaration",
     lambda v, d: v.get("cause") in ("duplicate-choice-declaration", "built-in-choice-redeclared"),
     lambda v, d: missing(v, "choice")),
    ("F31", "D11", "access_append", "Deduplicate private projection accesses by value identity",
     lambda v, d: d["seen"], lambda v, d: False),
    ("F32", "D11", "accesses", "Read pending access paths in reverse order", ALWAYS, lambda v, d: v[::-1]),
    ("F33", "D12", "failure_args", "Deduplicate ordered unmatched arguments", ALWAYS,
     lambda v, d: list(dict.fromkeys(v))),
    ("F34", "D12", "failure_index", "Private argument path index is zero-based", ALWAYS, lambda v, d: v - 1),
    ("F35", "D12", "failure_held", "Publish artificial held name", ALWAYS, lambda v, d: ["not-held"]),
    ("F36", "D12", "failure_definition", "Omit failed definition identity", ALWAYS, lambda v, d: ""),
    ("F37", "D13", "stop_fields", "Report cut axis as a cause", lambda v, d: "axis" in v, lambda v, d: {"cause": v["axis"]}),
    ("F38", "D13", "stop_fields", "Replace scheduled physical cause", lambda v, d: "cause" in v,
     lambda v, d: {"cause": "host-stop"}),
    ("F39", "D13", "stop_traverse", "Traverse offered input at a cut or interruption", ALWAYS, lambda v, d: True),
    ("F40", "D13", "projection", "Keep a spurious result alongside stop",
     lambda v, d: "stop" in v, lambda v, d: change(v, result=None)),
    ("F41", "D14", "sample_present", "Ordinary observer accidentally buys linked sample",
     lambda v, d: d["observer"] == "ordinary", lambda v, d: True),
    ("F42", "D14", "public_actions", "Drop empty public-actions field / use null", ALWAYS, lambda v, d: None),
    ("F43", "D14", "later_readable_state", "Use array for empty later-readable state", ALWAYS, lambda v, d: []),
    ("F44", "D15", "sample", "Sample final availability despite selected Commit",
     lambda v, d: d["selected"] is not None, lambda v, d: change(v, available=d["final"])),
    ("F45", "D15", "sample", "Report held reservation as spent in fallback sample",
     lambda v, d: d["selected"] is None and d["before_cleanup"] is not None,
     lambda v, d: change(v, available=d["before_cleanup"])),
    ("F46", "D15", "sample", "Invent selected debit when selection did not commit",
     lambda v, d: d["selected"] is None, lambda v, d: change(v, selected_debit=[1, 0])),
    ("F47", "D15", "sample", "Reverse work and construction in sample pairs", ALWAYS,
     lambda v, d: change(v, available=v["available"][::-1], selected_debit=v["selected_debit"][::-1])),
    ("F48", "D16", "context", "Omit scheduled target from echoed context",
     lambda v, d: isinstance(v["schedule"], dict), lambda v, d: missing(v, "schedule")),
    ("F49", "D16", "context", "Omit linked selection context", ALWAYS, lambda v, d: missing(v, "selection")),
    ("F50", "D16", "context", "Echo stale reader request in E3 context", ALWAYS, lambda v, d: change(v, reading="A")),
    ("F51", "D16", "context", "Omit only a3b meaning manifest",
     lambda v, d: "meaning_manifest" in v, lambda v, d: missing(v, "meaning_manifest")),
    ("F52", "D17", "record_order", "Move final admitted projection before paid prefix",
     lambda v, d: d["terminal"] is not None and d["terminal"]["kind"] == "public-projection",
     lambda v, d: [v[-1], *v[:-1]]),
    ("F53", "D17", "record_order", "Append E3 reader line",
     lambda v, d: d["terminal"] is not None, lambda v, d: [*v, {"kind": "check-reader"}]),
    ("F54", "D17", "record_order", "Duplicate the last line",
     lambda v, d: d["terminal"] is not None, lambda v, d: [*v, v[-1]]),
    ("F55", "D17", "report_fields", "Pre-entry report contains a fake sample",
     ALWAYS, lambda v, d: change(v, available=[0, 0])),
    ("F56", "D17", "record_order", "Emit success for held offer or multiple grounds",
     lambda v, d: d["terminal"] is None, lambda v, d: [*v, {"kind": "public-projection", "projection": {"result": 0}}]),
    ("F57", "D18", "prefix_event", "Discard prior paid Commit from a commit-stop terminal",
     lambda v, d: prefix_terminal(v, d) and v["terminal"].get("stop") == "commit",
     lambda v, d: change(v, terminal=missing(v["terminal"], "commit"))),
    ("F58", "D18", "prefix_event", "Hold-stop lacks exactly one release",
     lambda v, d: prefix_terminal(v, d) and v["terminal"].get("stop") == "hold",
     lambda v, d: change(v, releases=0)),
    ("F59", "D18", "prefix_event", "Invent quote on before-quote stop",
     lambda v, d: prefix_terminal(v, d) and v["terminal"].get("stop") == "before-quote",
     lambda v, d: change(v, requested=[1, 0])),
    ("F60", "D18", "prefix_event", "Report reversed pair ordering at stop",
     prefix_terminal, lambda v, d: change(v, committed_pair=v["committed_pair"][::-1])),
    ("F61", "D19", "cut_order", "Close subjects from outside in",
     lambda v, d: bool(d["written"]), lambda v, d: list(d["written"])),
    ("F62", "D19", "cut_order", "Post an analysis cut after a paid unmatched failure",
     lambda v, d: d["end"] == "failed", lambda v, d: ["d.r"]),
    ("F63", "D20", "delivery", "Terminal buffer one byte short",
     completed, lambda v, d: rfr(v, value=v[0][:-1])),
    ("F64", "D20", "delivery", "Flush exact bytes before render-complete (timing-only control)",
     completed, lambda v, d: rfr(v, order=v[3][::-1])),
    ("F65", "D20", "delivery", "Fake clean completion after a full-byte send failure",
     lambda v, d: v[1] == 3 and v[0] == d["assembled"], lambda v, d: rfr(v, status=0, err=b"")),
    ("F66", "D20", "delivery", "Send last record before its value has been fully written",
     lambda v, d: completed(v, d) and len(d["packed"]) >= 2,
     lambda v, d: rfr(v, value=b"".join(d["packed"][:-1]) + d["packed"][-1][:20])),
    ("F67", "D21", "delivery", "Lose the byte at artificial 64-byte block boundary",
     lambda v, d: completed(v, d) and len(v[0]) > 64,
     lambda v, d: rfr(v, value=v[0][:64] + v[0][65:])),
    ("F68", "D21", "delivery", "Resend projection after delivery failure",
     lambda v, d: v[1] == 3, lambda v, d: rfr(v, value=v[0] + d["packed"][-1])),
    ("F69", "D21", "delivery", "Append stderr diagnostic to stdout",
     lambda v, d: bool(v[2]), lambda v, d: rfr(v, value=v[0] + v[2], err=b"")),
    ("F70", "D21", "delivery", "Replace original storage/delivery failure status with internal status",
     lambda v, d: v[1] in (3, 4), lambda v, d: rfr(v, status=5)),
    # Deliberately unexercised: there is no legal historical/candidate observation
    # of a host counter converting to a string above its actual host maximum.
    ("F71", "D07", "prefix_event", "Formed high ordinal narrowed to machine width",
     lambda v, d: formed(v, d) and v["reference"][1] >= (1 << 64),
     lambda v, d: change(v, reference=["formed", 0])),
]
