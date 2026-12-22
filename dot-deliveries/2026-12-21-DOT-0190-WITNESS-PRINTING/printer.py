"""A terminal-only reference model, not Loom's evaluator or installed REF printer.

SOURCES: E3 EDITION.md 77–110, 116–128; PROGRAM-INPUT.md 72, 149, 210–222;
LINKED-EXACT.md 3–7.  Compound notation from CASES-ANALYSIS-CHOICE.md 163–165
is a declared stand-in for E3's unlisted REF 5221–46.  Successful outer
envelopes, access shape and prefix records below are stand-ins, never
canonical E3 byte predictions.  The E3-d one-ground pre-entry line is not
a stand-in when batch/start and report are taken from an admitted input.
"""
import json


CAP_PATHS = 8192
CAP_LEVEL = 64
CAP_BYTES = 300000


def same(tag, value, **facts):
    return value


def encode(value, hook=same, location=()):
    """E3-d byte convention over a finite allowed JSON value."""
    if value is None:
        return b"null"
    if value is True:
        return b"true"
    if value is False:
        return b"false"
    if type(value) is int:
        if value < 0:
            raise ValueError("naturals only")
        return hook("digits", str(value), loc=location, n=value).encode("ascii")
    if isinstance(value, str):
        if any(ord(c) < 32 or 0xD800 <= ord(c) <= 0xDFFF for c in value):
            raise ValueError("not an allowed output string")
        value = hook("scalar_utf8", value, loc=location)
        escaped = hook(
            "scalar_escape", value.replace("\\", "\\\\").replace('"', '\\"'),
            raw=value, loc=location,
        )
        return ('"' + escaped + '"').encode("utf-8", errors="strict")
    if len(location) > CAP_LEVEL:
        raise ValueError("CAPPED: object depth")
    if isinstance(value, list):
        values = hook("array_order", value, loc=location)
        return b"[" + b",".join(encode(x, hook, (*location, i)) for i, x in enumerate(values)) + b"]"
    if isinstance(value, dict):
        keys = hook("object_order", sorted(value, key=lambda k: k.encode("utf-8")), written=list(value), loc=location)
        gap = hook("compact_gap", b"", loc=location)
        return b"{" + (b"," + gap).join(
            encode(k, hook, (*location, "key")) + b":" + gap + encode(value[k], hook, (*location, k)) for k in keys
        ) + b"}"
    raise ValueError("unsupported JSON value")


def line(record, hook=same):
    return encode(record, hook) + hook("lf", b"\n", kind=record.get("kind"))


