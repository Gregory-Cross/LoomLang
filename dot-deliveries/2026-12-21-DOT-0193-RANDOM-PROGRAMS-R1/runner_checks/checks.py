"""Bounded replay of runner and new shrink witnesses (ordinary tool tests only)."""
from contextlib import redirect_stdout
from copy import deepcopy
import io
import json
from pathlib import Path
import sys
from time import monotonic

HERE = Path(__file__).absolute().parent
sys.path.insert(0, str(HERE.parent))

from generator import A, B8, Build, F, I, L, Ltr, T, V, rare_controls
from model import evaluate
from runner import decode_answer, judge, logical_view, main, run_deck
from shrinker import OBSERVERS, document_bytes, shrink


def adapter(kind):
    return [sys.executable, "-B", str(HERE/"standins.py"), kind]


def source_doc(profile=A, *, w=2, c=0, value=9):
    g = Build(profile, 19380, 1)
    d = g.finish(L(value))
    d["grant"] = {"W":w, "C":c}
    d["selection"] = ["d", "n0", 1]
    return d


def compare_transport():
    d = source_doc()
    for o in OBSERVERS:
        assert judge(d, o, adapter("hand"))["kind"] == "pass", o
    checks = ("right", "wrong", "hang", "crash", "stdout-cap", "stderr-cap",
              "malformed", "duplicate", "trailer")
    wanted = ("pass", "wrong", "timeout", "crash", "stdout-cap", "stderr-cap",
              "malformed", "malformed", "malformed")
    out = {}
    for mode, expect in zip(checks, wanted, strict=True):
        r = judge(d, "linked-exact", adapter(mode), timeout=.5, stdout_cap=256, stderr_cap=256)
        assert r["kind"] == expect, (mode, r)
        if mode == "crash":
            assert r["returncode"] == 7
        if mode == "stdout-cap":
            assert r["stdout_bytes"] == 257 and r["stderr_bytes"] == 0
        if mode == "stderr-cap":
            assert r["stderr_bytes"] == 257 and r["stdout_bytes"] == 0
        out[mode] = r["kind"]
    assert judge(source_doc(value=1), "ordinary", adapter("wrong-type"))["kind"] == "wrong"
    pre = deepcopy(d)
    del pre["grant"]["C"]
    assert evaluate(pre,"linked-exact",evidence=False)["status"] == "pre-entry"
    assert judge(pre,"linked-exact",adapter("right"))["kind"] == "pass"
    tool = next(r["document"] for r in rare_controls(profile="a3b-pair") if r["stratum"].endswith(":B14:direct"))
    assert evaluate(tool,"ordinary",evidence=False)["status"] == "tool-model"
    assert judge(tool,"ordinary",adapter("right"))["kind"] == "pass"

    # Same deck keeps running after each ordinary timeout. Other observer must
    # still receive a correct response, for both fresh documents.
    r = run_deck(1937001, 2, adapter("conditional"), profile=A, timeout=.5,
                 seconds=5, shrink_attempts=0)
    assert r["counts"] == {"timeout":2,"pass":2}, r["counts"]
    assert r["random_documents_started"] == 2
    timed = run_deck(1937001, 2, adapter("hang"), profile=A, timeout=2,
                     seconds=.25, shrink_attempts=0)
    assert timed["status"] == "CAPPED" and timed["counts"].get("total-budget") == 1
    assert judge(d, "ordinary", [str(HERE/"not-a-program")])["kind"] == "launch-error"
    for data in (
        b'{"status":"classified","projection":{"x":NaN}}\n',
        b'{"status":"classified","projection":{"x":1.5}}\n',
        b'{"status":"classified","projection":{"x":"\\ud800"}}\n',
        b'{"status":"tool-model","projection":null,"ground_count":true}\n',
        b'{"status":"classified","projection":{}}',
    ):
        try:
            decode_answer(data)
        except ValueError:
            pass
        else:
            raise AssertionError(data)
    return {"control_kinds":out, "hand_observations":2, "continuation_counts":r["counts"],
            "budget_class":timed["status"], "strict_parser_refusals":5,
            "wrong_type":True, "launch_error":True, "intentional_nonruntime_replies":2}


