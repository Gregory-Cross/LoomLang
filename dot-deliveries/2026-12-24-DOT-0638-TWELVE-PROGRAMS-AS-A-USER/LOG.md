# Writer log: unchanged first attempts and observed measurements

Intervals (UTC) are per-program wall time from preceding start stamp through saved first text. They include assistant generation/tool-call latency, exclude all translator/evaluator time and are **not** measured human typing or cognitive minutes. All first texts saved before tool source read. No invented hesitation, retry or error. First-writing time sum 69.26 sec (1.154 min).

| ID | elapsed s (min) | text lines/bytes | document bytes (compact tool output) | first result | W/C | messages |
|---|---:|---:|---:|---|---:|---|
|01-cap.loom|5.42 (0.090)|5/82|784|10|37/2|none|
|02-distance.loom|4.95 (0.083)|8/112|1307|8|85/6|none|
|03-rectangle.loom|5.78 (0.096)|9/148|1330|⟨22,28⟩|225/17|none|
|04-quotrem.loom|4.68 (0.078)|5/82|867|⟨11,5⟩|136/10|none|
|05-popcount.loom|4.77 (0.080)|11/170|1480|4|724/47|none|
|06-maximum.loom|5.42 (0.090)|10/206|1947|9|485/43|none|
|07-between.loom|5.81 (0.097)|11/239|2756|3|1036/86|none|
|08-first-multiple.loom|5.41 (0.090)|12/207|2059|option.1(12)|524/46|none|
|09-parity.loom|5.13 (0.085)|11/149|1397|parity.1(⟨⟩)|91/5|none|
|10-option-default.loom|6.34 (0.106)|10/186|1523|9|77/8|none|
|11-dot.loom|5.92 (0.099)|10/208|2185|68|610/50|none|
|12-reduce.loom|9.64 (0.161)|29/460|3492|option.1(⟨3,4,truth.1(⟨⟩)⟩)|739/53|none|

All 12 first translator exits0, no stderr, all 12 actual ordinary results matched hand list; no parser refusals, wrong answers, tool errors, grant stops, pre-entry, record caps or timeouts. Thus no actual error message text to display, no lines that produced an error. The before-tool WANTS.md logs each uncertainty instead. The raw record was not retained.

## Real work edits

| edit | edit elapsed s (min) | text lines/bytes | actual result | W/C | friction |
|---|---:|---:|---|---:|---|
|08-last-multiple.loom|3.69 (0.061)|13/227|option.1(15)|197/18|Reverse indexing needs countdown, explicit subtract1 guard to avoid saturation/OOB; changed loop parameter and start. No error.|
|09-four-parity.loom|3.52 (0.059)|13/206|parity.3(⟨⟩)|94/5|Update choice count plus add branch before general even, preserve zero priority, remember case number. No error.|
|11-longer-dot.loom|6.06 (0.101)|10/238|120|1669/160|Only input tuple changed; easy but count/paired length manual. No error.|

## Two manual JSON comparisons (same public answer and aggregate pair, not whole-byte equality)

| ID | original text s (min) | hand JSON s (min) | text lines/bytes | compact translated doc bytes | hand JSON lines/bytes | actual W/C both | first errors |
|---|---:|---:|---:|---:|---:|---:|---|
|02|4.95 (0.083)|8.47 (0.141)|8/112|1307|47/1530|85/6|0 both|
|08|5.41 (0.090)|13.44 (0.224)|12/207|2059|68/2418|524/46|0 both|

JSON effort includes repeated site names and bracket nesting; text effort includes learning unfamiliar surface notation. We solved these questions already, then wrote JSON, so algorithm-carryover biases the later JSON time downward. AI writes and timestamps are not human usability evidence. JSON format pretty printed manually for readability; compact generated size separately shown. Asked 0622 form not exactly bound, NOT RUN.

## Independent reader originals

| question | text lines/bytes | result | W/C | author test |
|---|---:|---|---:|---|
|absolute.loom|8/101|8|85/6|first original matched|
|divisible.loom|13/209|option.1(12)|524/46|first original matched|

Independent reader wrote from only page and two questions, reported same UTC-second file write stamps (resolution too coarse to time actual thinking). It did not execute or read tool. Author then ran the original two unchanged under separate freeze. Both success; reader uncertainty about expression in comparisons, divmod ordering and allowance estimate resolved on these examples only.

## Price command trial

All three commands exit0, no stderr. Default8-digit estimate sums every line once, including branches and never accounting for repeated calls or path choice. Q02 estimate209/18 vs actual85/6; Q08 317/35 vs524/46; Q12 471/36 vs739/53. These are not forecast errors: once-per-line illustrative cost is not a full-run quote. Paid page command NOT RUN since actual outputs were streamed and not retained; no claim about it.
