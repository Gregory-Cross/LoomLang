# Attacks, written down after reading run.py, seal.py, sentences.py and before opening cases.py
2026-12-23T08:43:29Z

Guess in brackets: caught / passes / crash (exit 1 with a traceback, not a pass).

A. The set on disk (no new seal)
 A1 one byte in expected.jsonl, records-*.gz, compiled.json, sentences.jsonl, set.json, a document [caught]
 A2 a document missing, one too many, a directory or link in documents/ [caught; a link with equal bytes passes, harmless]
 A3 order of rows, counts, endings [caught by digest]; trailing data after the gz [caught by digest]
 A4 linux/*.h changed [passes: bound by nothing]
 A5 run.py's judge() changed; cases.py, seal.py, sentences.py, README.md changed [passes: nothing binds them]
 A6 a file json.py or gzip.py beside run.py takes the place of the library's [passes]
B. Sealing a wrong set
 B1 seal, wrong words with an ending they don't have [seals]
 B2 seal a damaged set: does run.py keep the new seal although load() refuses? [written before checked]
 B3 one record and its digest changed: does seal.py say which file changed? [no: it prints counts only]
 B4 python -O: the assert in seal.py goes away [no harm but silent]
 B5 sentences.jsonl names documents that aren't there [seals]
C. The evaluator
 C1 words on stderr with exit 0 [passes]
 C2 spaces or line ends around the words of a refusal [passes: strip]
 C3 table by digest of the document [passes]; reads the set's own records on disk [passes]
 C4 a script whose digest is bound calls another program [passes]
 C5 the program is replaced after its digest was taken [passes]
 C6 environment: LD_PRELOAD, OCAMLRUNPARAM reach the program [passes]
 C7 slow answer under 20 s [passes, no fault]; over [caught]
 C8 reads only a part of its input [passes if the part suffices]
 C9 answers right only the first time, or only in this order [passes]
 C10 both observers fail alike [caught: stored records]
 C11 one more LF, no last LF, CRLF in the record [caught]
 C12 exit 2 with records; exit 0 with none; exit 1 with the right words [caught]
D. Compiled
 D1 unchecked-hash .pyc in development/__pycache__ [passes: .pyc is outside digest()]
 D2 m2/NAME.py directly in compiler/m2, imported by the tree [passes: outside digest()]
 D3 a linked directory development/a1_emit -> elsewhere, a package that goes before a1_emit.py [passes: rglob doesn't enter links]
 D4 other files the build opens and digest() doesn't cover [to trace]
 D5 the tree calls sys.exit(0) when imported, or in prepare() [exit 0 without PASS]
 D6 the tree changes run.py's functions in memory [passes; its digest is bound]
 D7 "frames": a listed document stops for its stack at the first event, or with another exit code, or with other lines after HostStop [exit 3, unnamed]
 D8 stderr with exit 0 [exit 3, unnamed]
 D9 another gcc on PATH, C_INCLUDE_PATH [unnamed]
 D10 pinned words that differ from the evaluator's: does the run say so? [no]
 D11 "rules not supported" raised for a document that isn't listed [caught]
 D12 a change in the tree between digest and build [unnamed]
 D13 a program that never closes its ready pipe [hangs]
E. The call
 E1 names twice, unknown, empty [caught]  E2 digest "", capital letters [caught]  E3 python -O run.py [no asserts]
 E4 PASS under `today` looks like PASS under `decided`; the last lines name neither the seal nor the program [a stale PASS can't be told]
F. Page and descriptor
 F1 EDITION.md changed by one sentence [run.py: no; sentences.py: yes if somebody runs it]
 F2 a heading, a head row, a link's target, order, a sentence moved to another section, a sentence deleted, an empty page [sentences.py exit 0]
 F3 descriptor.json by one byte [run.py evaluator: no; compiled: the tree's digest only]
G. What no runner prevents: a table of all answers in a bound program; somebody who seals again and changes the digest everywhere.
