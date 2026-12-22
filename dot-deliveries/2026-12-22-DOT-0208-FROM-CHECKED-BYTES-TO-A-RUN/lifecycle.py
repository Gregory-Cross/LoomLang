"""Finite independent ledger model for ordinary lifecycle outcomes (not Loom).
No OS, files, actual launches, timings, repository imports, or subprocesses.
This models the frozen assurance contract, not the existing authorization gate.
"""
from dataclasses import dataclass
from itertools import product

@dataclass(frozen=True)
class Start:
    name: str
    scheduled: bool = True
    prelaunch: str = "ready"
    # When launched, independent abstract observations:
    observed_ready: bool = True
    checked_capture: bool = True
    stdin: str = "complete"
    stdout: str = "complete"
    stderr: str = "complete"
    observation: str = "complete"
    termination: str = "observed"
    cleanup: str = "confirmed"
    exit_kind: str = "projection"
    comparison: str = "equal"

@dataclass(frozen=True)
class Disposition:
    category: str
    reason: str
    semantic: str
    cleanup: str


def classify(s):
    """One disposition, separate semantic claim and cleanup qualification."""
    def stopped(category, reason, cleanup):
        return Disposition(category, reason, "not established", cleanup)
    if not s.scheduled:
        return stopped("NOT RUN", "not scheduled", "no child")
    if s.prelaunch != "ready":
        return stopped("WITHHELD", s.prelaunch, "no child")
    if s.cleanup != "confirmed":
        return stopped("INCOMPLETE", "cleanup unconfirmed", s.cleanup)
    if not s.observed_ready:
        return stopped("INCOMPLETE", "readiness unavailable", s.cleanup)
    if not s.checked_capture:
        return stopped("INCOMPLETE", "origin not qualified", s.cleanup)
    for channel, value in (("stdin", s.stdin), ("stdout", s.stdout),
                           ("stderr", s.stderr), ("observation", s.observation)):
        if value != "complete":
            category = "CAPPED" if value == "cap" else "INCOMPLETE"
            return stopped(category, channel + " " + value, s.cleanup)
    if s.termination != "observed":
        category = "CAPPED" if s.termination == "deadline" else "INCOMPLETE"
        return stopped(category, "termination " + s.termination, s.cleanup)
    if s.exit_kind in ("delivery failure", "storage exhaustion", "internal exception"):
        return stopped("INCOMPLETE", s.exit_kind, s.cleanup)
    if s.exit_kind not in ("projection", "pre-entry report", "diagnostic"):
        return stopped("INCOMPLETE", "unclassified exit", s.cleanup)
    if s.comparison == "not checked":
        return stopped("INCOMPLETE", "comparison unavailable", s.cleanup)
    if s.comparison != "equal":
        return stopped("MISMATCH", "record differs", s.cleanup)
    # A correctly diagnosed refusal can be a passed *test*. It is not a program result.
    if s.exit_kind == "diagnostic":
        return Disposition("EXPECTED DIAGNOSTIC", "complete matched diagnostic",
                           "no program result", s.cleanup)
    return Disposition("MATCHED", "complete matched record",
                       "selected record only", s.cleanup)


