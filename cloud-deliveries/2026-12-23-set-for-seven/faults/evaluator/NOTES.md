# Notes on the bank of planted faults

822 mutants, all compile. The pool of 2,679 starts notices 779 and misses 43: 6 can't be shown by any start (member `equivalent` in `mutants.json`), 37 have a start of their own in `extra.jsonl`.

| Group | Mutants | Missed by the pool |
|---|---|---|
| ranges | 251 | 4 |
| prices | 151 | 1 |
| names | 29 | 1 |
| divisor | 9 | 0 |
| pair | 10 | 0 |
| texts | 37 | 4 |
| shift | 21 | 0 |
| certified | 34 | 2 |
| S | 41 | 5 |
| D | 26 | 3 |
| deficits | 17 | 0 |
| phases | 38 | 1 |
| refusals | 20 | 0 |
| interruption | 21 | 0 |
| wrong-kind | 21 | 1 |
| values | 41 | 0 |
| screen | 19 | 18 |
| profile | 18 | 2 |
| pending | 12 | 1 |
| projection | 6 | 0 |

## Limits

- `pool-first.json` was made with `--first`: whether a mutant is killed is known for all 2,679 starts, but its list of kills stops at the first block with a kill. The complete lists (without `--first`) were NOT RUN on the pool; at the speed seen here (about 600 runs a second with three at a time) they take about two hours. `extra-kills.json` is complete, for the 37 starts of `extra.jsonl`.
- The four mutants `wrong-only-*` and `shared-once` were noticed only by a crash of the mutant (exit 5) in the blocks that were run, not by a wrong record; so was `wrong-after-zero` by its own start. Any start that reaches the place notices them.
- Two rules can't be planted visibly: `no name is taken` at a stop before Commit (no line follows that could show a name), and the memory rules, which were left out by order.
- "Smallest" means: of the written shape, the least W+C from W = 0 up, with C from a short list (20 where C plays no part). Shapes were chosen by hand.
- All extra starts have the profile a4-pair, batch `OCF`. The pool's 7 a3b-pair starts already notice the seven names under an old profile.

## Missed, and no start can show them

- `range-or-size-1-column-turned`: or: the range of operand 1, sweep column, in the size pass is shown in the other direction. Reason: the width of x or y is always m, so c = R = m; the size pass has the digit m-1 alone: the range has one digit only, so its two directions are written alike.
- `range-or-size-2-column-turned`: or: the range of operand 2, sweep column, in the size pass is shown in the other direction. Reason: the width of x or y is always m, so c = R = m; the size pass has the digit m-1 alone: the range has one digit only, so its two directions are written alike.
- `range-shl-size-1-zero-test-turned`: shl: the range of operand 1, sweep zero-test, in the size pass is shown in the other direction. Reason: the zero test is 0 to 0: the range has one digit only, so its two directions are written alike.
- `range-or-stage-whole`: or: the emission is shown over the whole width of each operand, not up to c-1. Reason: the width of x or y is always m, so c = R = m, and min(c,v) = v.
- `price-or-c-R`: or: c is R and not the width of the result. Reason: the width of x or y is always m, so c = R = m.
- `D-merge-S-neighbour`: Point 1 and the interval from 2 (C = 0) are merged into one interval. Reason: S has a point only for a = 1, b >= 2. The point's image is 1 only if C = 0, and then the lower end is 1+L >= 3, never 2.

## Missed, with the start that shows them

**`names-wrong-kind-takes`** · A wrong kind of the seven uses up a number.

```json
{"admissions":{"h":"x"},"batch":"OCF","builtin_pool":[],"context":{"admission":"A","admission_map":"M","build":"B","descriptors":{"canonical":"K0","hash":"H0","profile":"a4-pair"},"export":"b","program":"P","schedule":"no-external-interruption","scope":"serial-root"},"declarations":[],"grant":{"C":20,"W":12},"offered":["h"],"pool":{"x":1},"program":{"definitions":{"d":{"parameters":["p"],"root":"r","sites":{"a":["local","d.p"],"b":["local","d.p"],"r":["tuple",["w","b"]],"t":["tuple",[]],"w":["prim","mul",["a","t"]]}}},"entry":"d"},"selection":["d","r",1],"start":"shows-names-wrong-kind-takes"}
```

**`certified-deficit-null`** · Certified stop: the second number of deficits is always null.

