"""Separate pass/fail gate; capture launcher exit 0 means capture completed."""
import json, sys
from pathlib import Path

suite_path, checks_path, corrected_path = map(Path, sys.argv[1:])
s = json.loads(suite_path.read_bytes())
c = json.loads(checks_path.read_bytes())
r = json.loads(corrected_path.read_bytes())
s_ok=(len(s["suites"])==13 and sum(x["runs"] for x in s["suites"])==904 and not s["anomalies"]
      and all(x["raw_identity_matches"] and x["diagnostic_bytes"]==0 and x["incomplete"]==0 and x["nonzero"]==0 for x in s["suites"]))
c_ok=(c["runs"]==400 and len(c["rows"])==400 and all(
    x["incomplete"] is None and ((x["exit"]==0 and not x["diagnostic_bytes"])
        or (x["exit"]==2 and x["actual"].get("outcome")=="tool-error"))
    for x in c["rows"]))
r_ok=(r["old_runs"]==400 and r["corrected_mismatch_runs"]==0 and
      len(r["extra_derived_row_axis"])==40 and all(x["match"] for x in r["extra_derived_row_axis"]))
print(json.dumps(dict(suite_identity_pass=s_ok,checks_exit_and_bound_pass=c_ok,
                      corrected_prediction_pass=r_ok,original_prediction_pass=(c["mismatch_runs"]==0),
                      historical_capture_mismatch_runs=c["mismatch_runs"])))
raise SystemExit(not(s_ok and c_ok and r_ok))