# Before running, each benign scenario has a separate expected primary disposition.
CASES = [
    (Start("ordinary return"), "MATCHED", "complete matched record"),
    (Start("specified pre-entry report", exit_kind="pre-entry report"), "MATCHED", "complete matched record"),
    (Start("expected document refusal", exit_kind="diagnostic"), "EXPECTED DIAGNOSTIC", "complete matched diagnostic"),
    (Start("not offered for measurement", scheduled=False), "NOT RUN", "not scheduled"),
    (Start("source unavailable", prelaunch="source unavailable"), "WITHHELD", "source unavailable"),
    (Start("offer unavailable", prelaunch="offer unavailable"), "WITHHELD", "offer unavailable"),
    (Start("export unavailable", prelaunch="export unavailable"), "WITHHELD", "export unavailable"),
    (Start("static comparison incomplete", prelaunch="static comparison incomplete"), "WITHHELD", "static comparison incomplete"),
    (Start("receipt not found", prelaunch="receipt absent"), "WITHHELD", "receipt absent"),
    (Start("gate limit", prelaunch="gate resource bound"), "WITHHELD", "gate resource bound"),
    (Start("pin open unavailable", prelaunch="pin open unavailable"), "WITHHELD", "pin open unavailable"),
    (Start("launch unavailable", prelaunch="launch unavailable"), "WITHHELD", "launch unavailable"),
    (Start("readiness not observed", observed_ready=False), "INCOMPLETE", "readiness unavailable"),
    (Start("ordinary origin evidence missing", checked_capture=False), "INCOMPLETE", "origin not qualified"),
    (Start("short ordinary transfer", stdin="short"), "INCOMPLETE", "stdin short"),
    (Start("stdin write failure", stdin="error"), "INCOMPLETE", "stdin error"),
    (Start("stdin EOF unconfirmed", stdin="no EOF"), "INCOMPLETE", "stdin no EOF"),
    (Start("stdout cap", stdout="cap"), "CAPPED", "stdout cap"),
    (Start("stderr cap", stderr="cap"), "CAPPED", "stderr cap"),
    (Start("stdout read failure", stdout="error"), "INCOMPLETE", "stdout error"),
    (Start("stderr read failure", stderr="error"), "INCOMPLETE", "stderr error"),
    (Start("stdout EOF unconfirmed", stdout="no EOF"), "INCOMPLETE", "stdout no EOF"),
    (Start("stderr EOF unconfirmed", stderr="no EOF"), "INCOMPLETE", "stderr no EOF"),
    (Start("record capture incomplete", observation="prefix only"), "INCOMPLETE", "observation prefix only"),
    (Start("observation unavailable", observation="unavailable"), "INCOMPLETE", "observation unavailable"),
    (Start("completion deadline", termination="deadline"), "CAPPED", "termination deadline"),
    (Start("completion unknown", termination="unknown"), "INCOMPLETE", "termination unknown"),
    (Start("worker cleanup unconfirmed", cleanup="worker unknown"), "INCOMPLETE", "cleanup unconfirmed"),
    (Start("process cleanup unconfirmed", cleanup="process unknown"), "INCOMPLETE", "cleanup unconfirmed"),
    (Start("delivery failed", exit_kind="delivery failure"), "INCOMPLETE", "delivery failure"),
    (Start("storage exhausted", exit_kind="storage exhaustion"), "INCOMPLETE", "storage exhaustion"),
    (Start("internal failure", exit_kind="internal exception"), "INCOMPLETE", "internal exception"),
    (Start("exit meaning unqualified", exit_kind="unknown"), "INCOMPLETE", "unclassified exit"),
    (Start("independent comparison absent", comparison="not checked"), "INCOMPLETE", "comparison unavailable"),
    (Start("legitimate arithmetic discrepancy", comparison="different"), "MISMATCH", "record differs"),
    (Start("diagnostic disagrees", exit_kind="diagnostic", comparison="different"), "MISMATCH", "record differs"),
]


def main():
    categories = {}
    names = set()
    for case, expected, reason in CASES:
        assert case.name not in names
        names.add(case.name)
        got = classify(case)
        assert (got.category, got.reason) == (expected, reason), (case, got)
        assert got.semantic == ("selected record only" if expected == "MATCHED" else
                                "no program result" if expected == "EXPECTED DIAGNOSTIC" else "not established")
        categories[got.category] = categories.get(got.category, 0) + 1
        print(f"{case.name} | {got.category} | {got.reason} | {got.semantic} | {got.cleanup}")
    print("single outcomes:", len(CASES), "categories:", sorted(categories.items()))
    # Bounded Boolean abstraction of capture completion. No real image or path.
    # Check independently using all prerequisites rather than the code's branch priority.
    cap_cases = success = 0
    for flags in product((False, True), repeat=8):
        ready, origin, si, so, se, obs, term, clean = flags
        s = Start("completion abstraction", observed_ready=ready, checked_capture=origin,
                  stdin="complete" if si else "unknown",
                  stdout="complete" if so else "unknown",
                  stderr="complete" if se else "unknown",
                  observation="complete" if obs else "unknown",
                  termination="observed" if term else "unknown",
                  cleanup="confirmed" if clean else "unknown")
        got = classify(s)
        assert (got.category == "MATCHED") == all(flags), (flags, got)
        assert (got.semantic != "not established") == all(flags)
        cap_cases += 1
        success += int(got.category == "MATCHED")
    assert (cap_cases, success) == (256, 1)
    print("completion abstractions:", cap_cases, "fully qualified:", success)
    print("All model checks PASS. Actual Loom: NOT RUN.")

if __name__ == "__main__":
    main()