```json
{"admissions":{"h":"x"},"batch":"OCF","builtin_pool":[],"context":{"admission":"A","admission_map":"M","build":"B","descriptors":{"canonical":"K0","hash":"H0","profile":"a4-pair"},"export":"b","program":"P","schedule":"no-external-interruption","scope":"serial-root"},"declarations":[],"grant":{"C":9,"W":3},"offered":["h"],"pool":{"x":2,"y":4},"program":{"definitions":{"d":{"parameters":["p"],"root":"r","sites":{"a":["local","d.p"],"b":["literal","y"],"r":["prim","shl",["a","b"]]}}},"entry":"d"},"selection":["d","r",1],"start":"shows-certified-deficit-null"}
```

**`certified-power-zero`** · On a certified stop D is never called sufficient.

```json
{"admissions":{"h":"x"},"batch":"OCF","builtin_pool":[],"context":{"admission":"A","admission_map":"M","build":"B","descriptors":{"canonical":"K0","hash":"H0","profile":"a4-pair"},"export":"b","program":"P","schedule":"no-external-interruption","scope":"serial-root"},"declarations":[],"grant":{"C":9,"W":3},"offered":["h"],"pool":{"x":2,"y":4},"program":{"definitions":{"d":{"parameters":["p"],"root":"r","sites":{"a":["local","d.p"],"b":["literal","y"],"r":["prim","shl",["a","b"]]}}},"entry":"d"},"selection":["d","r",1],"start":"shows-certified-power-zero"}
```

**`S-add-one-digit`** · add: S is {a+1} also at a = b = 1.

```json
{"admissions":{"h":"x"},"batch":"OCF","builtin_pool":[],"context":{"admission":"A","admission_map":"M","build":"B","descriptors":{"canonical":"K0","hash":"H0","profile":"a4-pair"},"export":"b","program":"P","schedule":"no-external-interruption","scope":"serial-root"},"declarations":[],"grant":{"C":0,"W":3},"offered":["h"],"pool":{"x":1},"program":{"definitions":{"d":{"parameters":["p"],"root":"r","sites":{"a":["local","d.p"],"b":["literal","x"],"r":["prim","add",["a","b"]]}}},"entry":"d"},"selection":["d","r",1],"start":"shows-S-add-one-digit"}
```

**`S-add-equal`** · add: S is {m,m+1} also if a = b >= 2.

```json
{"admissions":{"h":"x"},"batch":"OCF","builtin_pool":[],"context":{"admission":"A","admission_map":"M","build":"B","descriptors":{"canonical":"K0","hash":"H0","profile":"a4-pair"},"export":"b","program":"P","schedule":"no-external-interruption","scope":"serial-root"},"declarations":[],"grant":{"C":0,"W":3},"offered":["h"],"pool":{"x":2},"program":{"definitions":{"d":{"parameters":["p"],"root":"r","sites":{"a":["local","d.p"],"b":["literal","x"],"r":["prim","add",["a","b"]]}}},"entry":"d"},"selection":["d","r",1],"start":"shows-S-add-equal"}
```

**`S-sub-equal`** · sub: S goes up to a if a = b.

```json
{"admissions":{"h":"x"},"batch":"OCF","builtin_pool":[],"context":{"admission":"A","admission_map":"M","build":"B","descriptors":{"canonical":"K0","hash":"H0","profile":"a4-pair"},"export":"b","program":"P","schedule":"no-external-interruption","scope":"serial-root"},"declarations":[],"grant":{"C":0,"W":3},"offered":["h"],"pool":{"x":2},"program":{"definitions":{"d":{"parameters":["p"],"root":"r","sites":{"a":["local","d.p"],"b":["literal","x"],"r":["prim","sub",["a","b"]]}}},"entry":"d"},"selection":["d","r",1],"start":"shows-S-sub-equal"}
```

**`S-sub-one-wider`** · sub: a = b+1 is treated like the wider case, S = {a-1,a}.

```json
{"admissions":{"h":"x"},"batch":"OCF","builtin_pool":[],"context":{"admission":"A","admission_map":"M","build":"B","descriptors":{"canonical":"K0","hash":"H0","profile":"a4-pair"},"export":"b","program":"P","schedule":"no-external-interruption","scope":"serial-root"},"declarations":[],"grant":{"C":0,"W":3},"offered":["h"],"pool":{"x":4,"y":2},"program":{"definitions":{"d":{"parameters":["p"],"root":"r","sites":{"a":["local","d.p"],"b":["literal","y"],"r":["prim","sub",["a","b"]]}}},"entry":"d"},"selection":["d","r",1],"start":"shows-S-sub-one-wider"}
```

