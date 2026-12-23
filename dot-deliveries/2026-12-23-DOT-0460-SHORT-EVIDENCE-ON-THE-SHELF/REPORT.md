# PARTIAL — ordinary gzip beats uncompressed changes; prefer a transport tool, not a second official form
SOURCE: Ordinary gzip on raw beats or equals D1-extension+gzip on 43/43 complete fresh streams; aggregate 16,396,667 raw gzip versus 17,387,083 D1 gzip bytes. The 0426 largest runs are sample replays, NOT full reruns. 42/42 old shelf runs completed; prime1009 separately below; incomplete prefixes are not passes. Each observed line was decoded byte for byte in all three short arms. No semantic or accepted evidence claim.
## Provenance and limits
SOURCE: 350 exact files supplied from immutable public base and five named output manifests, independently SHA256 and length checked in INPUT_BINDINGS.json. Used old evaluator built on Linux by Dot per 0426 REPORT.md (OCaml 4.14.1, GCC 14.2.0, two-function compatibility shim); executable SHA256 d5311621ce357ab00906952e09e0c74a45af2f622b37c701302774ba687881f9 rechecked; no new build or Linux changes. Shelf generator cases.py copied exactly from 0456, its shelf adapter exact 0408; 0426 largest complete starts require unbound 0423/checkers.py, MODEL.jsonl and 0419/e3.py,witness.py,upper.py,model.py, LOWER-MODEL.jsonl, UPPER-MODEL.jsonl, HAND-CONTROLS.jsonl; full regeneration NOT RUN. Exact retained first/last100 archive members verified via bound archive manifest. No other Loom sources used.
SOURCE: FREEZE, CODE-FREEZE, DAMAGE-FREEZE and ARCHIVE-FREEZE precede their respective checks. Live run 4GiB address cap inherited by child, common exclusive build.lock per run, 30s ordinary and 90s prime1009, 360s total planned. No storage proportional to output; only digests/counters and first five example pairs. Gzip level6 streaming, zlib framing. 4GiB address bound is per process; parent/child peak RSS separate; combined observed sum below 4GiB (see rows). Per-run time cap applies combined capture and checking, not evaluator alone; ordinary timings therefore not fair evaluator-only comparisons. Prefix rows are exact for checked lines only; an interruption during a line does not prove the unseen bytes. No installed or accepted run.
## Exact live comparisons
Both values are bytes, before/after ordinary gzip. D1 extension preserves original key order, shallow patches replace immediate fields, byte-splice uses prefix/suffix lengths and a base64 middle; all start with an empty previous state. Every short arm decoded and compared directly to raw before counting; the per-arm stream SHA is for transport, not a proof of evaluator correctness.
|Program|Size|Status|Lines|Raw / gzip|D1 / gzip|Shallow / gzip|Splice / gzip|Seconds|
|---|---|---|---:|---:|---:|---:|---:|---:|
|8|11|COMPLETE|3303|8,038,466 / 365,464|6,322,317 / 384,262|6,521,896 / 368,696|10,534,596 / 762,412|1.924|
|9|6|COMPLETE|3499|8,517,483 / 430,404|6,836,641 / 442,290|6,900,102 / 409,715|11,150,281 / 868,566|2.025|
|10|5|COMPLETE|1407|4,116,245 / 189,262|3,148,210 / 202,497|3,326,481 / 192,156|5,401,654 / 411,470|0.954|
|11|7|COMPLETE|8340|20,787,012 / 1,027,066|16,629,891 / 1,118,842|16,873,668 / 1,028,832|27,217,814 / 2,173,819|4.910|
|12|6|COMPLETE|1362|4,094,627 / 190,447|2,976,814 / 208,337|3,142,367 / 189,573|5,382,597 / 416,671|0.915|
|13|7|COMPLETE|2166|5,591,408 / 268,646|4,422,095 / 290,567|4,552,472 / 275,866|7,320,045 / 550,477|1.273|
|8|1009|COMPLETE|27620|78,298,667 / 3,653,211|59,045,565 / 3,734,379|62,083,100 / 3,608,630|102,727,207 / 7,904,968|19.383|
|8|2|COMPLETE|70|144,162 / 7,833|123,679 / 8,521|122,161 / 8,137|189,181 / 17,005|0.043|
|9|2|COMPLETE|1187|2,831,628 / 143,217|2,274,568 / 147,664|2,297,031 / 137,218|3,707,018 / 291,974|1.159|
|10|1|COMPLETE|1151|3,276,092 / 146,146|2,503,977 / 159,727|2,632,966 / 150,247|4,298,107 / 322,020|1.107|
|11|3|COMPLETE|3836|9,522,745 / 466,730|7,575,002 / 506,135|7,706,688 / 466,064|12,468,315 / 972,841|2.263|
|12|2|COMPLETE|766|2,223,370 / 104,794|1,652,340 / 114,554|1,720,962 / 103,500|2,921,122 / 229,786|0.554|
|13|3|COMPLETE|1262|3,148,582 / 153,608|2,501,990 / 164,950|2,564,940 / 155,668|4,121,253 / 310,267|0.972|
|8|3|COMPLETE|595|1,308,733 / 59,672|1,069,329 / 63,969|1,084,678 / 61,309|1,713,738 / 121,513|0.362|
|9|3|COMPLETE|1765|4,249,124 / 214,419|3,410,944 / 221,075|3,443,793 / 205,045|5,562,576 / 433,059|1.298|
|10|2|COMPLETE|1255|3,604,863 / 166,328|2,758,258 / 179,076|2,907,013 / 169,509|4,730,221 / 357,539|1.004|
|11|4|COMPLETE|4962|12,309,815 / 605,492|9,810,770 / 657,980|9,969,838 / 605,981|16,117,485 / 1,269,958|3.510|
|12|3|COMPLETE|915|2,678,294 / 125,923|1,978,721 / 137,520|2,066,790 / 124,466|3,519,293 / 275,511|0.756|
|13|4|COMPLETE|1488|3,751,804 / 182,430|2,974,938 / 196,390|3,054,621 / 185,836|4,911,011 / 370,724|0.937|
|8|5|COMPLETE|1128|2,638,621 / 120,057|2,105,503 / 127,013|2,161,129 / 121,858|3,455,749 / 248,648|0.710|
|9|4|COMPLETE|2343|5,664,961 / 285,832|4,546,325 / 294,614|4,589,146 / 273,028|7,416,111 / 576,152|1.645|
|10|3|COMPLETE|1303|3,777,186 / 174,070|2,885,267 / 187,261|3,042,324 / 177,439|4,956,504 / 374,074|1.029|
|11|5|COMPLETE|6088|15,132,171 / 746,378|12,080,873 / 811,922|12,268,079 / 747,183|19,813,484 / 1,566,742|4.131|
|12|4|COMPLETE|1064|3,141,668 / 147,364|2,308,154 / 160,792|2,418,828 / 146,059|4,128,649 / 322,414|0.758|
|13|5|COMPLETE|1714|4,362,667 / 211,313|3,455,158 / 227,862|3,551,800 / 215,860|5,710,909 / 431,003|1.103|
|8|7|COMPLETE|2377|5,679,516 / 258,317|4,496,371 / 275,036|4,609,188 / 262,315|7,442,873 / 533,204|1.401|
|9|5|COMPLETE|2921|7,084,395 / 357,897|5,685,171 / 368,770|5,738,037 / 341,646|9,274,274 / 720,645|1.735|
|10|4|COMPLETE|1375|3,987,473 / 182,300|3,058,591 / 194,516|3,231,762 / 185,321|5,233,079 / 399,203|0.958|
|11|6|COMPLETE|7214|17,945,372 / 886,150|14,341,944 / 965,055|14,557,140 / 887,610|23,496,651 / 1,869,316|4.434|
|12|5|COMPLETE|1213|3,614,615 / 168,734|2,641,280 / 184,509|2,778,031 / 167,653|4,750,869 / 370,153|0.817|
|13|6|COMPLETE|1940|4,968,325 / 240,053|3,930,532 / 259,283|4,043,909 / 245,850|6,503,883 / 491,000|1.322|
|8|original-1|COMPLETE|2377|5,660,900 / 257,961|4,483,660 / 274,914|4,594,520 / 262,073|7,419,317 / 535,425|1.494|
|9|original-1|COMPLETE|1187|2,821,246 / 143,740|2,267,655 / 148,205|2,288,765 / 137,667|3,693,466 / 291,378|0.801|
|10|original-1|COMPLETE|1151|3,266,088 / 146,051|2,497,414 / 159,429|2,625,126 / 150,100|4,285,087 / 323,707|0.852|
|11|original-1|COMPLETE|3823|9,462,523 / 465,406|7,531,991 / 504,170|7,659,062 / 464,385|12,390,692 / 970,078|2.405|
|12|original-1|COMPLETE|766|2,216,766 / 104,627|1,648,272 / 114,470|1,715,926 / 103,296|2,912,726 / 227,666|0.584|
|13|original-1|COMPLETE|1262|3,137,744 / 153,534|2,494,731 / 164,799|2,556,242 / 155,575|4,107,221 / 312,194|0.897|
|8|original-2|COMPLETE|348|755,351 / 34,810|623,154 / 37,702|628,663 / 36,043|989,458 / 69,878|0.215|
|9|original-2|COMPLETE|991|2,315,779 / 118,500|1,873,701 / 121,496|1,885,476 / 112,583|3,032,439 / 239,648|0.575|
|10|original-2|COMPLETE|1141|3,246,951 / 145,278|2,480,052 / 158,598|2,608,117 / 149,121|4,259,997 / 322,110|0.754|
|11|original-2|COMPLETE|1773|4,112,325 / 204,007|3,382,613 / 223,379|3,368,394 / 204,819|5,385,456 / 429,473|1.192|
|12|original-2|COMPLETE|14497|55,672,484 / 2,254,004|36,076,509 / 2,388,770|40,842,945 / 2,251,527|73,373,260 / 5,577,798|12.210|
|13|original-2|COMPLETE|740|1,837,465 / 89,192|1,454,852 / 95,783|1,496,295 / 91,189|2,406,692 / 180,755|0.460|
NOT RUN shelf rows: none; any missing rows remain unevaluated within this card.
SOURCE: 42 complete raw digests exactly agree with prior 0456 old ledger; 0 complete old-ledger nonmatches. Complete runs total 350,995,712 raw, 266,365,822 D1, 278,230,471 shallow. Shallow retains 85.98% of D1 size gain on aggregate
SOURCE: aggregate extension shallow+gzip 16,336,648 bytes; any small advantage over raw gzip is a transport-size observation, not a runtime speed advantage. INFERENCE: comparison of deep and shallow isolates aggregate savings due to recursively patching pending lists/objects instead of replacing the whole changed top-level field. Byte-splice can grow due to interleaved changes and base64. Repeated literal payloads are already well handled by ordinary gzip. Shallow may retain 90% on some runs, not automatically every run; table is the criterion. Gzip is simplest for compression alone and requires no JSON semantics. D1 still gives inspectable line-local patch structure at an extra transform cost.
SOURCE: 1 complete observed streams reached 64,000,000 raw bytes; 1 fit raw gzip or D1 below that cap. This is a transport representation threshold, not a new maximum input or evaluator runtime limit. Largest input among completed panel witnesses is not a global extremum. 64MiB is 67,108,864 bytes; rows can be assessed against either threshold. Prime1009 reports only the actually observed status and volume; no extrapolation from a partial stream.
## Historical 0426 archive replay (not complete run)
Each row is an actual exact preserved 100-line member. Reconstructing the intervening missing billions of bytes from a digest is impossible. No invented whole-run compression ratio.
|Key|Position|Raw/gzip|D1/gzip|Shallow/gzip|Splice/gzip|
|---|---|---:|---:|---:|---:|
|larger-W4col5-354|first|236,753/12,653|203,849/14,504|198,620/13,360|310,394/27,083|
|larger-W4col5-354|last|326,994/17,956|243,058/20,963|267,300/18,838|428,301/39,272|
|larger-square41|first|238,309/13,115|192,444/14,453|197,799/13,364|311,023/27,139|
|larger-square41|last|343,076/17,902|269,114/18,674|293,423/18,035|450,379/40,184|
|larger-sylvester64|first|245,879/13,395|197,141/14,730|201,735/13,646|321,033/26,846|
|larger-sylvester64|last|293,867/15,398|232,222/16,377|243,921/15,991|384,745/36,545|
## Damage and bounded inverse
SOURCE: D1 decoder checks sequence and patch type; use trusted manifest of expected raw line count and SHA256 to detect syntactically valid substitution. This is not authentication if manifest can also be replaced. Results from 500 frozen synthetic mutations on 20-line streams, independently checked healthy originals; earliest syntactic/sequence rejection or failure only at count/digest end. No claim of adversarial cryptographic security.
- changed, DIGEST: 9
- changed, PARSE_OR_SEQUENCE: 116
- cut, COUNT: 63
- cut, FRAME: 62
- foreign, DIGEST: 125
- swap, PARSE_OR_SEQUENCE: 125
SOURCE: memory bound is 4GiB address cap, scaling in maximum individual line/patch and gzip windows, not total record length. Python JSON parsing and recursive patch may use several copies of a line; measured maximum observed line and consumer RSS are in RUNS.jsonl. Oversized or deep corrupt input requires a bounded line/parser depth policy before production deployment. D1 is an extension of 0447: canonical JSON order originally sorted, actual writer order preserved, reorder uses full replacement; if compact UTF8 JSON differs, raw-base64 escape resets previous object. See codec.py. This extension does not change original evidence bytes.
## One step in the middle
PROPOSED: CP1 = [tag,nextIndex,base64ExactPreviousLine,previousLineSHA256,nextRawSHA256], trusted externally by checkpoint hash. Replay only target D1 frame with previous object and index; verify target raw hash. A checkpoint must itself be trusted, and its target digest must be chosen by the original committed writer; a self-supplied hash cannot prove correctness. A single checkpoint adds one previous line expanded by base64 plus 128 hex digest characters/framing. CHECKPOINT.json records a tested synthetic example and exact byte cost. For arbitrary random access, index checkpoints every K lines and replay at most K-1 deltas; cost checkpoint per K lines. A checkpoint proves target bytes against external trust, not the semantic legality of that step or the rest of the run.
## Owner lean (ten lines)
1. Keep old record as canonical evidence.
2. Add ordinary gzip transport tool first.
3. Gzip is independent of key spelling and order.
4. Keep D1 optional as inspectable differential view, never accepted by itself.
5. Regenerate exact old bytes before semantic checker.
6. Bind trusted digest/count and uncompressed length.
7. Use checkpoints only for local inspection, not whole-run proof.
8. Bound maximum record line and nesting before decoding untrusted input.
9. Do not confuse transport savings with evaluator serialization/runtime savings.
10. Revisit native short writing only after measuring total time and exact replay across whole large runs.
## Reader
The independent reader receives only format description and examples; report its returned verdict separately. No independent semantic review of evaluator or decoder implementation claimed.
## Replay
python -B delivery/run.py ; python -B delivery/damage.py ; python -B delivery/sample_archive.py. Use exact staged input paths and the verified 0426 build. No huge raw spool.


