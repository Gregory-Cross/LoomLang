# 0225 · frozen property census
Author desk evidence only. No source compiler or prior author model runs. Input inventory verified first (INPUT-RECHECK.log).
SOURCE: E3-a–e and PROGRAM-INPUT.md document section; E3-b price table and arithmetic; E3-c origins, analysis, matching, tail; E3-d document/admission order/B14; E3-e projection. 
80 base starts (not a random corpus). IDs 001–020 are frozen in the table; 021–080 are the Cartesian product below in row-major order. Each base is a separate ordinary program purchase, using sufficient grant equal to the sum of paid quotes through return or unmatched failure. W-only reduces sufficient W by one with C unchanged; reaches and refuses the final paid quote. C-only reduces sufficient C by one while W unchanged; reaches and refuses the last positive-C quote; impossible when sufficient C=0. These choices do not tune based on disagreement. W-only and C-only refer to deficient axis, not absent grant member. Every document uses both grant keys. Ordinary projection only, selection valid but not bought. Non-returning matched infinite recursion excluded.
|ID|Property|Source|
|---|---|---|
|001|parameter local read|ENTRY LOCAL|
|002|literal 9|LITERAL|
|003|empty tuple constant hit|TUPLE STORE-IDENTITY|
|004|case payload natural 3|CASE|
|005|same written primitive child twice, add(3,3)|ARGS ADD|
|006|same written primitive child twice, sub(3,3)|SUB|
|007|same written primitive child twice, compare(3,3)|COMPARE|
|008|get seeded tuple (3,9), index 0|GET|
|009|length seeded pair|LENGTH|
|010|let initializer then body local|LET LOCAL|
|011|unary ordinary call|CALL|
|012|ordered heads, earlier variable wins|MATCH|
|013|two separate reads same reference, heads match whole vector; first mismatch|MATCH ARGS|
|014|nested constructor head and payload binding|MATCH|
|015|head after all-variable head never reached; still admitted|MATCH E3-d|
|016|unmatched call in first tuple field; second field suppressed|UNMATCHED TUPLE|
|017|same choice unmapped ordinal uses else|ANALYSIS|
|018|outside choice ignores else, returns structural none|ANALYSIS|
|019|self-call from chosen branch, single paid replacement|CALL ANALYSIS|
|020|two formed equal content tuple, separate charges, one identity|STORE-IDENTITY|
Inner rows (in order): local(3); literal(2^65+3); tuple(local 3,literal 9); case(box.1,local 3); add(3,9); sub(3,9); compare(3,9); get(seedpair,idx0); length(seedpair); call(identity,local 3).
Outer columns (in order): singleton tuple; case(box.1,inner); let bind inner then local; call(identity,inner); add(inner,3); analysis(inner,box,arm1 payload local,else literal9). IDs 021+6*r+c. Inner/outer tree positions fresh except 005–007. Structural none permitted as E3-c says, never direct live primitive-analysis (B14).
Frozen comparison: independent normalized models, full listed event amounts, origin/name, visits/activation, structural choices, terminal failure/return/axis, balances; no byte-equivalence claim because descriptor contents and reference record grammar/captures not sealed. Hand ten first. Model A's sufficient outputs determine exact grants, final documents+expected A outputs frozen before B run. Log all disagreements unchanged; no repair after reveal except distinctly marked correction.
Refused controls predetermined: absent W; absent C; absent offered mapping; built-in redeclaration; undeclared formation; out-of-range formation; duplicate branch number with else; incomplete branch coverage; empty rules; bad head arity. All single grounds under E3-d (ordinary). No malicious malformed or physical fault inputs.