**`S-sub-narrower`** · sub: S goes up to a if a < b.

```json
{"admissions":{"h":"x"},"batch":"OCF","builtin_pool":[],"context":{"admission":"A","admission_map":"M","build":"B","descriptors":{"canonical":"K0","hash":"H0","profile":"a4-pair"},"export":"b","program":"P","schedule":"no-external-interruption","scope":"serial-root"},"declarations":[],"grant":{"C":0,"W":3},"offered":["h"],"pool":{"x":2,"y":4},"program":{"definitions":{"d":{"parameters":["p"],"root":"r","sites":{"a":["local","d.p"],"b":["literal","y"],"r":["prim","sub",["a","b"]]}}},"entry":"d"},"selection":["d","r",1],"start":"shows-S-sub-narrower"}
```

**`D-merge-neighbour`** · Point 0 and an interval from 1 are merged.

```json
{"admissions":{"h":"x"},"batch":"OCF","builtin_pool":[],"context":{"admission":"A","admission_map":"M","build":"B","descriptors":{"canonical":"K0","hash":"H0","profile":"a4-pair"},"export":"b","program":"P","schedule":"no-external-interruption","scope":"serial-root"},"declarations":[],"grant":{"C":2,"W":3},"offered":["h"],"pool":{"x":1,"y":2},"program":{"definitions":{"d":{"parameters":["p"],"root":"r","sites":{"a":["local","d.p"],"b":["literal","y"],"r":["prim","shl",["a","b"]]}}},"entry":"d"},"selection":["d","r",1],"start":"shows-D-merge-neighbour"}
```

**`D-by-grant`** · D is counted from the granted construction and not from what is left.

```json
{"admissions":{"h":"x"},"batch":"OCF","builtin_pool":[],"context":{"admission":"A","admission_map":"M","build":"B","descriptors":{"canonical":"K0","hash":"H0","profile":"a4-pair"},"export":"b","program":"P","schedule":"no-external-interruption","scope":"serial-root"},"declarations":[],"grant":{"C":1,"W":46},"offered":["h"],"pool":{"x":1},"program":{"definitions":{"d":{"parameters":["p"],"root":"r","sites":{"a":["local","d.p"],"b":["literal","x"],"c":["local","d.p"],"m":["prim","mul",["a","b"]],"r":["prim","mul",["m","c"]]}}},"entry":"d"},"selection":["d","r",1],"start":"shows-D-by-grant"}
```

**`phase-size-skipped-C0-divmod`** · divmod.funded: if C = 0 the size pass is not shown before the refusal.

```json
{"admissions":{"h":"x"},"batch":"OCF","builtin_pool":[],"context":{"admission":"A","admission_map":"M","build":"B","descriptors":{"canonical":"K0","hash":"H0","profile":"a4-pair"},"export":"b","program":"P","schedule":"no-external-interruption","scope":"serial-root"},"declarations":[],"grant":{"C":0,"W":67},"offered":["h"],"pool":{"x":1},"program":{"definitions":{"d":{"parameters":["p"],"root":"r","sites":{"a":["local","d.p"],"b":["literal","x"],"r":["prim","divmod",["a","b"]]}}},"entry":"d"},"selection":["d","r",1],"start":"shows-phase-size-skipped-C0-divmod"}
```

**`wrong-after-zero`** · A tuple divided by 0 takes the row divmod.zero.

```json
{"admissions":{"h":"x"},"batch":"OCF","builtin_pool":[],"context":{"admission":"A","admission_map":"M","build":"B","descriptors":{"canonical":"K0","hash":"H0","profile":"a4-pair"},"export":"b","program":"P","schedule":"no-external-interruption","scope":"serial-root"},"declarations":[],"grant":{"C":20,"W":3},"offered":["h"],"pool":{"x":0},"program":{"definitions":{"d":{"parameters":["p"],"root":"r","sites":{"a":["tuple",[]],"b":["local","d.p"],"r":["prim","divmod",["a","b"]]}}},"entry":"d"},"selection":["d","r",1],"start":"shows-wrong-after-zero"}
```

