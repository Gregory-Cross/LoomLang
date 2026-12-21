#!/usr/bin/env python3
"""Finite author check of an abstract A-1 ticket ledger. No repository import or execution."""
from collections import Counter
from copy import deepcopy
from hashlib import sha256
from pathlib import Path
import argparse
import json
import resource

LIMIT_AS = 1 << 30
MAX_INPUT = 128 * 1024
MAX_CASES = 34
MAX_STEPS = 16
MODES = (0, 1)
TICKET_COLUMNS = ("box", "holder", "activation", "generation", "ordinal", "visit", "producer_site")
SITES = {
    "owner.empty": "runtime/a1_runtime.c:99",
    "owner.index": "runtime/a1_runtime.c:100",
    "owner.retired": "runtime/a1_runtime.c:102",
    "owner.generation": "runtime/a1_runtime.c:103",
    "owner.holder-pair": "runtime/a1_runtime.c:107",
    "owner.block": "runtime/a1_runtime.c:108",
    "release.empty": "runtime/a1_runtime.c:134",
    "move.empty": "runtime/a1_runtime.c:154",
    "before-move.transport": "machine/a1_emit.py:306; runtime/a1_runtime.c:598,614",
    "project.supplied-transport": "machine/a1_emit.py:322 (opaque call)",
    "project.supplied-resource": "machine/a1_emit.py:322 (opaque call)",
    "project.supplied-decline": "machine/a1_emit.py:322 (opaque call)",
}
KNOWN_CASE = {
    "unplanted-tail", "conditional-tail", "direct-helper-all-modes",
    "named-a11-development-only", "named-a9-development-only",
}


class Capped(Exception):
    pass


def load_limited(path):
    with path.open("rb") as f:
        raw = f.read(MAX_INPUT + 1)
    if len(raw) > MAX_INPUT:
        raise Capped(f"{path.name} exceeds {MAX_INPUT} input bytes")
    return json.loads(raw), sha256(raw).hexdigest()


def ticket(row=None):
    return dict(zip(TICKET_COLUMNS, row or [None, None, 0, 0, 0, 0, None], strict=True), assigned=False)


class Store:
    def __init__(self):
        self.index = {}
        self.states = {}

    def add(self, state):
        k = json.dumps(state, sort_keys=True, separators=(",", ":"))
        if k not in self.index:
            handle = f"S{len(self.index):03d}"
            self.index[k] = handle
            self.states[handle] = deepcopy(state)
        return self.index[k]