## Exact prior 0447 codec, separate second pass
The primary D1 arm is the order-preserving extension, not an identical implementation. This second pass invokes the exact bound 0447 delta.py, sorted compact JSON and canonical reread validation. It has no fallback and refuses bytes outside that domain. Exact prior P1 is also replayed on 0426 archive samples; not a bounded-history full-run candidate.
|Program|Size|Status|Raw/gzip|0447 D1/gzip|Seconds|
|---|---|---|---:|---:|---:|
|8|11|COMPLETE|8,038,466/365,464|5,476,807/385,900|1.644|
|9|6|COMPLETE|8,517,483/430,404|6,079,857/446,401|2.272|
|10|5|COMPLETE|4,116,245/189,262|2,746,608/206,224|0.848|
|11|7|COMPLETE|20,787,012/1,027,066|14,880,979/1,100,324|4.715|
|12|6|COMPLETE|4,094,627/190,447|2,640,510/202,651|1.078|
|13|7|COMPLETE|5,591,408/268,646|3,840,678/287,461|1.687|
|8|2|COMPLETE|144,162/7,833|108,269/9,009|0.036|
|9|2|COMPLETE|2,831,628/143,217|2,024,725/147,966|0.647|
|10|1|COMPLETE|3,276,092/146,146|2,195,714/164,524|0.716|
|11|3|COMPLETE|9,522,745/466,730|6,777,269/498,691|2.023|
|12|2|COMPLETE|2,223,370/104,794|1,462,126/112,370|0.507|
|13|3|COMPLETE|3,148,582/153,608|2,186,131/164,087|0.747|
|8|3|COMPLETE|1,308,733/59,672|929,616/64,853|0.339|
|9|3|COMPLETE|4,249,124/214,419|3,034,391/222,459|0.998|
|10|2|COMPLETE|3,604,863/166,328|2,411,901/183,014|0.770|
|11|4|COMPLETE|12,309,815/605,492|8,775,575/649,152|2.763|
|12|3|COMPLETE|2,678,294/125,923|1,753,967/134,709|0.572|
|13|4|COMPLETE|3,751,804/182,430|2,592,977/194,956|0.855|
|8|5|COMPLETE|2,638,621/120,057|1,825,643/127,881|0.642|
|9|4|COMPLETE|5,664,961/285,832|4,043,219/297,007|1.414|
|10|3|COMPLETE|3,777,186/174,070|2,522,932/192,277|0.909|
|11|5|COMPLETE|15,132,171/746,378|10,808,114/800,134|3.583|
|12|4|COMPLETE|3,141,668/147,364|2,047,542/157,393|0.664|
|13|5|COMPLETE|4,362,667/211,313|3,006,960/225,921|0.966|
|8|7|COMPLETE|5,679,516/258,317|3,902,681/276,599|1.269|
|9|5|COMPLETE|7,084,395/357,897|5,055,444/372,194|1.711|
|10|4|COMPLETE|3,987,473/182,300|2,666,169/197,534|0.896|
|11|6|COMPLETE|17,945,372/886,150|12,831,654/949,954|4.057|
|12|5|COMPLETE|3,614,615/168,734|2,343,343/179,934|0.919|
|13|6|COMPLETE|4,968,325/240,053|3,416,277/256,825|1.123|
|8|original-1|COMPLETE|5,660,900/257,961|3,893,803/276,369|1.539|
|9|original-1|COMPLETE|2,821,246/143,740|2,019,840/148,716|0.644|
|10|original-1|COMPLETE|3,266,088/146,051|2,191,030/164,454|0.815|
|11|original-1|COMPLETE|9,462,523/465,406|6,742,127/496,987|2.092|
|12|original-1|COMPLETE|2,216,766/104,627|1,459,112/112,288|0.534|
|13|original-1|COMPLETE|3,137,744/153,534|2,180,986/163,817|0.785|
|8|original-2|COMPLETE|755,351/34,810|544,276/38,233|0.192|
|9|original-2|COMPLETE|2,315,779/118,500|1,671,372/120,516|0.588|
|10|original-2|COMPLETE|3,246,951/145,278|2,175,143/163,541|0.690|
|11|original-2|COMPLETE|4,112,325/204,007|3,037,417/221,509|1.005|
|12|original-2|COMPLETE|55,672,484/2,254,004|31,163,179/2,346,777|10.479|
|13|original-2|COMPLETE|1,837,465/89,192|1,274,204/96,407|0.448|
|8|1009|COMPLETE|78,298,667/3,653,211|50,814,947/3,658,539|16.690|
SOURCE: exact original D1 vs independent primary capture digest agreement 43/43 overlapping whole runs; 0 mismatches.
SOURCE: exact original D1 uncompressed aggregate 233,555,514 versus raw 350,995,712; raw gzip 16,396,667. This ordinary tool preserves over 90% of D1 size gain by a wide margin when the goal is transport bytes, not an inspectable JSON delta.
SOURCE: exact original D1 fresh complete 43 streams; 43/43 raw gzip no larger, aggregate raw gzip 16,396,667 vs original D1 gzip 17,216,557.
|Archive|Position|0447 D1/gzip|0447 P1/gzip|
|---|---|---:|---:|
|larger-W4col5-354|first|181,814/14,944|133,918/18,708|
|larger-W4col5-354|last|220,494/22,237|182,113/28,733|
|larger-square41|first|180,877/15,352|139,290/20,082|
|larger-square41|last|231,942/16,244|175,971/25,483|
|larger-sylvester64|first|181,074/15,319|139,312/19,935|
|larger-sylvester64|last|208,172/17,477|153,491/23,178|
SOURCE: each exact archive inverse passed; ordinary raw gzip beats prior D1+gzip in five of six, prior P1+gzip in six of six. P1 is smaller uncompressed but persistent state and more gzip overhead. FIELDS.tsv (archive only) counts exact top-level compact value bytes, and equal values on adjacent lines within each sample, excluding key/separator bytes. start_context: 356,608 bytes, of which 353,024 adjacent-equal; pending_arguments 106,975 / 65,890; pending_primitives 186,763 / 7,733. This is where whole repeated fields save; nested changed-prefix compression is not captured by equality tally. No additive attribution of patch overhead.
SOURCE: actual prime11 first five record sample checkpoint cost 1,599 bytes vs 1,089 previous raw bytes; target frame 2,290, reconstructs exact 2,273 bytes. Checkpoint tested on actual line4, not claimed to be whole-run midpoint.
SOURCE: true midpoint prime1009 line13,810 of27,620; CP1 2,763 bytes vs previous raw 1,957; target short 1,702 and exact raw 1,994. Full raw SHA matches primary. The checkpoint alone is not a proof of legal paid events.
SOURCE: simplest canonical shallow (six archived samples) 1,230,051 bytes vs exact D1 1,204,373, retains 94.66% of D1 uncompressed gain. Full-panel canonical selective NOT RUN. On archive-only evidence canonical shallow is the simplest tested patch exceeding aggregate 90%; selective saves more with seven field names, for ordinary transportation gzip needs no schema.
SOURCE: simplest canonical selective (six archived samples) 1,151,554 bytes vs exact D1 1,204,373, retains 110.99% of D1 uncompressed gain. Full-panel canonical selective NOT RUN. On archive-only evidence canonical shallow is the simplest tested patch exceeding aggregate 90%; selective saves more with seven field names, for ordinary transportation gzip needs no schema.
SOURCE: additional 500 damage cases on real five-line prefixes of the six shelf runs (separately frozen), all detected; 0 byte-identical/no-change.
- changed, DIGEST: 79
- changed, PARSE_OR_SEQUENCE: 46
- cut, COUNT: 63
- cut, FRAME: 62
- foreign, DIGEST: 86
- foreign, PARSE_OR_SEQUENCE: 39
- swap, PARSE_OR_SEQUENCE: 125
SOURCE: independent reader exact five actual and five synthetic frames; INDEPENDENT-REVIEW.md gives precise sample/reader hashes. No self-review or semantic validation claimed.
