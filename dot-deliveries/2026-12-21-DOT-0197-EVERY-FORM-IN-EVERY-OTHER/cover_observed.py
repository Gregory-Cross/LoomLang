"""Measure simultaneous logical calls in the sealed positive coverage deck."""

import argparse
import json
from pathlib import Path

from cover_replay import FOLDER, hash_file, line
from evaluator import evaluate


def counts(offer, trace, static):
    open_calls = {}
    active_frames = {}
    for reach in trace["reached"]:
        i = reach["reach_index"]
        parent = reach["parent"]
        if parent is None:
            assert reach["activation"] == 1
            open_calls[i] = 0
            active_frames[i] = 1
            continue
        j = parent["reach_index"]
        assert j < i
        entered_call_body = parent["role"] == "body" and parent["form"] in ("rule", "call-plain")
        assert (parent["activation"] != reach["activation"]) == entered_call_body
        # The generated call graph is non-recursive; no self-tail Jump can
        # replace an activation. Count a pending written call from its reach to
        # completion, whether still obtaining arguments or already in its body.
        open_calls[i] = open_calls[j] + reach["form"].startswith("call-")
        active_frames[i] = active_frames[j] + entered_call_body
    max_open = max(open_calls.values())
    max_frames = max(active_frames.values())
    assert max_open <= static["open_calls_upper_bound_excluding_entry"]
    assert max_frames <= static["def_depth_upper_bound"]
    assert trace["phase"] == "Return"
    assert len(trace["paid"]) == static["paid"] < 200
    return {
        "start": offer["start"], "paid_steps": len(trace["paid"]),
        "open_calls": max_open, "active_definition_frames_including_entry": max_frames,
        "reached_sites": len(trace["reached"]), "committed_pair": trace["committed_pair"],
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    cover = FOLDER / "coverage"
    summary = json.loads((cover / "COVER-SUMMARY.json").read_text(encoding="utf-8"))
    assert hash_file(FOLDER / "evaluator.py") == summary["author_evaluator_sha256"]
    rows = []
    for row in summary["offers"]:
        data = (FOLDER / Path(row["offer"])).read_bytes()
        rows.append(counts(json.loads(data), evaluate(data), row))
    record = line(rows) + "\n"
    path = cover / "COVER-OBSERVED.json"
    if args.verify:
        assert path.read_text(encoding="utf-8") == record
    else:
        path.write_text(record, encoding="utf-8", newline="\n")
    print("logical max open written calls", max(row["open_calls"] for row in rows),
          "; definition frames incl. entry", max(row["active_definition_frames_including_entry"] for row in rows),
          "; paid steps", max(row["paid_steps"] for row in rows))


if __name__ == "__main__":
    main()