class Run:
    def __init__(self, base, case, mode, projectors, store):
        self.case = case
        self.mode = mode
        self.projectors = projectors
        self.store = store
        self.steps = []
        self.src = base["source"]
        self.phase_failure_history = []
        self.releases = []
        self.noops = []
        self.backstops = []
        self.observations = []
        self.projected = None
        self.guard = "not-reached"
        self.terminal_walk = None
        self.s = {
            "activation": base["activation"],
            "prefix": base["prefix"],
            "current_resolved_site": base["current_site"],
            "cells": deepcopy(base["cells"]),
            "tickets": [ticket(row) for row in base["tickets"]],
            "pool_holds": list(base["pool_holds"]),
            "refs": dict(base["block_refs"]),
            "normal_release_calls": 0,
            "backstop_calls": 0,
            "transport_stop": False,
            "resource": None,
            "source_fault_or_wrapper_why": None,
            "first_unsuccessful_edge": None,
            "phase": "root-active",
            "root_status": None,
            "wrapper_status": None,
            "public_projection": None,
        }
        assert len(self.s["cells"]) <= 6 and len(self.s["tickets"]) <= 8
        self.patch(case.get("patch"))
        self.initial = self.store.add(self.s)
        self.initial_audit = self.audit()

    def patch(self, key):
        if key is None:
            return
        c, t = self.s["cells"], self.s["tickets"]
        st = t[c[self.src][1]]
        if key == "source_empty":
            c[self.src] = None
        elif key == "source_index":
            c[self.src][1] = len(t)
        elif key == "retired":
            idx = c[self.src][1]
            self.s["refs"][st["box"]] -= 1  # Fixture has no live reference from the retired ticket.
            t[idx] = ticket()
            t[idx]["generation"] = 1
            c[self.src][2] = 1
        elif key == "source_generation":
            c[self.src][2] += 1
        elif key == "source_holder":
            st["holder"] = "root"
        elif key == "source_activation":
            st["activation"] += 1
        elif key == "source_block":
            c[self.src][0] = c["root"][0]
        elif key == "root_activation":
            t[c["root"][1]]["activation"] += 1
        elif key == "source_generation_and_holder":
            c[self.src][2] += 1
            st["holder"] = "root"
        else:
            raise ValueError(key)

    def audit(self):
        """Metamodel checks, not runtime checks. 'Shadow' cells are not read after return."""
        cells, tickets = self.s["cells"], self.s["tickets"]
        live = [i for i, t in enumerate(tickets) if t["box"] is not None]
        refs = Counter(self.s["pool_holds"]) + Counter(tickets[i]["box"] for i in live)
        consistent = all(self.s["refs"][b] == refs[b] for b in self.s["refs"])
        consistent = consistent and all(b in self.s["refs"] for b in refs)
        issues = []
        if self.s["phase"] == "root-active":
            for name, cell in cells.items():
                if cell is None:
                    continue
                b, slot, gen = cell
                if not 0 <= slot < len(tickets):
                    issues.append(f"cell.{name}.index")
                    continue
                t = tickets[slot]
                if t["box"] is None:
                    issues.append(f"cell.{name}.retired")
                    continue
                for field, predicate in (
                    ("generation", gen == t["generation"]),
                    ("holder", name == t["holder"]),
                    ("activation", t["activation"] == (0 if name == "result" else self.s["activation"])),
                    ("block", b == t["box"]),
                ):
                    if not predicate:
                        issues.append(f"cell.{name}.{field}")
            for slot in live:
                t = tickets[slot]
                if cells.get(t["holder"]) != [t["box"], slot, t["generation"]]:
                    issues.append(f"ticket.{slot}.unmatched-holder")
        return {
            "live_ticket_slots": live,
            "refcount_sum": sum(self.s["refs"].values()),
            "counts_equal_pool_plus_live_ticket_boxes": consistent,
            "root_active_cell_relation_violations": issues if self.s["phase"] == "root-active" else None,
        }

    def begin(self, operation, site, **extra):
        if len(self.steps) >= MAX_STEPS:
            raise Capped(f"{self.case['id']} mode {self.mode}: {MAX_STEPS} steps")
        row = dict(step=len(self.steps) + 1, operation=operation, source=site,
                   before=self.store.add(self.s), checks=[], **extra)
        return row

    @staticmethod
    def check(row, key, pred):
        row["checks"].append([key, bool(pred)])
        return pred

    def end(self, row, **extra):
        row.update(after=self.store.add(self.s), desk_predicates=self.audit(), **extra)
        self.steps.append(row)

    def bad(self, row, edge, diagnostic=None, supplied=False):
        record = {
            "edge": edge, "source": SITES[edge], "step": row["step"],
            "operation": row["operation"], "source_diagnostic": diagnostic,
            "evidence": "supplied-boundary-response" if supplied else "source-rule",
        }
        if self.s["first_unsuccessful_edge"] is None:
            self.s["first_unsuccessful_edge"] = record
        if not supplied:
            self.s["source_fault_or_wrapper_why"] = diagnostic
        self.phase_failure_history.append(record)
        row["unsuccessful_edge"] = record

    def owner(self, row, name):
        cell = self.s["cells"][name]
        if not self.check(row, "owner.cell-populated@99", cell is not None):
            self.bad(row, "owner.empty", f"empty read source {label(name)}")
            return None
        b, slot, gen = cell
        if not self.check(row, "owner.ticket-index-in-range@100", 0 <= slot < len(self.s["tickets"])):
            self.bad(row, "owner.index", "ticket index")
            return None
        t = self.s["tickets"][slot]
        if not self.check(row, "owner.ticket-live@102", t["box"] is not None):
            self.bad(row, "owner.retired", "retired ticket")
            return None
        if not self.check(row, "owner.generation-equal@103", t["generation"] == gen):
            self.bad(row, "owner.generation", "ticket generation")
            return None
        if not self.check(row, "owner.holder-equal@107", t["holder"] == name):
            self.bad(row, "owner.holder-pair", "holder pair")
            return None
        expected = 0 if name == "result" else self.s["activation"]
        if not self.check(row, "owner.activation-equal@107", t["activation"] == expected):
            self.bad(row, "owner.holder-pair", "holder pair")
            return None
        if not self.check(row, "owner.block-equal@108", t["box"] == b):
            self.bad(row, "owner.block", "block comparison")
            return None
        return slot

    def move(self):
        row = self.begin("move", "runtime/a1_runtime.c:150-157; machine/a1_emit.py:320", cell=self.src)
        slot = self.owner(row, self.src)
        if slot is None:
            self.end(row, returned=False, move_guard=self.guard)
            return False
        if self.mode == 1:
            empty = self.check(row, "move.destination-empty@154", self.s["cells"]["result"] is None)
            self.guard = "passed" if empty else "failed"
            if not empty:
                self.bad(row, "move.empty", "full projection destination")
                self.end(row, returned=False, move_guard=self.guard)
                return False
        else:
            self.guard = "compiled-out"
        c, t = self.s["cells"], self.s["tickets"][slot]
        previous = c["result"]
        c["result"] = list(c[self.src])
        t["holder"], t["activation"] = "result", 0
        omit = self.case.get("mutation") == "omit_clear"
        if not omit:
            c[self.src] = None
        ops = {
            "transfer_slot": slot, "same_generation": t["generation"],
            "old_result_cell_shadow": previous, "source_cleared": not omit,
            "block_ref_delta": 0, "activation_assigned": 0,
        }
        self.end(row, returned=True, move_guard=self.guard, effects=ops)
        return True

    def drop(self, b):
        old = self.s["refs"][b]
        assert old > 0, ("abstract drop without reference", b)
        self.s["refs"][b] -= 1
        return {"block": b, "refs_before": old, "refs_after": old - 1, "abstract_last_ref": old == 1}

    def release(self, name, cleanup, emitter_site):
        label_ = f"{name}:" + ("cleanup" if cleanup else "ordinary")
        row = self.begin("release", f"runtime/a1_runtime.c:111-148; machine/a1_emit.py:{emitter_site}",
                         cell=name, cleanup=cleanup)
        c = self.s["cells"]
        if not self.check(row, "release.cell-populated@134", c[name] is not None):
            if cleanup:
                self.noops.append(label_)
                self.end(row, returned=True, effect="empty cleanup no-op; owner not called")
                return True
            self.bad(row, "release.empty", f"empty {label(name)}")
            self.end(row, returned=False, effect="ordinary empty; owner not called")
            return False
        slot = self.owner(row, name)
        if slot is None:
            self.end(row, returned=False)
            return False
        t = self.s["tickets"][slot]
        gen = t["generation"]
        c[name] = None
        self.s["tickets"][slot] = ticket()
        self.s["tickets"][slot]["generation"] = (gen + 1) % (1 << 32)
        self.s["normal_release_calls"] += 1
        self.releases.append(label_)
        self.end(row, returned=True, effects=dict(slot=slot, generation_before=gen,
                 generation_after=self.s["tickets"][slot]["generation"], **self.drop(t["box"])))
        return True

    def observe(self, target, release_ok=True):
        loc = "321" if target == "drop-result" else "323"
        row = self.begin("observe", f"machine/a1_emit.py:{loc}; runtime/a1.h:78-84")
        box_present = self.s["cells"]["result"] is not None
        value = (
            self.check(row, "early release returned true", release_ok)
            and self.check(row, "projection cell empty at A9", not box_present)
            if target == "drop-result"
            else self.check(row, "projection cell nonempty at A11", box_present)
        )
        data = dict(target=target, outcome=int(value), repetition=len(self.observations) + 1,
                    paid_prefix=self.s["prefix"], current_resolved_site=self.s["current_resolved_site"],
                    native_observed=False)
        self.observations.append(data)
        self.end(row, symbolic_U7=data)

    def project(self, phase, supplied):
        line = 322 if phase == "ordinary" else 329
        row = self.begin("project", f"machine/a1_emit.py:{line}; runtime/a1.h:124",
                         stage=phase, supplied=supplied)
        resp = self.projectors[supplied]
        self.s["transport_stop"] = resp["transport_stop"]
        self.s["resource"] = resp["resource"]
        self.s["public_projection"] = resp["public_projection"]
        self.projected = supplied
        self.check(row, "supplied projector result", resp["ok"])
        if not resp["ok"]:
            assert phase == "ordinary"  # Bottom of stop is not selected on this finite fixture list.
            self.bad(row, "project.supplied-" + supplied, supplied=True)
        self.end(row, returned=resp["ok"], destination_populated_at_boundary=self.s["cells"]["result"] is not None,
                 assumption="projector preserves modeled ticket/cell/ref state, prior fault, site and prefix",
                 body_read_or_run=False)
        return resp["ok"]

    def stop(self):
        row = self.begin("stop-gate", "machine/a1_emit.py:325-329")
        no_fault = self.check(row, "stop has no previous runtime fault", self.s["source_fault_or_wrapper_why"] is None)
        self.end(row)
        if not no_fault:
            return "M1_INVALID"
        for name in reversed(tuple(c for c in self.s["cells"] if c != "result")):
            if not self.release(name, True, 326):
                return "M1_INVALID"
        if self.s["transport_stop"] or self.s["resource"]:
            return "M1_INCOMPLETE" if self.release("result", True, 328) else "M1_INVALID"
        # Reached only for an unselected semantic-stop arm. Do not guess its projection response.
        raise ValueError("projection at the bottom of a bare stop: NOT RUN")

    def root(self):
        case = self.case
        mutation = case.get("mutation")
        if case.get("before_move") == "transport":
            row = self.begin("supplied-prior-step-stop", "runtime/a1_runtime.c:598,614; machine/a1_emit.py:306")
            self.s["transport_stop"] = True
            self.bad(row, "before-move.transport", supplied=True)
            self.end(row, returned=False)
            return self.stop()
        if not self.move() or not self.release("root", False, 320):
            return "M1_INVALID"
        if mutation == "A9":
            ok = self.release("result", False, 321)
            self.observe("drop-result", ok)
            if not ok:
                return "M1_INVALID"
        patch = case.get("after_move")
        if patch:
            row = self.begin("direct-helper-mutation", "authored symbolic control (no source edge)", mutation=patch)
            c = self.s["cells"]["result"]
            assert c is not None
            if patch == "result_generation":
                c[2] += 1
            else:
                assert patch == "result_activation"
                self.s["tickets"][c[1]]["activation"] = self.s["activation"]
            self.end(row)
        if not self.project("ordinary", case.get("projection", "success")):
            return self.stop() if self.s["transport_stop"] or self.s["resource"] else "M1_INVALID"
        if mutation == "A11":
            self.observe("keep-result")
        else:
            if not self.release("result", False, 324):
                return "M1_INVALID"
            if mutation == "release_twice" and not self.release("result", False, "324, synthetic repeat"):
                return "M1_INVALID"
        return "M1_DONE"

    def finish(self, status):
        row = self.begin("root-return", "machine/a1_emit.py:320-329")
        self.s["root_status"] = status
        self.s["phase"] = "root-returned"
        self.end(row, frame_cells_now_shadow_only=True)

        row = self.begin("wrapper-status", "runtime/a1_runtime.c:719-734")
        fault = self.s["source_fault_or_wrapper_why"]
        if self.check(row, "existing runtime fault before transport/resource", fault is not None):
            self.s["wrapper_status"] = "M1_INVALID"
        elif self.check(row, "transport or resource flag", self.s["transport_stop"] or self.s["resource"]):
            self.s["wrapper_status"] = "M1_INCOMPLETE"
            self.s["source_fault_or_wrapper_why"] = "record transport" if self.s["transport_stop"] else self.s["resource"]
        else:
            self.s["wrapper_status"] = status
        self.end(row, resource_and_transport_injection_wrapper_macros=False,
                 host_stop_out_of_scope=True)

        row = self.begin("close-walk", "runtime/a1_runtime.c:83-87")
        live = [i for i, t in enumerate(self.s["tickets"]) if t["box"] is not None]
        self.terminal_walk = len(live)
        self.end(row, live_walk_argument=len(live), live_slots=live)
        for slot in live:
            row = self.begin("close-backstop", "runtime/a1_runtime.c:88-90", slot=slot)
            t = self.s["tickets"][slot]
            assert t["box"] is not None
            effects = self.drop(t["box"])
            t["box"] = None  # No owner(), no cell clear, no generation increment.
            self.s["backstop_calls"] += 1
            self.backstops.append(slot)
            self.end(row, effects=dict(unchanged_generation=t["generation"], **effects))
        for b in tuple(self.s["pool_holds"]):
            row = self.begin("close-pool", "runtime/a1_runtime.c:92-93")
            self.s["pool_holds"].remove(b)
            self.end(row, effects=self.drop(b))
        row = self.begin("close-end", "runtime/a1_runtime.c:94-96,732-734")
        self.s["phase"] = "closed"
        self.end(row, returned_status=self.s["wrapper_status"], why=self.s["source_fault_or_wrapper_why"])

    def run(self):
        self.finish(self.root())
        origin = self.case["origin"]
        if not self.mode and origin.startswith("named-"):
            origin = "direct-helper-only-counterfactual-plant-in-mode-0"
        return {
            "id": self.case["id"], "development": self.mode, "origin": origin,
            "initial": self.initial, "initial_desk_predicates": self.initial_audit, "steps": self.steps,
            "first_unsuccessful_edge": self.s["first_unsuccessful_edge"], "failure_history": self.phase_failure_history,
            "terminal": {
                "root_status": self.s["root_status"], "wrapper_status": self.s["wrapper_status"],
                "why": self.s["source_fault_or_wrapper_why"], "move_guard": self.guard, "releases": self.releases,
                "empty_cleanup_noops": self.noops, "live_walk_argument": self.terminal_walk,
                "backstop_slots": self.backstops, "end_generations": [t["generation"] for t in self.s["tickets"]],
                "end_refs": self.s["refs"], "public_projection": self.s["public_projection"],
                "symbolic_U7": self.observations, "raw_output_and_capture": "NOT RUN",
            },
        }


