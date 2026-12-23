# 0410 — independent E3-h page reading

Scope: I read only the E3-h section of the bound EDITION.md, including its own three illustrated record lines. I did not inspect DOUBTS.md, any author's models, code, emitted records outside the examples in that section, or run an evaluator. Snippets below are illustrative JSON subobjects, not canonical complete records or an execution result. Field labels and reference types follow the page; illustrative reference names are symbolic.

## 1. Stage / get inside

**SOURCE**, E3-h line 287: `get inside | route "in-range", result_source of kind "field-slot", reference, and one access: access "field-slot", phase "Stage", position 1, index from zero, reference, which is the tuple, and obtained_reference`. Line 193 independently defines a result source as having kind and reference (the result's reference). Adjacent get-outside and wrong-kind Stage rows have the named `accesses []`; the Stage Add example has an array of access objects.

**INFERENCE (preferred):**
```json
{"phase":"Stage","route":"in-range","result_source":{"kind":"field-slot","reference":"v"},"reference":"v","accesses":[{"access":"field-slot","phase":"Stage","position":1,"index":0,"reference":"t","obtained_reference":"v"}]}
```
Here t is the tuple, v its field. The access's reference is t by the explicit relative clause; obtained_reference is v. A publication object repeats the Stage members except phase (line 262).

**Alternative reading:** The comma after "field-slot" could be taken as listing the reference belonging to result_source rather than a second Stage member (thus omitting top-level Stage.reference). But the next comma continues the list of Stage members, and the separately defined result-source object already supplies its reference. Another weaker ambiguity is the row's wording "one access" rather than "accesses", but the adjacent rows and the explicit additive access array favour a one-element accesses array. A flat access object or an access key holding the object would not be the most consistent reading. The result_source itself must use v and not t, independently of these punctuation ambiguities.

**Smallest practical contrast:** a paid, in-range get of a one-field tuple t=[v] by natural 0, with the reference t distinct from v. Inspect the Stage and Commit.publication, not just the returned value: result_source.reference = v, Stage.reference = v, exactly one access object whose reference = t, obtained_reference = v and index = 0. Omission of Stage.reference (or use of access instead of accesses) is directly discriminating; the projected value can remain v. A nearby out-of-range control on the same tuple by natural 1 should instead use kind admitted-none with an empty accesses array. No need for a larger tuple or distinct numeric contents.

## 2. Stage / Compare.payload_source

**SOURCE**, line 284: `Compare on two naturals | header, slots, reference, construction 2, payload_source, which has kind "admitted-empty-tuple" and the reference in the slot, and order_witness`. The next paragraph expressly says slots are references and describes order_witness as an object having method and width or digit information.

**INFERENCE (preferred):** the relative clause "which has" binds to payload_source: its nested object contains exactly kind plus the slot's reference. For example, showing only decisive Stage members:
```json
{"phase":"Stage","slots":["e"],"reference":["formed",1],"construction":2,"payload_source":{"kind":"admitted-empty-tuple","reference":"e"},"order_witness":{"method":"width","widths":[1,2],"digit_reads":[]}}
```
The complete Stage must also contain header; omitted solely for illustration. The constructed order-case reference is distinct from e, the admitted empty-tuple reference. No extra sibling `payload_reference`, flattened `kind`, or alternative field spelling is licensed by the page. The page gives the payload source's intended contents strongly, though it describes "the reference" rather than backticking the member name; the common result-source pattern supports reference. The conjunction before order_witness terminates the payload_source relative clause and returns to the Stage list.

**Smallest practical contrast:** a paid Compare of two naturals with an admitted empty payload tuple e. A comparison of 1 and 2 exercises unequal widths without digit reads. A formed order-case f must have Stage.reference = f and slots = [e], payload_source.reference = e, not f. Test the nested path payload_source.reference and absence of a flattened member, and replicate in Commit.publication. Same public order value can mask an omitted, misplaced, or wrongly bound reference. Equal inputs are an optional digit-witness control, not required.

## 3. FullHold / replaces

**SOURCE**, line 259: `FullHold | pair [w,c], unreserved, and after a WorkHold replaces [w,0]`. More decisive than punctuation, the paid Add example on line 328 explicitly has:
```json
{"pair":[24,2],"phase":"FullHold","replaces":[24,0],"unreserved":[68,0]}
```

**INFERENCE:** replaces is a direct FullHold member, a two-number array equal to the immediately preceding WorkHold pair. It appears only where there was a WorkHold; a single-stage pair hold has no replaces field, not null. The pair member is the new full hold and unreserved is the post-full-hold free balance. No nesting under pair or unreserved is permitted by the example. There is no substantial alternate nesting reading surviving the explicit example. Reading "replaces" as only an instruction to overwrite the earlier hold (without a member) is directly refuted by it.

**Smallest practical contrast:** a paid two-natural Add, e.g. the supplied example's 1+1, with sufficient grant for both holds. Examine the existing WorkHold [24,0] and FullHold [24,2] with replaces [24,0], not an object or null. A paid one-stage event (e.g. length of a tuple, or Compare) is the omission control. A measured-size refusal that never reaches FullHold is another omission control: it cannot have this member in a nonexistent fragment. One can distinguish the candidate serializers on the two-step record without changing the debit or the public result.

Overall: FullHold nesting is settled by explicit page example. Compare nesting is strongly determined by the relative-clause structure. Get nesting is strongly supported by the separate object schema and adjacent rows; the punctuation and singular "one access" leave a weaker editorial ambiguity that an explicit JSON example could remove. These are page-reader conclusions, not actual emitted-byte agreement or an independent evaluator verdict.