**`screen-mul-left`** · An analysis as left operand of mul passes the screen before entry.

```json
{"admissions":{"h":"x"},"batch":"OCF","builtin_pool":[],"context":{"admission":"A","admission_map":"M","build":"B","descriptors":{"canonical":"K0","hash":"H0","profile":"a4-pair"},"export":"b","program":"P","schedule":"no-external-interruption","scope":"serial-root"},"declarations":[],"grant":{"C":20,"W":0},"offered":["h"],"pool":{"x":1},"program":{"definitions":{"d":{"parameters":["p"],"root":"r","sites":{"a":["case_of","s","option",[],"e"],"b":["literal","x"],"e":["literal","x"],"r":["prim","mul",["a","b"]],"s":["local","d.p"]}}},"entry":"d"},"selection":["d","r",1],"start":"shows-screen-mul-left"}
```

**`screen-mul-right`** · An analysis as right operand of mul passes the screen before entry.

```json
{"admissions":{"h":"x"},"batch":"OCF","builtin_pool":[],"context":{"admission":"A","admission_map":"M","build":"B","descriptors":{"canonical":"K0","hash":"H0","profile":"a4-pair"},"export":"b","program":"P","schedule":"no-external-interruption","scope":"serial-root"},"declarations":[],"grant":{"C":20,"W":0},"offered":["h"],"pool":{"x":1},"program":{"definitions":{"d":{"parameters":["p"],"root":"r","sites":{"a":["case_of","s","option",[],"e"],"b":["literal","x"],"e":["literal","x"],"r":["prim","mul",["b","a"]],"s":["local","d.p"]}}},"entry":"d"},"selection":["d","r",1],"start":"shows-screen-mul-right"}
```

**`screen-divmod-left`** · An analysis as left operand of divmod passes the screen before entry.

```json
{"admissions":{"h":"x"},"batch":"OCF","builtin_pool":[],"context":{"admission":"A","admission_map":"M","build":"B","descriptors":{"canonical":"K0","hash":"H0","profile":"a4-pair"},"export":"b","program":"P","schedule":"no-external-interruption","scope":"serial-root"},"declarations":[],"grant":{"C":20,"W":0},"offered":["h"],"pool":{"x":1},"program":{"definitions":{"d":{"parameters":["p"],"root":"r","sites":{"a":["case_of","s","option",[],"e"],"b":["literal","x"],"e":["literal","x"],"r":["prim","divmod",["a","b"]],"s":["local","d.p"]}}},"entry":"d"},"selection":["d","r",1],"start":"shows-screen-divmod-left"}
```

**`screen-divmod-right`** · An analysis as right operand of divmod passes the screen before entry.

```json
{"admissions":{"h":"x"},"batch":"OCF","builtin_pool":[],"context":{"admission":"A","admission_map":"M","build":"B","descriptors":{"canonical":"K0","hash":"H0","profile":"a4-pair"},"export":"b","program":"P","schedule":"no-external-interruption","scope":"serial-root"},"declarations":[],"grant":{"C":20,"W":0},"offered":["h"],"pool":{"x":1},"program":{"definitions":{"d":{"parameters":["p"],"root":"r","sites":{"a":["case_of","s","option",[],"e"],"b":["literal","x"],"e":["literal","x"],"r":["prim","divmod",["b","a"]],"s":["local","d.p"]}}},"entry":"d"},"selection":["d","r",1],"start":"shows-screen-divmod-right"}
```

**`screen-shl-left`** · An analysis as left operand of shl passes the screen before entry.

```json
{"admissions":{"h":"x"},"batch":"OCF","builtin_pool":[],"context":{"admission":"A","admission_map":"M","build":"B","descriptors":{"canonical":"K0","hash":"H0","profile":"a4-pair"},"export":"b","program":"P","schedule":"no-external-interruption","scope":"serial-root"},"declarations":[],"grant":{"C":20,"W":0},"offered":["h"],"pool":{"x":1},"program":{"definitions":{"d":{"parameters":["p"],"root":"r","sites":{"a":["case_of","s","option",[],"e"],"b":["literal","x"],"e":["literal","x"],"r":["prim","shl",["a","b"]],"s":["local","d.p"]}}},"entry":"d"},"selection":["d","r",1],"start":"shows-screen-shl-left"}
```

