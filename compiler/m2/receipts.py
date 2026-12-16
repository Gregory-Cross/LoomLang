"""Read-only replay comparison. Inputs are independently selected receipt bytes."""
import json
import re
from compare import judge
from development.twins import MAP_SHA, require, sha


def binding(data):
    return dict(bytes=len(data), sha256=sha(data))


def same(data, item):
    return all(item.get(k) == v for k, v in binding(data).items())


def frozen_table(raw):
    require(sha(raw) == MAP_SHA, "unselected mapping")
    return json.loads(raw)


def intake(raw_mapping, row, receipt, manifest, *, route, wrapper_exit,
           plan_sha256, comparison_sha256, control=None, arm=None):
    """Verify a sealed launcher receipt before comparing its live record.

    The caller checks the outer receipt seal and supplies independent plan,
    static comparison and route bindings. The whole live digest for overflow
    is recorded by the reader. Discarded bytes cannot be reconstructed.
    """
    table = frozen_table(raw_mapping)
    frozen = table["rows"][row - 1]
    ident = frozen["identity"]
    require(frozen["row"] == row and ident["mode"] == route, "recorded route")
    require(receipt["plan_sha256"] == plan_sha256 and
            receipt["comparison_sha256"] == comparison_sha256, "independent selection")
    state = receipt["capture"].copy()
    g = receipt["g2"]
    require(same(manifest, g["manifest"]), "manifest bytes")
    src = json.loads(manifest)
    require(src["mapping"] == MAP_SHA and src["tag"] == ident["tag"]
            and src["control"] == g["control"] == receipt["control"] == control
            and src["arm"] == g["arm"] == arm, "wrong source set or arm")
    if control is not None:
        require(src["row"] == row, "wrong control row")
    require(receipt["build"] and src["edition"] == table["edition"], "edition binding")
    if control == "19b":
        require(src["counter_offset"] == arm, "wrong manifest offset")
    require(g["image_sha256"] == receipt["image"]["sha256"], "image binding")
    wire = binding(b"{}\n") if control == "29a" else frozen["offer"]
    require(all(receipt["offered_wire"][k] == wire[k] for k in ("bytes", "sha256")),
            "wrong offered wire")
    live = bytes.fromhex(receipt["live"]["hex"])
    out, err = (bytes.fromhex(receipt.get(k, {}).get("hex", "")) for k in ("stdout", "stderr"))
    if state["launched"]:
        code = state["exit"]
        try:
            ok = (code == receipt["terminal_exit"]
                  and receipt["exit_sha256"] == sha(str(code).encode("ascii"))
                  and same(out, receipt["stdout"]) and same(err, receipt["stderr"])
                  and state["challenge"] == receipt["environment"]["LOOM_M2_CHALLENGE"]
                  and state["live_bytes"] == receipt["live"]["bytes"]
                  and state["overflow"] == (state["live_bytes"] > 4096)
                  and len(live) == min(state["live_bytes"], 4096)
                  and re.fullmatch("[0-9a-f]{64}", receipt["live"]["sha256"])
                  and (state["overflow"] or same(live, receipt["live"])))
            state["digests_ok"] = bool(state["digests_ok"] and ok)
        except (KeyError, TypeError):
            state["digests_ok"] = False
    sample = dict(state=state, live=live, stdout=out, stderr=err)
    observed = judge(table, row, **sample, control=control, arm=arm)
    sent = receipt.get("actual_child_stdin", {})
    transferred = (sent.get("EOF") and sent.get("final")
                   and all(sent.get(k) == wire[k] for k in ("bytes", "sha256")))
    attested = (receipt["status"] == "ATTESTED" and transferred
                and receipt["process"] == receipt["completed_process"] == receipt["loaded"]["process"]
                and receipt["exit"] == state["exit"])
    captured = (same(out, frozen["compared"]["stdout"]) and same(err, frozen["compared"]["stderr"])
                and state["exit"] == frozen["child_exit"])
    reference = frozen["reference"]
    if state["exit"] in (3, 4) or not attested:
        conclusion = "incomplete"
    elif (state["exit"] == 0 and same(out, reference["stdout"]) and same(err, reference["stderr"])):
        conclusion = "agreement"
    else:
        conclusion = "established mismatch"
    report = dict(row=row, route=route, wrapper_exit=wrapper_exit, control=control, arm=arm,
                  comparison=observed, capture_matches=captured, conclusion=conclusion,
                  expected_conclusion=frozen["conclusion"], attested=bool(attested))
    if control is None:
        report["row_pass"] = bool(attested and captured and wrapper_exit == ident["wrapper_exit"]
                                  and conclusion == frozen["conclusion"]
                                  and observed["terminal_class"] == frozen["terminal_class"]
                                  and observed["cleanup"] == "PASS")
    return report, sample


