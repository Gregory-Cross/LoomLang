# Logical measurement tables

All values below are new author desk results. At step i a paid event has just been accounted, or administrative holds between that event and the next are in progress. Peaks are separate maxima, not one simultaneous point.

|t|arm|paid|W|C|frames|blocks|logical cells|all refs|max refs on one block|
|--:|---|--:|--:|--:|--:|---|---|---|---|
|4|fold|2,365|6,430|743|5|129 @ 2,302 (rank)|296 @ 2,302 (rank)|192 @ 2,199 (rank)|28 @ 1,474 (pairs)|
|4|eight|2,302|6,333|728|5|129 @ 2,261 (rank)|294 @ 2,205 (rank)|188 @ 2,162 (rank)|28 @ 1,474 (pairs)|
|6|fold|36,192|74,186|8,688|5|1,120 @ 27,374 (rank)|2,803 @ 27,374 (rank)|1,703 @ 27,373 (rank)|233 @ 33,719 (rank)|
|6|eight|30,452|65,030|7,008|5|1,100 @ 26,562 (rank)|2,747 @ 26,562 (rank)|1,687 @ 24,355 (rank)|233 @ 27,964 (rank)|
|8|fold|2,161,985|3,697,635|500,145|5|41,963 @ 1,372,149 (rank)|105,343 @ 1,372,149 (rank)|63,395 @ 1,372,148 (rank)|14,357 @ 1,987,873 (rank)|
|8|eight|1,554,338|2,720,152|315,525|16|41,763 @ 1,058,287 (rank)|104,845 @ 1,058,294 (rank)|63,247 @ 1,058,094 (rank)|14,357 @ 1,380,061 (rank)|

## Phase totals (paid / W / C)

|t|arm|outer|pairs|clock|matrix|rank|
|--:|---|---:|---:|---:|---:|---:|
|4|fold|42 / 110 / 25|1,521 / 4,989 / 553|14 / 103 / 9|494 / 718 / 69|294 / 510 / 87|
|4|eight|42 / 110 / 25|1,521 / 4,989 / 553|14 / 103 / 9|494 / 718 / 69|231 / 413 / 72|
|6|fold|42 / 110 / 25|8,595 / 29,563 / 2,903|24 / 182 / 16|12,272 / 18,272 / 1,245|15,259 / 26,059 / 4,499|
|6|eight|42 / 110 / 25|8,595 / 29,563 / 2,903|24 / 182 / 16|12,272 / 18,272 / 1,245|9,519 / 16,903 / 2,819|
|8|fold|42 / 124 / 25|62,724 / 221,122 / 20,567|34 / 260 / 24|675,992 / 1,020,812 / 55,965|1,423,193 / 2,455,317 / 423,564|
|8|eight|42 / 124 / 25|62,724 / 221,122 / 20,567|34 / 260 / 24|675,992 / 1,020,812 / 55,965|815,546 / 1,477,834 / 238,944|

## t=8 compact surrogate rows, not the E3 wire format

Surrogate format is ASCII kind|definition|site|paid-prefix|cumulative-W|cumulative-C|local-W|local-C followed by LF, with decimal naturals. It counts one paid line per event plus analysis-enter, analysis-select and let-extension. The actual record has considerably more fields (E3 49–55, 65–71; a1_records.c 138–239, 550ff). Start/outcome/projection and exact private access/record evidence are omitted. This is an explicit subset, not a lower bound on all possible encodings.

|kind|fold rows|fold bytes|fold max line|eight rows|eight bytes|eight max line|
|---|--:|--:|--:|--:|--:|--:|
|entry|1|27|27|1|27|27|
|analysis-enter|295,538|15,968,453|58|258,222|13,853,264|58|
|local|1,135,683|50,359,147|49|819,971|35,544,730|49|
|literal|318,924|15,259,756|51|244,778|11,606,046|51|
|compare|4,635|194,108|47|4,635|194,108|47|
|analysis-select|295,538|16,264,001|59|258,222|14,111,496|59|
|tuple|98,487|4,543,514|49|61,563|2,807,946|49|
|case|98,413|4,439,623|48|61,489|2,740,977|48|
|let-extension|64,290|3,346,425|57|59,845|3,094,380|57|
|call|133,478|5,835,633|48|63,683|2,642,684|48|
|add|19|784|48|19|782|48|
|get|372,345|16,090,409|47|298,199|12,733,286|47|

**fold total:** 2,817,351 lines, 132,301,880 bytes, maximum line 59 bytes.

**eight total:** 2,130,627 lines, 99,329,726 bytes, maximum line 59 bytes.

## Recorded milestones at t=8

Each milestone is after a function return before its argument owners are discharged, with cumulative price and derived balance under the emitted exact total grant. A matrix row is the just-returned row, in the construction order (both final table axes reverse emission order). Digests are SHA-256 over UTF-8 compact JSON without a final newline; row = list of 0/1, pair list = numeric mates lists; matrix = rows in final order; rank = natural. Clock digest summarizes its expected length, not a separately decoded clock. Short form shown first 16 hex digits; full digest in COUNTS.

### fold