def cli_check():
    out = io.StringIO()
    args = ["--seed","1937002","--count","6","--no-rare","--seconds","15","--shrink-attempts","4"]
    with redirect_stdout(out):
        status = main([*args,"--",*adapter("right")])
    res = json.loads(out.getvalue())
    assert status == 0 and res["status"] == "GREEN-LOGICAL-ONLY"
    assert res["counts"] == {"pass":12}, res
    # Non-stratified six-case seed need not hit every profile. Exercise each
    # route separately rather than changing the source seed after observation.
    single = {}
    for profile in (A, "a3b-pair", B8):
        out = io.StringIO()
        with redirect_stdout(out):
            code = main(["--seed","1937002","--count","2","--seconds","8",
                         "--profile",profile,"--no-rare","--",*adapter("right")])
        per = json.loads(out.getvalue())
        assert code == 0 and per["counts"] == {"pass":4} and set(per["profiles"]) == {profile}, per
        single[profile] = per["counts"]

    out = io.StringIO()
    fixed_b8 = sum(1 for _ in rare_controls(profile=B8))
    assert fixed_b8 > 0
    with redirect_stdout(out):
        fixed_code = main(["--seed","1937002","--count","1","--seconds","15",
                          "--profile",B8,"--",*adapter("right")])
    with_fixed = json.loads(out.getvalue())
    assert fixed_code == 0 and with_fixed["counts"] == {"pass":2*(1+fixed_b8)}, with_fixed
    assert with_fixed["fixed_documents_started"] == fixed_b8
    out = io.StringIO()
    with redirect_stdout(out):
        code = main([*args,"--profile",A,"--",*adapter("wrong")])
    failure = json.loads(out.getvalue())
    assert code == 1 and failure["counts"] == {"wrong":12}
    first = failure["first_by_kind"]["wrong"]
    mini = first["minimization"]
    assert mini["predicate_calls"] <= 5 and mini["attempts"] <= 4
    assert mini["final_bytes"] <= mini["initial_bytes"]
    assert first["index"] == 1 and first["observer"] == "ordinary"
    assert failure["random_documents_started"] == 6
    return {"right-cli":res["counts"],"right-by-profile":res["profiles"],
            "separate-profile-cli":single,"default-b8-fixed-documents":fixed_b8,
            "default-b8-cli":with_fixed["counts"],"wrong-cli":failure["counts"],"first-wrong":{"row":first["index"],
            "observer":first["observer"],"before":mini["initial_bytes"],"after":mini["final_bytes"],
            "reducer_stop":mini["stop"]}}


def fresh_shrinks():
    labels = (
        (1, "literal pays when work just exhausted", 1, L(9)),
        (2, "local pays when work just exhausted; unused definition", 1, I),
        (3, "structural let does not debit", 3, Ltr(L(3), lambda s:I)),
        (4, "let forwards body rather than initializer; redundant nested let", 30,
         Ltr(L(4), lambda s:Ltr(L(9),lambda t:L(6)))),
        (6, "callee does not pay a second entry", 4, F("f",L(9))),
        (21, "last legal Get index", 50, ("get",T(L(5),L(6),L(7)),L(2))),
    )
    emitted = []
    for i, (variant, description, work, body) in enumerate(labels,1):
        g = Build(A, 19390+i, 23)
        if variant == 2:
            g.definition("uncalled",("u",),L(89))
        if variant == 6:
            g.definition("f",("y",),I)
        d = g.finish(body)
        d["grant"] = {"W":work, "C":20}
        d["selection"] = ["d","entry",1]
        d["batch"] = "synthetic-0193-fresh-shrinks"
        never_mutate = deepcopy(d)

        def pair(c):
            return [logical_view(evaluate(c, "ordinary", mutant=n, evidence=False)) for n in (0, variant)]

        old = pair(d)
        assert all(v and v["status"]=="classified" for v in old) and old[0] != old[1], (variant, old)

        def still(c):
            good, other = pair(c)
            return good is not None and other is not None and good == old[0] and other == old[1]

        r = shrink(d,still,max_attempts=100)
        assert d == never_mutate
        assert r["final_bytes"] < r["initial_bytes"], (variant, r["stop"], r["reductions"])
        assert r["predicate_calls"] <= r["attempts"]+1 and r["attempts"] <= r["max_attempts"]
        m = r["document"]
        for observer in OBSERVERS:
            f = evaluate(m,observer,evidence=False)
            assert f["status"] == "classified"
        assert m["context"]["descriptors"] == d["context"]["descriptors"]
        assert still(m)
        if variant == 4:
            assert len(m["program"]["definitions"]["d"]["sites"]) < len(never_mutate["program"]["definitions"]["d"]["sites"])
        if variant == 2:
            assert "uncalled" in never_mutate["program"]["definitions"]
            assert "uncalled" not in m["program"]["definitions"]
        assert len(document_bytes(m)) == r["final_bytes"]
        emitted.append({"variant":variant,"difference":description,"document_before":never_mutate,
                        "preserved_ordinary_answers":old,"shrink":r})
    return emitted


