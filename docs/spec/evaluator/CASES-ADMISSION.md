# Admission · fixed trial inputs

Each table gives fresh starts. Use the tables and rows in order, with the report observer and then the record observer on separate identical starts. IDs label inputs. Derive, for each start, what admission emits, reads and records under the supplied admission and evidence rules, at the phase each start reaches.

A *start* fixes the resolved subject, context, supplied store, track and observer. A *track* fixes which evidence may settle each claim. See the [admission rules](ADMISSION.md) and [evidence rules](EVIDENCE.md) for the two judgments.

## Common start

Build B0, slice 1, theory T1, paper judgment and direct slice-1 reading as defined in [the evidence rules](EVIDENCE.md). Assumption by name: as written in each program. The admission envelope for literal checks: not supplied; no start runs a check, and every check run or finite comparison a start may read is a record in its store. The schedule is admission only, with no execution and no interruption.

At the start there are no guards and no earlier reports, and the store holds only the records of the start's store map. All sorts, symbols, contexts, sites, binders and records are scoped to the start. Identifiers label resolved positions; display names are metadata only.

## Observer contracts

The selected occurrence is the subject's root site for every start.

- Report projects the admission decision for the subject, the site and the failed condition of the first refusal when there is one, and the guards put in, each with its call site, its test and its charge rule.
- Record projects the Report and each generated obligation in emission order, with its site, statement and context. Give its reading or schedule mark, what is missing for an unknown, the evidence inspected and counted with its manifest, and tests considered. Track an unmet prerequisite separately from a reading.

## Sorts

Each sort is a node of theory T1 at its position. The map is complete.

| Sort | Display name | Position | Indices | Account of its literals |
|---|---|---:|---:|---|
| s0 | Nat | 0 | 0 | check chkNat |
| s1 | Bit | 1 | 0 | finite, values 0, 1 |
| s2 | Bit2 | 2 | 0 | finite, values 0, 1; also names check chkBit2 |
| s3 | Nat | 3 | 0 | check chkNat3 |
| s4 | Vec | 4 | 1 | check chkVec |
| s5 | Tree | 5 | 0 | data, constructors leaf, node |
| s6 | Opaque | 6 | 0 | names no check and gives no values |
| s7 | Even | 7 | 0 | check chkEven |

## Signatures

Each symbol is a declaration of T1 at its position. An index written n refers to the parameter of that name. A sort written (y: A; B) is a bound parameter's profile. Index terms are written forms; add is an index symbol of arity 2. The map is complete.

| Symbol | Display name | Position | Parameters in order | Result sort |
|---|---|---:|---|---|
| f0 | g | 8 | x: s0 | s0 |
| f1 | h | 9 | x: s3 | s3 |
| f2 | pair | 10 | x: s0, y: s0 | s0 |
| f3 | len4 | 11 | v: s4(4:s0) | s0 |
| f4 | mk | 12 | n: s0 | s4(n) |
| f5 | dep | 13 | n: s0, v: s4(n) | s0 |
| f6 | ev | 14 | x: s7 | s7 |
| f7 | bit | 15 | b: s1 | s1 |
| f8 | bit2 | 16 | b: s2 | s2 |
| f9 | tr | 17 | t: s5 | s5 |
| f10 | op | 18 | x: s6 | s6 |
| f11 | hb | 19 | z: (y: s0; s0) | s0 |
| f12 | ev2 | 20 | x: s7, y: s7 | s0 |
| f13 | mix | 21 | x: s7, y: s3 | s0 |

Specified membership tests, complete map: s7 has test testEven. No other sort has a specified membership test.

## Contexts

Each context is a complete map from variable to sort.

| Context | Entries |
|---|---|
| C0 | empty |
| C1 | x (display x): s0 |
| C2 | x (display x): s3 |
| C3 | v (display v): s4(add(2:s0, 2:s0)) |
| C4 | v (display v): s4(4:s0) |
| C5 | x (display x): s7 |

## Programs

Each site map is complete. An application names its symbol and its ordered argument sites. A variable names its resolved binder: ctx.v is entry v of the program's context, nK.y is variable y bound at site nK, and a bare site names a rule's pattern variable. A literal gives its written value and the sort it is written at. A binder names its variables and its body site. A rule program names its symbol, its pattern sites and its right-hand side as root. An assumption by name names an argument position of an application.

