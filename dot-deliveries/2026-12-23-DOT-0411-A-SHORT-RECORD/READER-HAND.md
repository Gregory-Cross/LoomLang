# Independent visitor reading

Scope: I read the supplied SR1 definition and the single head and line. I did not run a decoder or execute the program, inspect the author's code, consult an expected answer, or use other evidence. This is a visitor's manual interpretation of the wire format, not authority about original execution or evaluator correctness.

The line is a compressed ("c") record. Literal bytes and the four same-line backreferences reconstruct the following record (the decoded line ends in LF):

```json
{"batch":"SR1","kind":"public-projection","observer":"ordinary","private_projection_accesses":[{"access":"natural-payload","observer":"ordinary","phase":"Projection","reference":["formed",1]}],"projection":{"later_readable_state":{},"public_actions":[],"result":3},"start":"add"}
```

Manual cross-check of the copies (distance,length; zero-based output offsets before copying):
* (43,10), at 73, copies "projection" from offset 30.
* (81,26), at 121, copies the substring beginning with the closing quote of the kind through the initial "p" of "phase" from offset 40: `","observer":"ordinary","p`.
* (81,9), at 155, copies "rojection" from offset 74, completing "Projection".
* (121,10), at 194, copies "projection" from offset 73.
No head dictionary token is actually referenced by this particular record.

The start in the head describes an addition: entry d with parameter p, local operand d.p, a literal two, and root primitive add with these two operands. The offered admitted input names one (1); the pool includes zero (0), one (1), two (2). The offered work and construction balances are both 100000. The stated schedule is no-external-interruption. This supplies a direct arithmetic interpretation of the returned 3 (1+2), not an independent execution test.

In my words: for start add in batch SR1, the ordinary observer's public projection says that it obtained result 3, with no public actions and an empty later-readable state. The recorded private projection access is a natural-payload read at Projection, by the ordinary observer, referring to formed reference 1. That is not a claim that only one physical access of any kind occurred during execution.

What I can reconstruct: the exact old record fields above and their values, their order, the recorded reference and its role, the output result, the start association, and the supplied start information in the head. The literal and backreference syntax uniquely specifies bytes, and any head token, if present, would specify its exact bytes. I cannot reconstruct exact debits, remaining allowances, the step/visit/formation history, interruption opportunities or any internal events not present in this public record. The grant is not a debit. I cannot conclude from one complete line that the process exited successfully or that no more lines existed, or verify the underlying claim that the read actually occurred. Such conclusions require delivery/exit or independent execution evidence. The wire format does not invent those facts.

Is a viewer needed? For accurate practical human use, yes. A single line is manually decipherable, but raw base64 and distance/length copies obscure even the ordinary result. A viewer can restore the original line or display these fields, without adding claims. No other lines or hidden global decoder state are needed to read this one line; the head alone is sufficient shared context. The original plain JSON is considerably easier to inspect by eye.
