"""Source-derived layout catalogue, not a compiler or a semantics implementation."""
from pathlib import Path
import json

def obj(keys, optional='', types=None):
    required=keys.split()
    opt=optional.split()
    fields={k:{} for k in sorted(required+opt)}
    for k,v in (types or {}).items():
        fields[k]={"$ref":"#/$defs/"+v}
    return {"type":"object","required":sorted(required),"properties":fields,
            "additionalProperties":False,"x-member-order":sorted(fields)}

def arr(item):
    return {"type":"array","items":{"$ref":"#/$defs/"+item}}

D={}
D["nat"]={"type":"integer","minimum":0}
D["string"]={"type":"string"}
D["bool"]={"type":"boolean"}
D["array"]={"type":"array"}
D["object"]={"type":"object"}
D["null"]={"type":"null"}
D["pair"]={"type":"array","prefixItems":[D["nat"],D["nat"]],"minItems":2,"maxItems":2}
D["nullable_pair"]={"oneOf":[D["null"],{"type":"array","prefixItems":[D["nat"],{"oneOf":[D["nat"],D["null"]]}],"minItems":2,"maxItems":2}]}
D["nullable_nat"]={"oneOf":[D["nat"],D["null"]]}
D["reference"]={"oneOf":[D["string"],{"type":"array","prefixItems":[{"const":"formed"},D["nat"]],"minItems":2,"maxItems":2},{"enum":[["builtin","none"],["builtin","empty-tuple"],["canonical","natural-zero"]]}]}
D["site"]=obj("definition occurrence site",types={k:"string" for k in ["definition","occurrence","site"]})
D["paid"]=obj("activation commit_ordinal definition occurrence site visit",types={k:"nat" for k in ["activation","commit_ordinal","visit"]})
D["origin"]=obj("activation definition occurrence origin site visit",types={"activation":"nat","visit":"nat"})
D["completed"]=obj("position reference","origin paid_event site",{"position":"nat","reference":"reference","site":"site","paid_event":"paid","origin":"origin"})
D["binding"]=obj("binder bound_by_commit reference",types={"bound_by_commit":"nat","reference":"reference"})
D["descriptor"]=obj("canonical hash profile")
D["schedule"]=obj("after cause selection")
D["context"]=obj("admission admission_map admitted_input build choices descriptors entry export grant offered program schedule scope selection","canonical_zero meaning_manifest",{"admitted_input":"reference","canonical_zero":"reference","choices":"object","descriptors":"descriptor","grant":"object","offered":"array","selection":"array","meaning_manifest":"object"})
D["event"]=obj("activation attempted_debit balances_before batch committed_pair committed_prefix_after committed_prefix_before debit_attempted deficits definition event event_debit fragments held_account holds_consumed holds_reached holds_released initial kind latest_debit observer occurrence outstanding pending_arguments phase request_prefix requested settled site source start start_context terminal trail_prefix visit","pending_construction pending_loops pending_primitives primitive",{
    **{k:"pair" for k in "balances_before committed_pair event_debit initial latest_debit outstanding settled".split()},
    **{k:"nullable_pair" for k in "attempted_debit deficits requested".split()},
    **{k:"nat" for k in "committed_prefix_after committed_prefix_before visit".split()},
    **{k:"array" for k in "fragments held_account holds_consumed holds_reached holds_released pending_arguments pending_construction pending_loops pending_primitives request_prefix trail_prefix".split()},
    "debit_attempted":"bool","activation":"nullable_nat","start_context":"context","terminal":"object","source":"object","primitive":"object"
})
D["pre_entry"]=obj("batch kind observer report start",types={"report":"object"})
D["projection"]=obj("batch kind observer private_projection_accesses projection start",types={"private_projection_accesses":"array","projection":"object"})
D["public_result"]=obj("later_readable_state public_actions","available selected_debit result stop failure",{"available":"pair","selected_debit":"pair","public_actions":"array","later_readable_state":"object"})
D["projection_access"]=obj("access observer phase reference","failure_argument obtained_reference position",{"reference":"reference","obtained_reference":"reference","failure_argument":"nat","position":"nat"})
D["cut"]=obj("axis definition limiting_scope occurrence phase site visit")
D["host_stop"]=obj("after cause committed_pair committed_prefix definition occurrence outstanding_at_stop phase site visit","scheduled_stage",{"committed_pair":"pair","outstanding_at_stop":"pair"})
D["terminal"]=obj("","commit stop",{"commit":"paid","stop":"object"})
D["entry_source"]=obj("binder handle reference",types={"reference":"reference"})
D["parameter_source"]=obj("binder bound_by_commit reference",types={"reference":"reference"})
D["literal_source"]=obj("literal reference",types={"reference":"reference"})
D["let_source"]=obj("activation binder bound_at_prefix let_site reference","initializer_origin initializer_paid_event",{"reference":"reference","let_site":"site","initializer_paid_event":"paid","initializer_origin":"origin"})
D["arm_source"]=obj("activation analysis_site analysis_visit binder bound_at_prefix branch_position reference subject_origin subject_reference")
D["call_source"]=obj("child_sites formals target",types={"child_sites":"array","formals":"array"})
D["operands_source"]=obj("operands","alternative choice count",{"operands":"array"})
D["quote"]=obj("phase requested","arity contribution_reads natural_add_price natural_sub_price natural_sum_price natural_difference_price b8_price operand_headers prepayment wrong_kind_price order_price natural_add_wrong_kind_price natural_sub_wrong_kind_price",{"requested":"nullable_pair"})
D["natural_price"]=obj("R T left_width m p right_width work")
D["contribution"]=obj("access contribution phase position reference",types={"reference":"reference"})
D["operand_header"]=obj("access contribution kind phase position reference","arity width",{"reference":"reference"})
D["work_check"]=obj("affordable phase","size_pass width_evidence",{"affordable":"bool"})
D["pair_check"]=obj("construction_affordable phase work_affordable",types={"construction_affordable":"bool","work_affordable":"bool"})
D["hold"]=obj("pair phase unreserved","replaces",{"pair":"pair","unreserved":"pair","replaces":"pair"})
D["size_pass"]=obj("construction digit_reads phase")
D["digit_read"]=obj("digit index position reference","sweep",{"reference":"reference"})
D["construction_check"]=obj("affordable deficit phase")
D["release"]=obj("pair phase",types={"pair":"pair"})
D["host_fragment"]=obj("after cause outstanding phase",types={"outstanding":"pair"})
D["commit"]=obj("debit paid_event phase publication",types={"debit":"pair","paid_event":"paid","publication":"object"})
D["width_evidence"]=obj("classification deficit_image exact_deficit exact_width minimum possible_widths symbolic_deficit")
D["symbolic_deficit"]=obj("C definition expression occurrence operands price_row profile site visit")
D["result_source"]=obj("kind reference",types={"reference":"reference"})
D["primitive"]=obj("result_source route","position_check")
D["read_publication"]=obj("reference","phase",{"reference":"reference"})
D["activation_publication"]=obj("activation bindings definition","phase",{"bindings":"array"})
D["tuple_publication"]=obj("header interned reference slots","phase",{"reference":"reference","slots":"array"})
D["natural_publication"]=obj("accesses binary_digits interned natural reference width","phase",{"reference":"reference","natural":"nat"})
D["selection_publication"]=obj("accesses reference result_source route","arity interned phase width")
D["wrong_kind_publication"]=obj("construction reference","phase",{"reference":"reference"})
D["position_check"]=obj("accesses arity in_range index phase tuple")
D["tuple_header"]=obj("arity kind")
D["case_header"]=obj("alternative choice count kind")
D["natural_header"]=obj("kind")
D["located_report"]=obj("category cause detail locus phase subject","alternative catalogue_reference choice count path operations expected observed variable position profile operation")
D["let_extension"]=obj("activation available batch binder bound_at_prefix committed_prefix definition kind let_site observer occurrence reference site start start_context transition","initializer_origin initializer_paid_event")
subject="activation available batch choice committed_prefix definition kind observer occurrence site start start_context subject_prefix_before subject_site transition visit"
D["analysis_enter"]=obj(subject)
D["analysis_select"]=obj(subject+" accesses selection subject_header subject_origin subject_reference")
D["analysis_cut"]=obj(subject,"stop failure")
D["rule_selection"]=obj("activation available batch committed_prefix definition kind observer occurrence phase ready_arguments selection site start start_context target transition visit","call_commit_ordinal callee_activation failure rejected selected")
# rule selection's shape remains explicitly provisional; not admitted by checker.
D["rule_selection"]["x-status"]="inventory only; ruled route unavailable in E3 pin"
SCHEMA={"$schema":"https://json-schema.org/draft/2020-12/schema","title":"E3 desk layout catalogue (partial, not an installed wire contract)",
        "$defs":D,"anyOf":[{"$ref":"#/$defs/"+x} for x in ("event","pre_entry","projection","let_extension","analysis_enter","analysis_select","analysis_cut")],
        "x-key-order":"UTF-8 byte lexicographic ascending recursively. JSON Schema alone does not test this.",
        "x-conditions":"REPORT and CHECKER.md; some nested fields intentionally open",
        "x-scope":"a3a source; a3b proposed/partial printer; no native observation"}
if __name__=="__main__":
    Path(__file__).with_name("SCHEMA.json").write_text(json.dumps(SCHEMA,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