**`screen-shl-right`** · An analysis as right operand of shl passes the screen before entry.

```json
{"admissions":{"h":"x"},"batch":"OCF","builtin_pool":[],"context":{"admission":"A","admission_map":"M","build":"B","descriptors":{"canonical":"K0","hash":"H0","profile":"a4-pair"},"export":"b","program":"P","schedule":"no-external-interruption","scope":"serial-root"},"declarations":[],"grant":{"C":20,"W":0},"offered":["h"],"pool":{"x":1},"program":{"definitions":{"d":{"parameters":["p"],"root":"r","sites":{"a":["case_of","s","option",[],"e"],"b":["literal","x"],"e":["literal","x"],"r":["prim","shl",["b","a"]],"s":["local","d.p"]}}},"entry":"d"},"selection":["d","r",1],"start":"shows-screen-shl-right"}
```

**`screen-shr-left`** · An analysis as left operand of shr passes the screen before entry.

```json
{"admissions":{"h":"x"},"batch":"OCF","builtin_pool":[],"context":{"admission":"A","admission_map":"M","build":"B","descriptors":{"canonical":"K0","hash":"H0","profile":"a4-pair"},"export":"b","program":"P","schedule":"no-external-interruption","scope":"serial-root"},"declarations":[],"grant":{"C":20,"W":0},"offered":["h"],"pool":{"x":1},"program":{"definitions":{"d":{"parameters":["p"],"root":"r","sites":{"a":["case_of","s","option",[],"e"],"b":["literal","x"],"e":["literal","x"],"r":["prim","shr",["a","b"]],"s":["local","d.p"]}}},"entry":"d"},"selection":["d","r",1],"start":"shows-screen-shr-left"}
```

**`screen-shr-right`** · An analysis as right operand of shr passes the screen before entry.

```json
{"admissions":{"h":"x"},"batch":"OCF","builtin_pool":[],"context":{"admission":"A","admission_map":"M","build":"B","descriptors":{"canonical":"K0","hash":"H0","profile":"a4-pair"},"export":"b","program":"P","schedule":"no-external-interruption","scope":"serial-root"},"declarations":[],"grant":{"C":20,"W":0},"offered":["h"],"pool":{"x":1},"program":{"definitions":{"d":{"parameters":["p"],"root":"r","sites":{"a":["case_of","s","option",[],"e"],"b":["literal","x"],"e":["literal","x"],"r":["prim","shr",["b","a"]],"s":["local","d.p"]}}},"entry":"d"},"selection":["d","r",1],"start":"shows-screen-shr-right"}
```

**`screen-and-left`** · An analysis as left operand of and passes the screen before entry.

```json
{"admissions":{"h":"x"},"batch":"OCF","builtin_pool":[],"context":{"admission":"A","admission_map":"M","build":"B","descriptors":{"canonical":"K0","hash":"H0","profile":"a4-pair"},"export":"b","program":"P","schedule":"no-external-interruption","scope":"serial-root"},"declarations":[],"grant":{"C":20,"W":0},"offered":["h"],"pool":{"x":1},"program":{"definitions":{"d":{"parameters":["p"],"root":"r","sites":{"a":["case_of","s","option",[],"e"],"b":["literal","x"],"e":["literal","x"],"r":["prim","and",["a","b"]],"s":["local","d.p"]}}},"entry":"d"},"selection":["d","r",1],"start":"shows-screen-and-left"}
```

**`screen-and-right`** · An analysis as right operand of and passes the screen before entry.

```json
{"admissions":{"h":"x"},"batch":"OCF","builtin_pool":[],"context":{"admission":"A","admission_map":"M","build":"B","descriptors":{"canonical":"K0","hash":"H0","profile":"a4-pair"},"export":"b","program":"P","schedule":"no-external-interruption","scope":"serial-root"},"declarations":[],"grant":{"C":20,"W":0},"offered":["h"],"pool":{"x":1},"program":{"definitions":{"d":{"parameters":["p"],"root":"r","sites":{"a":["case_of","s","option",[],"e"],"b":["literal","x"],"e":["literal","x"],"r":["prim","and",["b","a"]],"s":["local","d.p"]}}},"entry":"d"},"selection":["d","r",1],"start":"shows-screen-and-right"}
```

