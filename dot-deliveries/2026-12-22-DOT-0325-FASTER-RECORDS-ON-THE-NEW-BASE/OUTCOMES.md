# SOURCE — exact outcome and comparison denominators

Every planned observer row completed. “Same native state” is actual native stdout/stderr byte comparison plus exit, ready, cap and terminal equality. Canonical matches to reference require both zero exit, no diagnostic/cap and exact stdout; identical tool refusal is not a canonical pass. Emitter refusal is not native execution.

| Population | Observer rows | Exact reference matches (each tested arm) | Native same state | Same emitter refusal | Baseline noncanonical/reference difference |
|---|---:|---:|---:|---:|---:|
| PEER | 264 | 120 | 182 | 82 | 62 |
| E3 | 400 | 358 | 364 | 36 | 6 |
| E2 | 44 | 44 | 44 | 0 | 0 |
| E1 | 10 | 10 | 10 | 0 | 0 |
| DRAW | 4000 | 3584 | 3584 | 416 | 0 |

## PEER exact reference/native-baseline ending pairs
| Reference ending | Baseline native ending / emitter refusal | Rows |
|---|---|---:|
| failure | refusal:emitter | 4 |
| pre-entry:admission | pre-entry:admission | 29 |
| pre-entry:configuration | pre-entry:configuration | 4 |
| pre-entry:profile | pre-entry:profile | 1 |
| return | refusal:emitter | 14 |
| return | return | 64 |
| return | tool-refusal:exit2 | 4 |
| stop:construction | stop:construction | 2 |
| stop:host-stop(memory) | refusal:emitter | 2 |
| stop:power-loss | stop:power-loss | 8 |
| stop:timer | stop:timer | 2 |
| stop:work | refusal:emitter | 2 |
| stop:work | stop:work | 10 |
| tool-refusal:analysis-operand | refusal:emitter | 2 |
| tool-refusal:analysis-operand | tool-refusal:analysis-operand | 12 |
| tool-refusal:exit2 | refusal:emitter | 58 |
| tool-refusal:exit2 | tool-refusal:exit2 | 22 |
| tool-refusal:grounds | tool-refusal:grounds | 24 |

Baseline refusal reasons:
- 2: E3 d.n: a call that fits no definition
- 4: E3 d: members of a definition
- 24: rules not supported yet
- 2: E3 f: f.r0.b0 is not the name of one binder in scope
- 2: Choice form of a pattern
- 2: E3 f: names of rule 0
- 2: E3 f: f.a is not the name of one binder in scope
- 2: Subject pool value
- 8: E3 members
- 2: E3 d: no site y
- 2: Choice name a⟩ has a mark of the printed form, one of . ( ) , ⟨ ⟩
- 2: E3 members of the program
- 2: E3 d: two things with one name
- 2: E3 d: a site that nothing reaches
- 2: E3 one offered handle
- 4: E3 f: two things with one name
- 2: E3 escaped string
- 2: E3 d: site p has two parents
- 2: E3 d: names
- 2: 'build'
- 2: E3 d: d.n.b0 is not the name of one binder in scope
- 2: duplicate key
- 2: E3 context
- 2: E3 d.x: a call that fits no definition
- 2: E3 d.x: parts

## E3 exact reference/native-baseline ending pairs
| Reference ending | Baseline native ending / emitter refusal | Rows |
|---|---|---:|
| failure | refusal:emitter | 26 |
| pre-entry:profile | pre-entry:profile | 4 |
| return | refusal:emitter | 2 |
| return | return | 182 |
| return | stop:stack guard | 2 |
| stop:construction | stop:construction | 44 |
| stop:work | refusal:emitter | 8 |
| stop:work | stop:work | 128 |
| tool-refusal:analysis-operand | tool-refusal:analysis-operand | 4 |

Baseline refusal reasons:
- 36: rules not supported yet

## E2 exact reference/native-baseline ending pairs
| Reference ending | Baseline native ending / emitter refusal | Rows |
|---|---|---:|
| pre-entry:profile | pre-entry:profile | 2 |
| return | return | 10 |
| stop:construction | stop:construction | 4 |
| stop:work | stop:work | 28 |

Baseline refusal reasons:
- None.

## E1 exact reference/native-baseline ending pairs
| Reference ending | Baseline native ending / emitter refusal | Rows |
|---|---|---:|
| check-reader | check-reader | 4 |
| pre-entry:profile | pre-entry:profile | 2 |
| return | return | 4 |

Baseline refusal reasons:
- None.

## DRAW exact reference/native-baseline ending pairs
| Reference ending | Baseline native ending / emitter refusal | Rows |
|---|---|---:|
| failure | refusal:emitter | 400 |
| pre-entry:profile | pre-entry:profile | 400 |
| return | refusal:emitter | 8 |
| return | return | 1788 |
| stop:construction | stop:construction | 488 |
| stop:work | refusal:emitter | 8 |
| stop:work | stop:work | 908 |

Baseline refusal reasons:
- 416: rules not supported yet