def reducer_controls():
    calls = []
    test = lambda d:(calls.append(d) or False)
    one = source_doc()
    malformed = {"not":"a document"}
    bad = shrink(malformed, test)
    assert bad["stop"] == "invalid-initial" and bad["predicate_calls"] == 0
    result = shrink(one, test)
    assert result["stop"] == "initial-predicate-false" and result["predicate_calls"] == 1 and result["attempts"] == 0
    assert len(calls) == 1 and result["document"] == one
    scoped = Build(A,19401,1).finish(Ltr(L(4),lambda site:V(site)))

    def scope_probe(candidate):
        assert all(evaluate(candidate,o,evidence=False)["status"] == "classified" for o in OBSERVERS)
        return candidate == scoped

    scope = shrink(scoped, scope_probe)
    assert scope["invalid_candidates"] >= 1 and scope["final_bytes"] == scope["initial_bytes"]
    cap0 = shrink(one, lambda _:True, max_attempts=0)
    assert cap0["stop"] == "attempt-cap" and cap0["predicate_calls"] == 1 and cap0["attempts"] == 0
    expired = shrink(one, lambda _:True, deadline=monotonic()-1)
    assert expired["stop"] == "deadline" and expired["predicate_calls"] == 0
    cut = deepcopy(one)
    del cut["grant"]["W"]
    assert shrink(cut, lambda _:True)["stop"] == "invalid-initial"

    def keep_ground(d):
        return all(evaluate(d,o,evidence=False)["report"]["cause"] == "missing-required-grant" for o in OBSERVERS)

    ctrl = shrink(cut, keep_ground, allow_single_ground=True)
    assert ctrl["final_bytes"] < ctrl["initial_bytes"] and keep_ground(ctrl["document"])
    b8 = source_doc(B8)
    def b8_probe(c):
        assert c["builtin_pool"] == b8["builtin_pool"]
        assert all(evaluate(c,o,evidence=False)["status"] == "classified" for o in OBSERVERS)
        return True
    minb8 = shrink(b8, b8_probe)
    assert minb8["final_bytes"] < minb8["initial_bytes"] and minb8["document"]["context"]["descriptors"]["profile"] == B8
    malformed_b8 = deepcopy(b8)
    malformed_b8["builtin_pool"] = []
    no_b8_probe = shrink(malformed_b8, lambda _ : (_ for _ in ()).throw(AssertionError("invalid B8 probe")))
    assert no_b8_probe["stop"] == "invalid-initial" and no_b8_probe["predicate_calls"] == 0
    return {"invalid_initial_no_probe":True, "false_initial_no_candidates":True,
            "attempt_bound_zero":True,"deadline_before_probe":True,"invalid_scope_filtered_before_probe":True,
            "intentional_singleton_ground_preserved":True,"restricted_b8_stays_admitted":True,
            "unrooted_b8_constants_no_probe":True}


if __name__ == "__main__":
    out = {"transport":compare_transport(),"entry_point":cli_check(),
           "reducer_controls":reducer_controls(),"fresh_shrinks":fresh_shrinks()}
    print(json.dumps(out, ensure_ascii=True, indent=2, sort_keys=True))