**`screen-or-left`** · An analysis as left operand of or passes the screen before entry.

```json
{"admissions":{"h":"x"},"batch":"OCF","builtin_pool":[],"context":{"admission":"A","admission_map":"M","build":"B","descriptors":{"canonical":"K0","hash":"H0","profile":"a4-pair"},"export":"b","program":"P","schedule":"no-external-interruption","scope":"serial-root"},"declarations":[],"grant":{"C":20,"W":0},"offered":["h"],"pool":{"x":1},"program":{"definitions":{"d":{"parameters":["p"],"root":"r","sites":{"a":["case_of","s","option",[],"e"],"b":["literal","x"],"e":["literal","x"],"r":["prim","or",["a","b"]],"s":["local","d.p"]}}},"entry":"d"},"selection":["d","r",1],"start":"shows-screen-or-left"}
```

**`screen-or-right`** · An analysis as right operand of or passes the screen before entry.

```json
{"admissions":{"h":"x"},"batch":"OCF","builtin_pool":[],"context":{"admission":"A","admission_map":"M","build":"B","descriptors":{"canonical":"K0","hash":"H0","profile":"a4-pair"},"export":"b","program":"P","schedule":"no-external-interruption","scope":"serial-root"},"declarations":[],"grant":{"C":20,"W":0},"offered":["h"],"pool":{"x":1},"program":{"definitions":{"d":{"parameters":["p"],"root":"r","sites":{"a":["case_of","s","option",[],"e"],"b":["literal","x"],"e":["literal","x"],"r":["prim","or",["b","a"]],"s":["local","d.p"]}}},"entry":"d"},"selection":["d","r",1],"start":"shows-screen-or-right"}
```

**`screen-xor-left`** · An analysis as left operand of xor passes the screen before entry.

```json
{"admissions":{"h":"x"},"batch":"OCF","builtin_pool":[],"context":{"admission":"A","admission_map":"M","build":"B","descriptors":{"canonical":"K0","hash":"H0","profile":"a4-pair"},"export":"b","program":"P","schedule":"no-external-interruption","scope":"serial-root"},"declarations":[],"grant":{"C":20,"W":0},"offered":["h"],"pool":{"x":1},"program":{"definitions":{"d":{"parameters":["p"],"root":"r","sites":{"a":["case_of","s","option",[],"e"],"b":["literal","x"],"e":["literal","x"],"r":["prim","xor",["a","b"]],"s":["local","d.p"]}}},"entry":"d"},"selection":["d","r",1],"start":"shows-screen-xor-left"}
```

**`screen-xor-right`** · An analysis as right operand of xor passes the screen before entry.

```json
{"admissions":{"h":"x"},"batch":"OCF","builtin_pool":[],"context":{"admission":"A","admission_map":"M","build":"B","descriptors":{"canonical":"K0","hash":"H0","profile":"a4-pair"},"export":"b","program":"P","schedule":"no-external-interruption","scope":"serial-root"},"declarations":[],"grant":{"C":20,"W":0},"offered":["h"],"pool":{"x":1},"program":{"definitions":{"d":{"parameters":["p"],"root":"r","sites":{"a":["case_of","s","option",[],"e"],"b":["literal","x"],"e":["literal","x"],"r":["prim","xor",["b","a"]],"s":["local","d.p"]}}},"entry":"d"},"selection":["d","r",1],"start":"shows-screen-xor-right"}
```

**`screen-let`** · An analysis at the end of a let as operand of the seven passes the screen.

```json
{"admissions":{"h":"x"},"batch":"OCF","builtin_pool":[],"context":{"admission":"A","admission_map":"M","build":"B","descriptors":{"canonical":"K0","hash":"H0","profile":"a4-pair"},"export":"b","program":"P","schedule":"no-external-interruption","scope":"serial-root"},"declarations":[],"grant":{"C":20,"W":0},"offered":["h"],"pool":{"x":1},"program":{"definitions":{"d":{"parameters":["p"],"root":"r","sites":{"a":["let","i","k"],"b":["literal","x"],"e":["literal","x"],"i":["local","d.p"],"k":["case_of","s","option",[],"e"],"r":["prim","mul",["a","b"]],"s":["local","d.p"]}}},"entry":"d"},"selection":["d","r",1],"start":"shows-screen-let"}
```

**`screen-let-one`** · The screen follows only one let for the seven, not a chain.