class Output:
    def __init__(self, state, observer, hook=same):
        self.state = state
        self.pool = state.get("pool", {})
        self.mode = observer
        self.hook = hook
        self.accesses = []
        self.edges = 0
        self.paths = set()

    def render(self, ref, loc=(), argument=None, root=False, active=()):
        self.edges += 1
        if self.edges > CAP_PATHS or len(active) > CAP_LEVEL:
            raise ValueError("CAPPED: compound observation")
        if ref in active:
            raise ValueError("cyclic value is outside the catalogue domain")
        value = self.pool[ref]
        name = self.state.get("names", {}).get(ref, ["pool", ref])
        record = {"path": list(loc), "name": self.hook("access_name", name, ref=ref, loc=loc)}
        if argument is not None:
            record["failure_argument"] = self.hook("failure_index", argument, loc=loc)
        seen = ref in self.paths
        self.paths.add(ref)
        if self.hook("access_append", True, seen=seen, ref=ref, loc=loc, argument=argument):
            self.accesses.append(record)
        if type(value) is int:
            value = self.hook("numeric_value", value, loc=loc, root=root)
            if root:
                return self.hook("scalar_kind", value, loc=loc)
            return self.hook("nested_digits", str(value), loc=loc, n=value)
        do_repeat = self.hook("expand", True, seen=seen, loc=loc, ref=ref)
        if not do_repeat:
            return ref
        if value[0] == "tuple":
            fields = self.hook("tuple_order", value[1], ref=ref, loc=loc)
            begin, end = self.hook("tuple_brackets", ("⟨", "⟩"), fields=fields, loc=loc)
            rendered = [
                self.render(child, (*loc, i), argument, False, (*active, ref))
                for i, child in enumerate(fields)
            ]
            return begin + self.hook("field_sep", ",", fields=fields, loc=loc).join(rendered) + end
        if value[0] != "case":
            raise ValueError("unsupported node")
        _, choice, count, ordinal, child = value
        tag = self.hook("case_tag", (choice, ordinal), count=count, child=child, loc=loc)
        text = self.render(child, (*loc, 0), argument, False, (*active, ref))
        return tag[0] + "." + str(tag[1]) + self.hook("case_payload", "(" + text + ")", loc=loc)

    def terminal(self):
        hit = self.hook
        end = self.state["end"]
        if end["kind"] in ("held", "tool_error"):
            return None
        if end["kind"] == "pre-entry":
            report = hit("report_fields", end["report"], state=self.state)
            return dict(batch=self.state["batch"], start=self.state["start"], observer=self.mode,
                        kind="pre-entry", report=report)
        result = {}
        if end["kind"] == "returned":
            ref = hit("result_source", end["ref"], offered=self.state["offered_ref"])
            result["result"] = hit("result_content", self.render(ref, root=True), ref=ref)
        elif end["kind"] == "failed":
            args = hit("failure_args", end["refs"])
            result["failure"] = {
                "payload": {
                    "definition": hit("failure_definition", end["definition"]),
                    "arguments": [
                        self.render(r, ("arg", k), k, True) for k, r in enumerate(args, 1)
                    ],
                },
                "held": hit("failure_held", []),
            }
        elif end["kind"] in ("cut", "host-stop"):
            if hit("stop_traverse", False, kind=end["kind"]):
                self.render(self.state["offered_ref"], root=True)
            stop = {"axis": end["axis"]} if end["kind"] == "cut" else {"cause": end["cause"]}
            result["stop"] = hit("stop_fields", stop, kind=end["kind"])
        else:
            raise ValueError("unsupported end")
        result["public_actions"] = hit("public_actions", [])
        result["later_readable_state"] = hit("later_readable_state", {})
        include = hit("sample_present", self.mode == "linked-exact", observer=self.mode)
        if include:
            after = self.state.get("selected")
            sample = dict(selected_debit=after[0], available=after[1]) if after else dict(
                selected_debit=[0, 0], available=self.state["final"]
            )
            result.update(hit("sample", sample, selected=after, final=self.state["final"],
                              before_cleanup=self.state.get("before_cleanup")))
        context = self.state["context"]
        normal = dict(
            offered=context["offered"], selection=context["selection"], entry=context["entry"],
            choices=context["choices"], grant=context["grant"], admitted_input=context["admitted_input"],
            schedule=context["schedule"],
        )
        if "canonical_zero" in context:
            normal["canonical_zero"] = context["canonical_zero"]
        if "meaning_manifest" in context:
            normal["meaning_manifest"] = context["meaning_manifest"]
        return hit("envelope", dict(batch=self.state["batch"], start=self.state["start"], observer=self.mode,
                                    kind="public-projection",
                                    start_context=hit("context", normal, source=context),
                                    projection=hit("projection", result, end=end),
                                    private_projection_accesses=hit("accesses", self.accesses)))

    def stream(self):
        hit = self.hook
        prefix = [
            hit("prefix_event", record, pos=k)
            for k, record in enumerate(self.state.get("prefix", []), 1)
        ]
        order = self.state.get("pending_cuts", [])
        cuts = hit("cut_order", list(reversed(order)), written=order, end=self.state["end"]["kind"])
        cut_records = [{"kind": "private-structure", "phase": "analysis-subject-cut", "site": k} for k in cuts]
        terminal = self.terminal()
        records = prefix + cut_records + ([terminal] if terminal is not None else [])
        records = hit("record_order", records, terminal=terminal)
        packed = [line(r, hit) for r in records]
        emitted = b"".join(packed)
        if len(emitted) > CAP_BYTES:
            raise ValueError("CAPPED: wire")
        # Transport is an artificial observation seam, not a physical driver claim.
        fault = self.state.get("delivery", {})
        status = self.state.get("exit", 0)
        progress = ["render-complete", "flush"]
        err = b""
        if fault:
            fault = dict(fault)
            if fault["kind"] == "delivery":
                emitted = emitted[:fault.get("receive", len(emitted))]
                status, err, progress = 3, b"delivery-failure\n", ["render-complete", "send-failed"]
            elif fault["kind"] == "storage":
                emitted = b"".join(packed[:-1])
                status, err, progress = 4, b"storage-failure\n", ["prepare-failed", "not-published"]
            elif fault["kind"] == "internal":
                emitted = b"".join(packed[:-1])
                status, err, progress = 5, b"internal-failure\n", ["internal-failed"]
            else:
                raise ValueError("unknown artificial fault")
        emitted, status, err, progress = hit("delivery", (emitted, status, err, progress),
                                             assembled=b"".join(packed), fault=fault, packed=packed)
        return {
            "terminal": terminal,
            "projection_bytes_hex": None if not terminal or "projection" not in terminal else
                encode(terminal["projection"]).hex(),
            "accesses": self.accesses,
            "stdout_hex": emitted.hex(),
            "stderr_hex": err.hex(),
            "bytes": len(emitted),
            "exit": status,
            "transport_order": progress,
        }