def label(name):
    return "projection" if name == "result" else name


def check_prediction(trace, expected):
    t = trace["terminal"]
    actual = (
        t["root_status"], t["wrapper_status"], t["why"],
        trace["first_unsuccessful_edge"]["edge"] if trace["first_unsuccessful_edge"] else None,
        t["move_guard"], t["releases"], t["backstop_slots"], t["end_generations"],
    )
    et = tuple([*expected[:4], expected[4 + trace["development"]], *expected[6:]])
    assert actual == et, (trace["id"], trace["development"], actual, et)
    assert t["live_walk_argument"] == len(t["backstop_slots"])
    assert not any(t["end_refs"].values())
    assert all(s["desk_predicates"]["counts_equal_pool_plus_live_ticket_boxes"] for s in trace["steps"])
    passed_guard = [p for s in trace["steps"] for p in s["checks"] if p[0] == "move.destination-empty@154"]
    assert len(passed_guard) == (t["move_guard"] in ("passed", "failed"))
    assert bool(passed_guard) == (trace["development"] == 1 and t["move_guard"] != "not-reached")


def compare_cases(traces, states):
    t = {(r["id"], r["development"]): r for r in traces}
    outcomes = []

    def one(r, op, **conditions):
        matches = [x for x in r["steps"] if x["operation"] == op and all(x.get(k) == v for k, v in conditions.items())]
        assert len(matches) == 1, (r["id"], r["development"], op, conditions, matches)
        return matches[0]

    def cell_ref(r, op, block, **conditions):
        return states[one(r, op, **conditions)["after"]]["refs"][block]

    def keep(name, mode, pred, evidence):
        assert pred, (name, mode, evidence)
        outcomes.append({"predicate": name, "development": mode, "value": pred, "evidence": evidence})

    for m in MODES:
        p1, p2, p3, p4, p5, p6 = (t[f"P{i:02d}", m] for i in range(1, 7))
        m05, m08, m09, m11, m12, m13, m14, m15, m16, m18, m19 = (
            t[f"M{i:02d}", m] for i in (5, 8, 9, 11, 12, 13, 14, 15, 16, 18, 19)
        )
        good, bad = states[p1["initial"]], states[m05["initial"]]
        gslots = p1["initial_desk_predicates"]["live_ticket_slots"]
        bslots = m05["initial_desk_predicates"]["live_ticket_slots"]
        keep("equal totals, unequal holder relation (initial P01/M05)", m,
             good["refs"] == bad["refs"] and gslots == bslots and
             [q["generation"] for q in good["tickets"]] == [q["generation"] for q in bad["tickets"]] and
             good["tickets"][1]["holder"] != bad["tickets"][1]["holder"],
             [p1["initial"], m05["initial"]])
        g, b = one(p1, "move"), one(m08, "move")
        roots = [one(x, "root-return")["before"] for x in (p1, m08)]
        keep("equal terminal summary, unequal source consumption (P01/M08)", m,
             p1["terminal"] == m08["terminal"] and states[g["after"]]["refs"] == states[b["after"]]["refs"] and
             states[roots[0]]["cells"]["t1"] is None and states[roots[1]]["cells"]["t1"] is not None,
             roots)
        chain = [states[p2["initial"]]["refs"]["R"], cell_ref(p2, "move", "R"),
                 cell_ref(p2, "release", "R", cell="root", cleanup=False),
                 cell_ref(p2, "release", "R", cell="result", cleanup=False),
                 cell_ref(p2, "close-pool", "R")]
        keep("shared block exact reference trajectory (P02)", m, chain == [3, 3, 2, 1, 0], chain)
        shared_move = states[one(p2, "move")["after"]]
        keep("shared block still has distinct slots at move (P02)", m,
             [shared_move["cells"][k] for k in ("root", "result")] == [["R", 0, 0], ["R", 1, 0]] and
             [shared_move["tickets"][i]["activation"] for i in (0, 1)] == [1, 0],
             [one(p2, "move")["after"]])
        for r in (p3, p4):
            keep("stop cleanup visits empty frame then retires only result (P03/P04)", m,
                 r["terminal"]["empty_cleanup_noops"] == ["t1:cleanup", "root:cleanup"] and
                 one(r, "release", cell="result", cleanup=True)["effects"]["generation_after"] == 1 and
                 r["terminal"]["live_walk_argument"] == 0,
                 [r["id"], one(r, "release", cell="result", cleanup=True)["step"]])
        keep("cleanup on empty result is a no-op (P05)", m, p5["terminal"]["empty_cleanup_noops"] == ["result:cleanup"],
             [one(p5, "release", cell="result", cleanup=True)["step"]])
        a9 = one(m12, "observe")
        a11 = one(m11, "observe")
        keep("A9 observation and projector response separated", m,
             a9["step"] < one(m12, "project")["step"] and a9["symbolic_U7"]["outcome"] == 1 and
             m12["terminal"]["why"] is None and
             m12["first_unsuccessful_edge"]["evidence"] == "supplied-boundary-response",
             [a9["step"], one(m12, "project")["step"]])
        keep("A11 omission is after successful projection, not a failing check", m,
             one(m11, "project")["step"] < a11["step"] and a11["symbolic_U7"]["outcome"] == 1 and
             m11["first_unsuccessful_edge"] is None and not any(x["operation"] == "release" and
             x["cell"] == "result" for x in m11["steps"]) and
             one(m11, "close-backstop")["effects"]["unchanged_generation"] == 0 and
             states[one(p6, "release", cell="result", cleanup=False)["after"]]["refs"]["B"] == 0,
             [one(m11, "project")["step"], a11["step"], one(m11, "close-backstop")["step"]])
        for r, final in ((m09, "owner.holder-pair"), (m19, "owner.generation")):
            edges = [x["edge"] for x in r["failure_history"]]
            keep("real cleanup fault outranks supplied transport in wrapper (M09/M19)", m,
                 edges == ["project.supplied-transport", final] and r["terminal"]["wrapper_status"] == "M1_INVALID",
                 [r["id"], edges])
        move = one(m13, "move")
        keep("occupied direct helper separates modes, not later ordinary release (M13)", m,
             (not move["returned"] and m13["terminal"]["backstop_slots"] == [0, 1, 2]) if m else
             (move["returned"] and m13["terminal"]["backstop_slots"] == [2] and
              one(m13, "release", cell="result", cleanup=False)["returned"] and
              "ticket.2.unmatched-holder" in move["desk_predicates"]["root_active_cell_relation_violations"]),
             [move["after"], m13["terminal"]["backstop_slots"]])
        for r in (m14, m18):
            checks = one(r, "move")["checks"]
            keep("double-fault source precedence (M14/M18)", m,
                 checks[-1] == ["owner.generation-equal@103", False],
                 [r["id"], checks])
        keep("late result activation check, distinct from earlier root failure (M16/M15)", m,
             one(m16, "release", cell="result", cleanup=False)["checks"][-1] == ["owner.activation-equal@107", False] and
             all(x["operation"] != "project" for x in m15["steps"]),
             [one(m16, "project")["step"], one(m16, "release", cell="result", cleanup=False)["step"]])
    return outcomes