```json
{"admissions":{"h":"x"},"batch":"OCF","builtin_pool":[],"context":{"admission":"A","admission_map":"M","build":"B","descriptors":{"canonical":"K0","hash":"H0","profile":"a4-pair"},"export":"b","program":"P","schedule":"no-external-interruption","scope":"serial-root"},"declarations":[],"grant":{"C":20,"W":0},"offered":["h"],"pool":{"x":1},"program":{"definitions":{"d":{"parameters":["p"],"root":"r","sites":{"a":["let","i","l"],"b":["literal","x"],"e":["literal","x"],"i":["local","d.p"],"j":["local","d.p"],"k":["case_of","s","option",[],"e"],"l":["let","j","k"],"r":["prim","mul",["a","b"]],"s":["local","d.p"]}}},"entry":"d"},"selection":["d","r",1],"start":"shows-screen-let-one"}
```

**`screen-initializer`** · The screen refuses the seven also if an operand is a let whose initializer is an analysis.

```json
{"admissions":{"h":"x"},"batch":"OCF","builtin_pool":[],"context":{"admission":"A","admission_map":"M","build":"B","descriptors":{"canonical":"K0","hash":"H0","profile":"a4-pair"},"export":"b","program":"P","schedule":"no-external-interruption","scope":"serial-root"},"declarations":[],"grant":{"C":20,"W":0},"offered":["h"],"pool":{"x":1},"program":{"definitions":{"d":{"parameters":["p"],"root":"r","sites":{"a":["let","k","i"],"b":["literal","x"],"e":["literal","x"],"i":["local","d.p"],"k":["case_of","s","option",[],"e"],"r":["prim","mul",["a","b"]],"s":["local","d.p"]}}},"entry":"d"},"selection":["d","r",1],"start":"shows-screen-initializer"}
```

**`screen-dead`** · The screen looks also at definitions that no run can reach.

```json
{"admissions":{"h":"x"},"batch":"OCF","builtin_pool":[],"context":{"admission":"A","admission_map":"M","build":"B","descriptors":{"canonical":"K0","hash":"H0","profile":"a4-pair"},"export":"b","program":"P","schedule":"no-external-interruption","scope":"serial-root"},"declarations":[],"grant":{"C":20,"W":0},"offered":["h"],"pool":{"x":1},"program":{"definitions":{"d":{"parameters":["p"],"root":"a","sites":{"a":["local","d.p"]}},"g":{"parameters":["p"],"root":"r","sites":{"a":["case_of","s","option",[],"e"],"b":["literal","x"],"e":["literal","x"],"r":["prim","mul",["a","b"]],"s":["local","g.p"]}}},"entry":"d"},"selection":["d","a",1],"start":"shows-screen-dead"}
```

**`profile-top-divmod`** · A top-level member divmod is taken and ignored.

```json
{"admissions":{"h":"x"},"batch":"OCF","builtin_pool":[],"context":{"admission":"A","admission_map":"M","build":"B","descriptors":{"canonical":"K0","hash":"H0","profile":"a4-pair"},"export":"b","program":"P","schedule":"no-external-interruption","scope":"serial-root"},"declarations":[],"divmod":[],"grant":{"C":20,"W":0},"offered":["h"],"pool":{"x":1},"program":{"definitions":{"d":{"parameters":["p"],"root":"a","sites":{"a":["local","d.p"]}}},"entry":"d"},"selection":["d","a",1],"start":"shows-profile-top-divmod"}
```

**`profile-divmod-old-name`** · The name div is taken for divmod too.

```json
{"admissions":{"h":"x"},"batch":"OCF","builtin_pool":[],"context":{"admission":"A","admission_map":"M","build":"B","descriptors":{"canonical":"K0","hash":"H0","profile":"a4-pair"},"export":"b","program":"P","schedule":"no-external-interruption","scope":"serial-root"},"declarations":[],"grant":{"C":20,"W":0},"offered":["h"],"pool":{"x":1},"program":{"definitions":{"d":{"parameters":["p"],"root":"r","sites":{"a":["local","d.p"],"b":["literal","x"],"r":["prim","div",["a","b"]]}}},"entry":"d"},"selection":["d","r",1],"start":"shows-profile-divmod-old-name"}
```

**`text-symbolic-C`** · symbolic_deficit shows the granted construction under C.

