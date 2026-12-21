# SEALED: 13/13 synthetic refusal projections match

**INFERENCE · Author evidence only.** At the pinned LoomLang commit, a handwritten expectation and a separately authored constructor-dispatch model agree on all 13 direct fixtures for the 12 declared causes. Both wrong-role requirements are covered. All 16 negative controls were detected at exactly their predicted fields. The order-only positive control matched. No production code was run or changed.

## Premise and boundary

- **SOURCE** · `compiler/src/checker.mli:18–45,52–53` gives the role, requirement, arity and cause carriers, the location alternatives, and the `Refused` wrapper. `describe` takes the cause only. `compiler/CHECKER.md:18–37` lists the named facts, canonical decimal strings and diagnostic anchors; it presents the OCaml anchor choices as proposed. Its cited documents were not consulted.
- **SOURCE** · `compiler/src/reader.mli:1–3` provides the three separate position coordinates. `compiler/src/checker.ml:94–96` anchors a source refusal to the start position of its word.
- **SOURCE** · `compiler/src/driver.ml:99–108` maps `Entry_argument` to `nowhere` and `In_definition` to the owning definition, unchanged path option, and **source_offset**, not line or column. It next calls `Checker.describe` and builds an outcome with status `Refused`; `compiler/src/run_record.ml:38–39,61–68` supplies the missing-location representation and absent invoice and value. This stops before encoding.
- **INFERENCE** · In this evidence format, a location slot containing `null` represents `None`; it is not a present source coordinate. A path of `[]` represents a present root path `Some []`. A nested path lists child indices in root-to-node order. This model of the diagnostic boundary does not test Loom sort, theory or value-carrier admission.

## Exact facts and locations

**INFERENCE** · Every row below starts from the direct synthetic value in [FIXTURES.json](FIXTURES.json). Every outcome has status `Refused` and absent `invoice` and `value`. The three location slots are `(definition, path, offset)`; `none` is absence. Fact values in quotes are strings, including decimal numerals. The table is keyed by row; the facts are a set of distinct names with their values.

| ID | Constructor | Code | Facts (unordered) | Location |
| --- | --- | --- | --- | --- |
| RG | `Reserved_global` | `check.reserved_global` | `declaration_index="4", name="def"` | `(4, none, 101)` |
| DG | `Duplicate_global` | `check.duplicate_global` | `first_index="2", name="twice", second_index="11"` | `(11, none, 197)` |
| UDA | `Unsupported_definition_arity` | `check.unsupported_definition_arity` | `actual="4", name="wide"` | `(6, none, 233)` |
| RB | `Reserved_binder` | `check.reserved_binder` | `definition_index="5", name="mul"` | `(5, none, 277)` |
| BGC | `Binder_global_collision` | `check.binder_global_collision` | `definition_index="3", global_index="7", name="later"` | `(3, none, 337)` |
| UV | `Unbound_variable` | `resolve.unbound_variable` | `name="lost"` | `(1, [], 401)` |
| UC | `Unknown_call` | `resolve.unknown_call` | `name="unknownHead"` | `(8, [1,0], 463)` |
| WRL | `Wrong_role`, `Need_local` | `resolve.wrong_role` | `actual_role="constructor", name="tuple", required_role="local"` | `(9, [0], 523)` |
| WRC | `Wrong_role`, `Need_callable` | `resolve.wrong_role` | `actual_role="local", name="parameter", required_role="callable"` | `(10, [], 587)` |
| PA | `Primitive_arity` | `resolve.primitive_arity` | `actual="3", expected="2", name="add"` | `(12, [2,0,1,0], 653)` |
| NA | `Named_arity` | `resolve.named_arity` | `actual="0", expected="1", name="narrow"` | `(13, [], 719)` |
| EM | `Entry_missing` | `invoke.entry_missing` | `name="missingEntry"` | `(none, none, none)` |
| EWR | `Entry_wrong_role` | `invoke.entry_wrong_role` | `actual_role="primitive", name="sub"` | `(none, none, none)` |

### Source order and compatible examples (not selected programs)

**SOURCE** · `compiler/src/checker.ml:60–62` maps `Local → local`, `Definition → definition`, `Primitive → primitive`, `Constructor → constructor`, and `Keyword → keyword`. Only the local, primitive and constructor cases are exercised by the 13 fixtures. At `64–88`, `describe` uses `string_of_int` for numeric facts and projects them in the following implementation order, recorded separately from the fact contract:

| Rows | Ordered pair keys in `describe` | Source lines |
| --- | --- | --- |
| RG | `name, declaration_index` | 68–69 |
| DG | `name, first_index, second_index` | 70–71 |
| UDA | `name, actual` | 72–73 |
| RB | `name, definition_index` | 74–75 |
| BGC | `name, definition_index, global_index` | 76–78 |
| UV, UC | `name` | 79–80 |
| WRL, WRC | `name, actual_role, required_role` | 81–83 |
| PA, NA | `name, expected, actual` | 66,84–85 |
| EM | `name` | 86 |
| EWR | `name, actual_role` | 87–88 |

**SOURCE** · At the possible producer sites in `checker.ml`, global refusals anchor on the reserved or second declaration name (112–121); a wrong definition arity anchors on the definition name (124–132); binder refusals anchor on the parameter (134–141). Body anchors are the bare word or application head (170–189,197–205). The resolver accumulates paths backwards, reverses them once at refusal creation (172–174), and uses an empty accumulator at the root (205–222); the driver must not reverse the stored path again. Missing and reserved entry words are invocation arguments (237–242).

**INFERENCE** · The chosen discriminants are consistent with these producer clauses **if** the checker receives the appropriate already-read values and reaches the site. The duplicate is at declaration 11, not 2; the colliding parameter is owned by definition 3, not global 7. The reserved mapping and lookup (`checker.ml:100–110,144–148`) support bare `tuple` as a constructor where a local is required, a local `parameter` as a head where a callable is required, and `sub` as a primitive at a reserved entry. The arity rows reflect binary `add` with three arguments and a named definition with zero arguments (`175–188`): the shared fact builder does not license sharing the two codes. These are conditional source-site readings, not claims that particular text parses or that these would be its first errors. The author-side desk cross-check independently recovered the same 12 dispatch branches, fact order, location distinctions, and role/arity discriminants. It ran no tests and was not independent review.

## Discriminating controls and replay

**PROPOSED** · [EXPECTED.json](EXPECTED.json) was written from the documented projection, with the pinned outcome wrapper as the explicit premise. [check_facts.py](check_facts.py) models the constructor dispatch and driver separately; it does not use that table while forming an outcome. The comparison checks every prespecified row, rejects duplicate keys in the pair list before accepting a map, and compares complete named string facts, status, code, and each location option. It also checks absent invoice and value. [PREDICTIONS.md](PREDICTIONS.md) records the expected difference labels per control. The commands log records these predictions and fixture/expectation bytes before the first run.

**INFERENCE** · A two-element unequal path is the smallest reversal witness: `[1,0]` changes while the root and one-edge paths do not. The root-path erasure shows why replacing `[]` by absence is observable. Giving entry even just offset `0` supplies a source location where none exists. Repeating exactly the same name/value pair shows why a final map equality alone is inadequate. These are counterexamples to weakened *comparisons* or altered projections, not findings of production defects.

**INFERENCE · Actual.** One baseline run produced [FACTS.json](FACTS.json), and a second run regenerated it byte-for-byte in memory without rewriting. Each run had 13/13 matches covering 12 constructors, 29 fact pairs (maximum three), five definition locations without paths, three root paths, three nested paths (longest four), and two entry locations with no present slots. Each run detected all 16 negatives, including swapped duplicate indices, a missing global index, swapped roles in both required-role cases, merged arity code and expected-value controls, a reversed path, and a fabricated entry offset. The reordered fact-list control still matched while its pair order differed. [FACTS.json](FACTS.json) and [COMMANDS.log](COMMANDS.log) give the exact labels and outcomes. Capped: 0.

Commands, run serially with Bash 5.2.37, Python 3.12.16, Git 2.56.1 and GNU coreutils 9.7 (observed versions in the log):

```sh
ulimit -v 1048576
python3 -B verify_inputs.py ../public-clone
python3 -B check_facts.py --write-facts
python3 -B check_facts.py
```

The verification used the six named blobs at `928720a550f0a51cc93b88a417163b16562f5a94` from a separate shallow public fetch. The checks enforce a 1 GiB address-space ceiling, 13 fixtures, 17 controls, six fact pairs per row, and four child indices per path. The local evidence input/output limit is 64 KiB per file, the public verification limit is 256 KiB per blob, and the fixture natural ceiling is 4096. The JSON in this folder is evidence data, not a rendered Loom report.

**NOT RUN:** parser, first-error selection, native/compiler execution, report encoding, unlisted captures, existing suite, and independent review. No source edit, owner decision, installation, acceptance or closure is claimed.

**PROPOSED** · Independently check the returned bytes by deriving all branches from the public interface and driver, without running the author script. In a separately authorised scope, the next discriminating coverage would validate a concrete already-read body and a selected error. These fixtures do not establish that correspondence.