|boundary|paid step|spent W,C|available W,C|digest prefix|
|---|--:|---|---|---|
|pairings-return|62,742|221,214, 20,580|3,476,421, 479,565|d4c8b06a2bbe35ff|
|clock-return|62,781|221,481, 20,607|3,476,154, 479,538|4b227777d4dd1fc6|
|matrix-row-1|69,215|231,143, 21,138|3,466,492, 479,007|66d3271d3e266148|
|matrix-row-6|101,405|279,678, 23,803|3,417,957, 476,342|cfeec9783ff41b78|
|matrix-row-11|133,595|328,213, 26,468|3,369,422, 473,677|9b920afb771ce27e|
|matrix-row-16|165,785|376,853, 29,133|3,320,782, 471,012|cab4231a815efa8d|
|matrix-row-21|197,975|425,388, 31,798|3,272,247, 468,347|21e9d23a8da30ba3|
|matrix-row-26|230,165|473,923, 34,463|3,223,712, 465,682|c6cb613dffc5449b|
|matrix-row-31|262,355|522,563, 37,128|3,175,072, 463,017|96eaa2c1c1132039|
|matrix-row-36|294,545|571,098, 39,793|3,126,537, 460,352|8818b87cbb5f35a2|
|matrix-row-41|326,735|619,633, 42,458|3,078,002, 457,687|6bee3e214613adaf|
|matrix-row-46|358,925|668,273, 45,123|3,029,362, 455,022|fae47f59236e4c98|
|matrix-row-51|391,115|716,843, 47,788|2,980,792, 452,357|eedb8b8c6ff44b34|
|matrix-row-56|423,305|765,448, 50,453|2,932,187, 449,692|06c0d583a3c1a045|
|matrix-row-61|455,495|814,088, 53,118|2,883,547, 447,027|2d66005dadf537fa|
|matrix-row-66|487,685|862,658, 55,783|2,834,977, 444,362|8cb4a73c298ec382|
|matrix-row-71|519,875|911,263, 58,448|2,786,372, 441,697|20a4d4d7d2e01e9a|
|matrix-row-76|552,065|959,938, 61,113|2,737,697, 439,032|c5404d1eb673a412|
|matrix-row-81|584,255|1,008,543, 63,778|2,689,092, 436,367|c4d2780c0dbbfcac|
|matrix-row-86|616,445|1,057,183, 66,443|2,640,452, 433,702|2810e1c2407597e4|
|matrix-row-91|648,635|1,105,893, 69,108|2,591,742, 431,037|2093e18f9626feaa|
|matrix-row-96|680,825|1,154,603, 71,773|2,543,032, 428,372|8e262f7cb938b7c9|
|matrix-row-101|713,015|1,203,313, 74,438|2,494,322, 425,707|717371cfe276e94b|
|matrix-row-105|738,767|1,242,281, 76,570|2,455,354, 423,575|aa524ae98aa441de|
|matrix-return|738,783|1,242,305, 76,575|2,455,330, 423,570|3cc280995df22b3b|
|rank-return|2,161,985|3,697,635, 500,145|0, 0|2c624232cdd22177|

### eight

|boundary|paid step|spent W,C|available W,C|digest prefix|
|---|--:|---|---|---|
|pairings-return|62,742|221,214, 20,580|2,498,938, 294,945|d4c8b06a2bbe35ff|
|clock-return|62,781|221,481, 20,607|2,498,671, 294,918|4b227777d4dd1fc6|
|matrix-row-1|69,215|231,143, 21,138|2,489,009, 294,387|66d3271d3e266148|
|matrix-row-6|101,405|279,678, 23,803|2,440,474, 291,722|cfeec9783ff41b78|
|matrix-row-11|133,595|328,213, 26,468|2,391,939, 289,057|9b920afb771ce27e|
|matrix-row-16|165,785|376,853, 29,133|2,343,299, 286,392|cab4231a815efa8d|
|matrix-row-21|197,975|425,388, 31,798|2,294,764, 283,727|21e9d23a8da30ba3|
|matrix-row-26|230,165|473,923, 34,463|2,246,229, 281,062|c6cb613dffc5449b|
|matrix-row-31|262,355|522,563, 37,128|2,197,589, 278,397|96eaa2c1c1132039|
|matrix-row-36|294,545|571,098, 39,793|2,149,054, 275,732|8818b87cbb5f35a2|
|matrix-row-41|326,735|619,633, 42,458|2,100,519, 273,067|6bee3e214613adaf|
|matrix-row-46|358,925|668,273, 45,123|2,051,879, 270,402|fae47f59236e4c98|
|matrix-row-51|391,115|716,843, 47,788|2,003,309, 267,737|eedb8b8c6ff44b34|
|matrix-row-56|423,305|765,448, 50,453|1,954,704, 265,072|06c0d583a3c1a045|
|matrix-row-61|455,495|814,088, 53,118|1,906,064, 262,407|2d66005dadf537fa|
|matrix-row-66|487,685|862,658, 55,783|1,857,494, 259,742|8cb4a73c298ec382|
|matrix-row-71|519,875|911,263, 58,448|1,808,889, 257,077|20a4d4d7d2e01e9a|
|matrix-row-76|552,065|959,938, 61,113|1,760,214, 254,412|c5404d1eb673a412|
|matrix-row-81|584,255|1,008,543, 63,778|1,711,609, 251,747|c4d2780c0dbbfcac|
|matrix-row-86|616,445|1,057,183, 66,443|1,662,969, 249,082|2810e1c2407597e4|
|matrix-row-91|648,635|1,105,893, 69,108|1,614,259, 246,417|2093e18f9626feaa|
|matrix-row-96|680,825|1,154,603, 71,773|1,565,549, 243,752|8e262f7cb938b7c9|
|matrix-row-101|713,015|1,203,313, 74,438|1,516,839, 241,087|717371cfe276e94b|
|matrix-row-105|738,767|1,242,281, 76,570|1,477,871, 238,955|aa524ae98aa441de|
|matrix-return|738,783|1,242,305, 76,575|1,477,847, 238,950|3cc280995df22b3b|
|rank-return|1,554,338|2,720,152, 315,525|0, 0|2c624232cdd22177|