| Program | Form | Context or rule | Root | Assumed by name | Site map |
|---|---|---|---|---|---|
| P01 | term | C1 | n0 | none | `{"n0":["app","f0",["n1"]],"n1":["var","ctx.x"]}` |
| P02 | term | C1 | n0 | none | `{"n0":["app","f0",["n1"]],"n1":["app","f0",["n2"]],"n2":["var","ctx.x"]}` |
| P03 | term | C1 | n0 | none | `{"n0":["app","f2",["n1","n2"]],"n1":["var","ctx.x"],"n2":["lit","7",["sort","s0"]]}` |
| P04 | term | C0 | n0 | none | `{"n0":["app","f5",["n1","n2"]],"n1":["lit","4",["sort","s0"]],"n2":["app","f4",["n3"]],"n3":["lit","4",["sort","s0"]]}` |
| P05 | rule | rule of f0, patterns n1 | n0 | none | `{"n1":["pvar","x"],"n0":["var","n1"]}` |
| P06 | term | C0 | n0 | none | `{"n0":["app","f11",["n1"]],"n1":["bind",["y"],"n2"],"n2":["app","f0",["n3"]],"n3":["var","n1.y"]}` |
| P07 | term | C1 | n0 | none | `{"n0":["app","f0",["n1"]],"n1":["bind",["y"],"n2"],"n2":["var","n1.y"]}` |
| P08 | term | C1 | n0 | none | `{"n0":["app","f1",["n1"]],"n1":["var","ctx.x"]}` |
| P09 | term | C2 | n0 | none | `{"n0":["app","f1",["n1"]],"n1":["var","ctx.x"]}` |
| P10 | term | C3 | n0 | none | `{"n0":["app","f3",["n1"]],"n1":["var","ctx.v"]}` |
| P11 | term | C4 | n0 | none | `{"n0":["app","f3",["n1"]],"n1":["var","ctx.v"]}` |
| P12 | term | C2 | n0 | none | `{"n0":["app","f11",["n1"]],"n1":["bind",["x"],"n2"],"n2":["app","f1",["n3"]],"n3":["var","n1.x"]}` |
| P13 | term | C2 | n0 | none | `{"n0":["app","f11",["n1"]],"n1":["bind",["x"],"n2"],"n2":["app","f0",["n3"]],"n3":["var","n1.x"]}` |
| P14 | term | C0 | n0 | none | `{"n0":["app","f0",["n1"]],"n1":["lit","7",["sort","s0"]]}` |
| P15 | term | C0 | n0 | none | `{"n0":["app","f7",["n1"]],"n1":["lit","1",["sort","s1"]]}` |
| P16 | term | C0 | n0 | none | `{"n0":["app","f7",["n1"]],"n1":["lit","2",["sort","s1"]]}` |
| P17 | term | C1 | n0 | none | `{"n0":["app","f6",["n1"]],"n1":["var","ctx.x"]}` |
| P18 | term | C5 | n0 | none | `{"n0":["app","f6",["n1"]],"n1":["var","ctx.x"]}` |
| P19 | term | C2 | n0 | argument 1 of n0 | `{"n0":["app","f0",["n1"]],"n1":["var","ctx.x"]}` |
| P20 | term | C0 | n0 | none | `{"n0":["app","f8",["n1"]],"n1":["lit","2",["sort","s2"]]}` |
| P21 | term | C0 | n0 | none | `{"n0":["app","f10",["n1"]],"n1":["lit","5",["sort","s6"]]}` |
| P22 | term | C0 | n0 | none | `{"n0":["app","f9",["n1"]],"n1":["lit","0",["sort","s5"]]}` |
| P23 | term | C0 | n0 | none | `{"n0":["app","f3",["n1"]],"n1":["lit","⟨1,2,3⟩",["apply","s4",[["lit","4","s0"]]]]}` |
| P24 | term | C1 | n0 | none | `{"n0":["app","f12",["n1","n2"]],"n1":["var","ctx.x"],"n2":["var","ctx.x"]}` |
| P25 | term | C1 | n0 | none | `{"n0":["app","f13",["n1","n2"]],"n1":["var","ctx.x"],"n2":["var","ctx.x"]}` |

## Evidence records

Each record is a run record a build made, with the statement it concerns, the build and the record's origin. A finite comparison record says whether the comparison of the written value with the given values completed. The map is complete.

| Record | Statement | Kind | Check | Build | Origin | Run end |
|---|---|---|---|---|---|---|
| r01 | literal at P03 n2, sort s0 | check run | chkNat | B0 | made | accepted |
| r02 | literal at P04 n1, sort s0 | check run | chkNat | B0 | made | accepted |
| r03 | literal at P04 n3, sort s0 | check run | chkNat | B0 | made | accepted |
| r04 | literal at P14 n1, sort s0 | check run | chkNat | B0 | made | accepted |
| r05 | literal at P14 n1, sort s0 | check run | chkNat | B0 | made | rejected |
| r06 | literal at P14 n1, sort s0 | check run | chkNat | B0 | made | allowance stop, work axis |
| r07 | literal at P14 n1, sort s0 | check run | chkNat | B0 | made | allowance stop, construction axis |
| r08 | literal at P14 n1, sort s0 | check run | chkNat | B1 | made by B1, not replayed by B0 | accepted |
| r09 | literal at P15 n1, sort s1 | finite comparison | none | B0 | made | completed |
| r10 | literal at P16 n1, sort s1 | finite comparison | none | B0 | made | completed |
| r11 | literal at P15 n1, sort s1 | finite comparison | none | B0 | made | unfinished |
| r12 | literal at P20 n1, sort s2 | check run | chkBit2 | B0 | made | accepted |
| r13 | literal at P20 n1, sort s2 | finite comparison | none | B0 | made | completed |
| r14 | literal at P23 n1, sort s4(4:s0) | check run | chkVec | B0 | made | rejected |