def check_plant(table, report, sample, receipt):
    """Plant verification is separate from cleanup. Stop on the first discrepancy."""
    cid, arm = report["control"], report["arm"]
    rule = next(c for c in table["controls"] if c["id"] == cid)
    got = report["comparison"]
    state = sample["state"]
    # Check each unmodified launch before constructing a separate rebound 7.
    if cid == "7":
        require(report["attested"] and report["capture_matches"]
                and got["cleanup"] == "PASS" and got["terminal_class"] == rule["terminal_class"],
                "unbalanced original for control 7")
        return
    require(got["terminal_class"] == rule["terminal_class"], "class disagreement")
    cleanup, first = rule["cleanup"], rule["first_detector_phase"]
    counts = rule["counts"]
    if cid == "19b":
        spec = next(a for a in rule["arms"] if a["K"] == arm)
        first, cleanup, counts = spec["first"], spec["cleanup"], spec["normalized"]
        require(all(got["record"][k] == v for k, v in spec["raw"].items()), "raw offset counts")
        require(got["record"]["evidence"] == spec["evidence"], "offset evidence")
    if cid == "5":
        counts = next(a["counts"] for a in rule["arms"] if a["arm"] == arm)
    if cleanup == "PASS":
        first = "all checks"
    elif "I-5" in first:
        first = "I-5"
    elif "condition " in first:
        first = re.search(r"condition ([1-8])", first)[1]
    require((got["first"], got["cleanup"]) == (first, cleanup), "first detector or cleanup")
    if cid == "30":
        require("attempted_image" in receipt and not state["launched"] and not sample["live"]
                and receipt.get("check") == "pin selected file read-only"
                and receipt.get("winerror") in (2, 3), "missing-path plant")
        return
    require(state["digests_ok"], "incomplete digest receipt")
    if cid in ("12b", "27"):
        # Inspect the delivered pre-kill line separately. Never replace the
        # actual interruption verdict or infer a successful launch from it.
        frozen = table["rows"][report["row"]-1]
        require(same(sample["stdout"], frozen["compared"]["stdout"])
                and same(sample["stderr"], frozen["compared"]["stderr"]), "pre-kill streams")
        require(state["killed"] and receipt["input_released"] and receipt["actual_child_stdin"]["EOF"]
                and receipt["process"] == receipt["loaded"]["process"], "kill after release")
        line = json.loads(sample["live"])
        require(line["challenge"] == state["challenge"] and line["evidence"] == "ok"
                and line["stdout_bytes"] == len(sample["stdout"]) and sample["live"].endswith(b"\n")
                and all(line[k] == v for k, v in counts.items()), "balanced record before kill")
        return
    require(report["attested"], "unexpected launcher failure")
    expected_wrapper = table["rows"][report["row"]-1]["identity"]["wrapper_exit"]
    require(report["wrapper_exit"] == expected_wrapper, "wrong wrapper result")
    if rule["stop"]:
        require(got["stop_matches"], "wrong planted stop, prefix, exit or diagnostic")
    elif cid == "29a":
        require(state["exit"] == 2 and sample["stderr"] ==
                b"m1 child: invalid M1-offer-1 envelope\r\n" and not sample["stdout"], "bad envelope")
    else:
        require(report["capture_matches"], "unexpected change to child capture")
    if got["counts"] is not None:
        require(all(got["counts"][k] == v for k, v in counts.items()), "frozen control counts")
    if cid in ("2", "20"):
        require(got["record"]["evidence"] ==
                {"2": "inconsistent-snapshot", "20": "negative-balance"}[cid], "wrong evidence")
    if cid in ("6", "13", "15b", "15c", "22b"):
        require(state["eof"] and state["eof_before_deadline"], "incomplete capture")
    if cid == "6":
        require(state["live_bytes"] == 0, "missing-line plant")
    if cid == "13":
        require(sample["live"] and not sample["live"].endswith(b"\n"), "truncation plant")
    if cid == "15c":
        require(state["overflow"] and state["live_bytes"] == 6000, "15c exact overflow")
    if cid == "22b":
        require(state["live_bytes"] == 4096 and receipt["late_reader_after_exit"], "22b HOLD")


def distinct(left, right):
    require(left["process"] != right["process"] and left["offered_wire"] == right["offered_wire"]
            and left["capture"]["challenge"] != right["capture"]["challenge"], "launch pair")
