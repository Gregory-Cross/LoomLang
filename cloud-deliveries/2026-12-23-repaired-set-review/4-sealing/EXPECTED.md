# What I expect, written from the README alone (2026-12-23T10:04:28Z), before opening seal.py or sentences.py

All of this is INFERENCE from the section "When the page or the names change".

1. seal.py "why" writes set.json (counts, digests) and then the digest of set.json into run.py. Two files, so an interruption between them should leave a set that run.py calls DAMAGED.
2. "It judges nothing else": every wrong answer whose digests are corrected in expected.jsonl and the records will be sealed. I expect seal.py to check only the sentences.
3. A wrong record in the .gz with the old digest in expected.jsonl: seal.py will not notice; run.py perhaps at check or at the evaluator run.
4. sentences.py finds new and changed sentences, by text. I expect it to miss order, repeated sentences, a move inside one section, white space and link targets; perhaps table cells and code blocks.
5. sentences.jsonl: any reason word of WHY is accepted for any sentence; any existing document name is accepted for any sentence.
6. The README names no tool for step 2: nothing says how to make a record, its digests, or a row of expected.jsonl. I expect to get stuck there first.
7. It doesn't say that the descriptor binds the page or the page the descriptor, nor that the evaluator may hold the descriptor's digest, nor that every document may hold the digest of the edition (then all documents, start names and records change with the page).
8. seal.py prints the new digest and the why, not a list of what changed.
9. Sealing changes run.py, so an unrelated edit in run.py is sealed with it, silently.
10. For the naming rule: step 1 asks for a document for each new sentence; I expect about 5 to 15 sentences to change, and no expected record under "decided".