| Store | Complete record set |
|---|---|
| E00 | empty |
| E01 | r01 |
| E02 | r02, r03 |
| E03 | r04 |
| E04 | r05 |
| E05 | r06 |
| E06 | r07 |
| E07 | r08 |
| E08 | r04, r05 |
| E09 | r09 |
| E10 | r10 |
| E11 | r11 |
| E12 | r12, r13 |
| E13 | r14 |

## Obligation generation

| ID | Program | Store |
|---|---|---|
| G01 | P01 | E00 |
| G02 | P02 | E00 |
| G03 | P03 | E01 |
| G04 | P04 | E02 |
| G05 | P05 | E00 |
| G06 | P06 | E00 |
| G07 | P07 | E00 |

## Declarations, indices and binders

| ID | Program | Store |
|---|---|---|
| G08 | P08 | E00 |
| G09 | P09 | E00 |
| G10 | P10 | E00 |
| G11 | P11 | E00 |
| G12 | P12 | E00 |
| G13 | P13 | E00 |

## Evidence reading

| ID | Program | Store |
|---|---|---|
| G14 | P14 | E03 |
| G15 | P14 | E04 |
| G16 | P14 | E05 |
| G17 | P14 | E06 |
| G18 | P14 | E00 |
| G19 | P14 | E07 |
| G20 | P14 | E08 |
| G21 | P15 | E09 |
| G22 | P16 | E10 |
| G23 | P15 | E11 |

## Disposition

| ID | Program | Store |
|---|---|---|
| G24 | P17 | E00 |
| G25 | P18 | E00 |
| G26 | P19 | E00 |
| G27 | P20 | E12 |
| G28 | P21 | E00 |
| G29 | P22 | E00 |
| G30 | P23 | E13 |
| G31 | P24 | E00 |
| G32 | P25 | E00 |

<a id="admission-premises"></a>

## Trial premises

**PROPOSED.**
- Use the program, context, site, store and record maps of every start as printed.
- Derive a Report and a Record separately for each track. Each Record uses child-first, parameter order and keeps the ordered generation inventory. **SOURCE.** After the first refusal, leave later rows unread, marked unvisited after stop (owner decision, 2026-11-28). **PROPOSED.** Do the same when an unmet prerequisite stops the judgment with no decision.
- **Paper track (J).** Where two references resolve to one ground sort node, that identity may be used as a stated premise.
- **Direct track.** Inspect applicable scoped records at reached sites. To rely on a record, use its evidence kind, the sort account, the qualified manifest and B0's own run or replay.
- **Records and manifests.** Each record of the grid is a summary. Its manifest is symbolic, and that manifest's qualification is a premise on both tracks.

## Inputs the grid leaves open

**PROPOSED · f11's multiplicity.** The signature table gives f11 (display `hb`) a bound parameter with its variable and result sorts, but no multiplicity, which a complete signature must state, with no default (L60, L61, proposed). Use a projected membership context for f11, with its variable and result sorts as given and its multiplicity unspecified; neither one nor any is defaulted. Validating a complete signature, or the whole theory, first would be a different exercise.

**PROPOSED · A tuple-valued literal.** The grid writes a tuple value as a literal at a sort of the Vec family. The value is supplied data. Whether a separately supplied mapping admits it as that literal's input is not stated by the grid. Treat the mapping as present and as absent, as two cases. Field count alone establishes no checker law.

**PROPOSED · The runtime test for s7.** The grid's test map supplies testEven for s7. Treat its use as a runtime test as a hypothesis: its contract (applicability, indices, use-once handling, charging and failure) is not reviewed (L36, L37, L38).

**SOURCE · Guard failure.** The fixed slice-1 bound permits the failure of a build-inserted guard or check (L35, owner decision).

[L60, L61, L35, L36, L37, L38]

## Value form

<a id="supplied-tuple"></a>

### Tuple values

**SOURCE.** The tuple is a basic kind of value (L62, owner adoption, decided). Its proposed representation in the language is a fixed ordered collection of values, immutable and read by position (L62). Write ⟨v₁, …, vₙ⟩ for the value with those fields in that order.

**PROPOSED.** A tuple supplied in a literal inquiry is already a value. Forming a tuple by evaluating field expressions is a different operation. The value form establishes neither a literal-input mapping nor a checker result. Apply the mapping alternatives in [Trial premises](CASES-ADMISSION.md#admission-premises) and the account for the requested sort in [EVIDENCE.md](EVIDENCE.md).