def main():
    opt = argparse.ArgumentParser()
    opt.add_argument("--out", type=Path, required=True)
    arg = opt.parse_args()
    assert __debug__, "assertions must be enabled"
    soft, hard = resource.getrlimit(resource.RLIMIT_AS)
    assert 0 < soft <= LIMIT_AS and 0 < hard <= LIMIT_AS, "run with an enforced 1 GiB address-space limit"
    where = Path(__file__).resolve().parent
    f, f_hash = load_limited(where / "FIXTURES.json")
    p, p_hash = load_limited(where / "PREDICTIONS.json")
    cases = f["cases"]
    if len(cases) > MAX_CASES:
        raise Capped(f"{MAX_CASES} case definitions")
    ids = {x["id"] for x in cases}
    assert len(ids) == len(cases) and ids == p["default"].keys()
    assert len(cases) == 26
    assert set(p["development_override"]) <= ids
    assert all(x["origin"] in KNOWN_CASE for x in cases)
    store = Store()
    traces = []
    for mode in MODES:
        for case in cases:
            r = Run(f["bases"][case["base"]], case, mode, f["projection_inputs"], store).run()
            expected = p["development_override"].get(case["id"], p["default"][case["id"]])                 if mode else p["default"][case["id"]]
            check_prediction(r, expected)
            traces.append(r)
    independent = compare_cases(traces, store.states)
    positive = sum(x["kind"] == "positive" for x in cases)
    muts = len(cases) - positive
    assert 4 <= positive <= 10 and 12 <= muts <= 24
    summary = {
        "positive_definitions": positive, "mutation_definitions": muts,
        "development_settings": list(MODES), "mode_traces": len(traces),
        "steps_total": sum(len(r["steps"]) for r in traces),
        "max_steps": max(len(r["steps"]) for r in traces), "steps_cap": MAX_STEPS,
        "preregistered_row_matches": len(traces), "cross_checks": len(independent),
        "distinct_state_snapshots": len(store.states), "rlimit_as_soft_hard": [soft, hard],
        "native_runs": 0, "repository_program_executions": 0, "status": "PASS (abstract author check only)",
    }
    ledger = {
        "schema": "A1-projection-ticket-abstract-ledger-1",
        "input_file_sha256": {"FIXTURES.json": f_hash, "PREDICTIONS.json": p_hash},
        "source_boundary": {
            "a1_project": "Declared in the allowed files, not defined. Return and flags are supplied; preservation of modeled ownership, prior fault, site and prefix is a premise, not a finding about the projector.",
            "projection_bytes": "NOT RUN; no claim about final-line content, complete capture or recoverability of ticket history.",
            "site_prefix": "runtime/ and machine/ locations relative to compiler/m2. Current resolved sites are synthetic labels in the fixtures.",
            "checks": "Ordered evaluations visited in the symbolic trace, not instrumentation of native code.",
            "states": "cell null denotes zeroized fields; retired ticket null producer denotes no producer; post-root cells are shadow summaries, not live objects.",
            "not_checked": ["bare stop terminal projection", "native", "frozen A9/A11 inputs and captures",
                            "projector, recorder and live-helper internals", "emitter admission or strict comparison"],
        },
        "summary": summary, "cross_checks": independent, "states": store.states, "traces": traces,
    }
    # Compact rows keep the public packet easy to transfer. JSON keys remain explicit.
    arg.out.write_text(json.dumps(ledger, sort_keys=True, separators=(",", ":")) + "\n",
                       encoding="utf-8", newline="\n")
    print(json.dumps(summary, sort_keys=True))
    for r in traces:
        t = r["terminal"]
        e = r["first_unsuccessful_edge"]
        print(f"mode={r['development']} {r['id']} steps={len(r['steps'])} "
              f"move_guard={t['move_guard']} first={e['edge'] if e else '-'} "
              f"status={t['wrapper_status']} why={t['why']!r} walk={t['live_walk_argument']} "
              f"backstop={t['backstop_slots']}")


if __name__ == "__main__":
    try:
        main()
    except Capped as err:
        raise SystemExit(f"CAPPED: {err}")
