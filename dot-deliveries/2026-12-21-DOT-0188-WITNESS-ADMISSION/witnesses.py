"""Export the discriminating offers as complete compact JSON texts and owner questions as bounded pairs."""
from hashlib import sha256
import json
from pathlib import Path

from extra_cases import anal, extra
from hand_cases import definition, encoded, entry_sites, rule, ruled, start, suite
import model


def picks():
    return {
        "H02-one-grant-ground": "Pure one-ground control for H03.",
        "H03-doc-before-ground": "Add a dangling unoffered mapping: document fault preempts grant.",
        "G10-disjoint-groups-exact-count": "2 offered, 2 literal, 1 reserved, 1 grant, 2 linked grounds.",
        "H04-ordinary-ignores-selection": "Same bytes as H05; ordinary purchase accepts at entry.",
        "H05-linked-two-selection-grounds": "Change only observer: two independent faults.",
        "H08-dead-literal-root": "Unused definition's literal is still a named root.",
        "H09-unrooted-bad-tag": "Catalogue is shape-valid; dormant tag produces no semantic ground.",
        "H10-reserved-adds-root": "Add just a reserved root; two stored tag predicates fail.",
        "H13-lexical-binding-before-bind": "The let name is not visible in its own initializer.",
        "H14-lexical-binding-body": "Change only initializer's local to the visible parameter.",
        "H15-cross-kind-display-collision": "Only a read actually in the arm meets both distinct identities.",
        "H16-cross-kind-collision-outside-branch": "Replace the arm local by empty tuple. Subject/else still read rule variable.",
        "H17-written-position-not-ordinal": "Ordinal 1 is written first, so b0 is the correct binder.",
        "H18-order-swap-changes-branch": "Only reorder the branch vector. A prior valid local is no longer in scope.",
        "W14-object-order-original": "Map member order control, kept as supplied.",
        "W14-object-order-permuted": "Same lookup and accepts; map reordering is not array reordering.",
        "D19-text-and-tuple-ordered": "Reversed tuple contents differ, so unique catalogue content holds.",
        "H19-repeat-prim-written-once": "One repeated child is one written missing row.",
        "H20-b14-live-but-zero-fuel": "Change only profile. Zero grounds but live analysis-as-operand is screened.",
        "S01-uncalled-b14-inactive": "B14 inactive in an uncalled definition, separate from document walk.",
        "S02-dead-later-rule-body": "A valid unconditional head prevents B14 scanning the later rule body.",
        "S02-earlier-conditional-head-no-prediction": "Change only that head to valid conditional; later body now counts.",
        "S03-second-operand-through-let": "B14 examines right operand and follows the let body.",
        "S03-do-not-peel-initializer": "An analysis only in initializer does not trigger the screen.",
        "S03-do-not-look-through-call": "B14 operand test does not substitute callee's result.",
        "H24-low-bit-first-and-global-interning": 'The spelled "01" is 2, not 1; duplicate catalogue content.',
        "D16-noncanonical-high": 'The spelled "10" has gratuitous high zero (low bit first).',
        "H25-exact-spelling-no-unicode-fold": "Two labels whose normalized spellings match can remain distinct.",
        "R06-canonical-utf8-no-escape": "One report requiring literal non-ASCII UTF-8 bytes.",
        "H23-zero-choice-empty-spelling": "Vacuous zero-choice case analysis, empty choice string and no else or branches.",
        "O03-empty-definition-and-occurrence": "Literal name grammar allows these spellings unless another clause adds a constraint.",
        "O03-empty-parameter-name": "A second legal-odd input, not a collision of names.",
    }


def opens():
    o = start(entry=entry_sites(anal(fallback=None)))
    o["declarations"] = [["Z", 0]]
    o["program"]["definitions"]["e"]["sites"]["root"][2] = "Z"
    yield "OPEN-zero-count", o, "Is a zero-count declaration allowed? E3/PI natural count and CH:12 allow it on the literal reading; an editor may expressly fix nonempty choices. The paired count-one version has exactly one coverage ground."
    o["declarations"][0][1] = 1
    yield "OPEN-zero-count-control-by-one", o, "Changes only count. No else and no branches cover none of one."
    o = start(others={"f":definition(parameters=["q","q"], sites={"root":["tuple",[]]})})
    yield "OPEN-duplicate-unused-parameters", o, "Only an uncalled ordinary two-parameter definition with unused repeated names. Whether the declaration itself is malformed or only any ambiguous read is not explicit in the allowlisted pages."
    o = start(others={"f":ruled([rule([["var","v"],["var","v"]],"b")],
                               {"b":["local","f.r0.v"]}, parameters=["q","r"])})
    yield "OPEN-duplicate-pattern-read", o, "Both written variables have the same kind-and-parts display. Clarify whether a read is a shape error in addition to the duplicate-pattern-variable ground. The model takes one structural identity per head/name; this is not a production answer."
    o["program"]["definitions"]["f"]["sites"]["b"] = ["tuple",[]]
    yield "OPEN-duplicate-pattern-read-control", o, "Dropping the read leaves precisely the source-fixed duplicate variable ground."
    o = start()
    o["extra"] = []
    yield "OPEN-extra-top-member", o, "No listed forbidden field; no supplied rule for arbitrary extras after ordinary E3 fields."
    o = start()
    o["context"]["extra"] = []
    yield "OPEN-extra-context-member", o, "Same question for extra context metadata; needs actual schema or allowlisted example."
    o = start()
    o["context"]["descriptors"]["profile"] = "b4-pair"
    yield "OPEN-non-E3-profile-route", o, "E3:100 sends this elsewhere. The model cannot supply legacy dispatch behavior."


def main():
    base = Path(__file__).resolve().parent
    folder = base / "witnesses"
    folder.mkdir(exist_ok=True)
    rows = []
    for id_, raw, obs, key, expected, _ in [*suite(), *extra()]:
        if id_ not in picks():
            continue
        p = folder / (id_ + ".json")
        p.write_bytes(raw)
        rows.append({"file": p.name, "observer": obs, "purchase_key": key or "PAPER0188/w",
                     "sha256": sha256(raw).hexdigest(), "bytes": len(raw),
                     "rationale": picks()[id_], "required_or_model_inference": (
                      "model-inference" if id_.startswith(("O03", "H23")) else "E3-paper-witness"),
                     "expected": expected})
    for id_, doc, note in opens():
        raw = encoded(doc)
        p = folder / (id_ + ".json")
        p.write_bytes(raw)
        got = model.read(raw)
        rows.append({"file": p.name, "observer": "ordinary", "purchase_key": "PAPER0188/w",
                     "sha256": sha256(raw).hexdigest(), "bytes": len(raw),
                     "rationale": note, "required_or_model_inference": "open-boundary-control",
                     "model_only": got})
    (base / "WITNESSES.json").write_text(json.dumps(rows, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
    print(json.dumps({"complete_documents": len(rows), "unique_byte_documents": len({r["sha256"] for r in rows}),
                      "open_boundary_controls": sum(r["required_or_model_inference"]=="open-boundary-control"
                                                  for r in rows),
                      "largest_bytes": max(r["bytes"] for r in rows)}, indent=2))


if __name__ == "__main__":
    main()