```json
{"admissions":{"h":"x"},"batch":"OCF","builtin_pool":[],"context":{"admission":"A","admission_map":"M","build":"B","descriptors":{"canonical":"K0","hash":"H0","profile":"a4-pair"},"export":"b","program":"P","schedule":"no-external-interruption","scope":"serial-root"},"declarations":[],"grant":{"C":1,"W":46},"offered":["h"],"pool":{"x":1},"program":{"definitions":{"d":{"parameters":["p"],"root":"r","sites":{"a":["local","d.p"],"b":["literal","x"],"c":["local","d.p"],"m":["prim","mul",["a","b"]],"r":["prim","mul",["m","c"]]}}},"entry":"d"},"selection":["d","r",1],"start":"shows-text-symbolic-C"}
```

**`text-symbolic-C-divmod`** · divmod.funded: symbolic_deficit shows the granted construction under C.

```json
{"admissions":{"h":"x"},"batch":"OCF","builtin_pool":[],"context":{"admission":"A","admission_map":"M","build":"B","descriptors":{"canonical":"K0","hash":"H0","profile":"a4-pair"},"export":"b","program":"P","schedule":"no-external-interruption","scope":"serial-root"},"declarations":[],"grant":{"C":1,"W":46},"offered":["h"],"pool":{"x":1},"program":{"definitions":{"d":{"parameters":["p"],"root":"r","sites":{"a":["local","d.p"],"b":["literal","x"],"c":["local","d.p"],"m":["prim","mul",["a","b"]],"r":["prim","divmod",["m","c"]]}}},"entry":"d"},"selection":["d","r",1],"start":"shows-text-symbolic-C-divmod"}
```

**`text-symbolic-visit`** · symbolic_deficit always shows visit 1 (sized rows).

```json
{"admissions":{"h":"x"},"batch":"OCF","builtin_pool":[],"context":{"admission":"A","admission_map":"M","build":"B","descriptors":{"canonical":"K0","hash":"H0","profile":"a4-pair"},"export":"b","program":"P","schedule":"no-external-interruption","scope":"serial-root"},"declarations":[],"grant":{"C":1,"W":47},"offered":["h"],"pool":{"x":1},"program":{"definitions":{"d":{"parameters":["p"],"root":"r","sites":{"a":["local","d.p"],"b":["literal","x"],"m":["prim","mul",["a","b"]],"r":["prim","mul",["m","m"]]}}},"entry":"d"},"selection":["d","r",1],"start":"shows-text-symbolic-visit"}
```

**`text-symbolic-visit-divmod`** · symbolic_deficit always shows visit 1 (divmod).

```json
{"admissions":{"h":"x"},"batch":"OCF","builtin_pool":[],"context":{"admission":"A","admission_map":"M","build":"B","descriptors":{"canonical":"K0","hash":"H0","profile":"a4-pair"},"export":"b","program":"P","schedule":"no-external-interruption","scope":"serial-root"},"declarations":[],"grant":{"C":5,"W":69},"offered":["h"],"pool":{"x":1},"program":{"definitions":{"d":{"parameters":["p"],"root":"r","sites":{"a":["local","d.p"],"b":["literal","x"],"m":["prim","divmod",["a","b"]],"r":["prim","mul",["m","m"]]}}},"entry":"d"},"selection":["d","r",1],"start":"shows-text-symbolic-visit-divmod"}
```

**`pending-order-divmod`** · pending_primitives lists the innermost operation first (divmod, compare, wrong kinds).

```json
{"admissions":{"h":"x"},"batch":"OCF","builtin_pool":[],"context":{"admission":"A","admission_map":"M","build":"B","descriptors":{"canonical":"K0","hash":"H0","profile":"a4-pair"},"export":"b","program":"P","schedule":"no-external-interruption","scope":"serial-root"},"declarations":[],"grant":{"C":20,"W":3},"offered":["h"],"pool":{"x":1},"program":{"definitions":{"d":{"parameters":["p"],"root":"r","sites":{"a":["local","d.p"],"b":["literal","x"],"c":["local","d.p"],"e":["local","d.p"],"m":["prim","mul",["q","c"]],"q":["prim","divmod",["a","b"]],"r":["prim","mul",["m","e"]]}}},"entry":"d"},"selection":["d","r",1],"start":"shows-pending-order-divmod"}
```
