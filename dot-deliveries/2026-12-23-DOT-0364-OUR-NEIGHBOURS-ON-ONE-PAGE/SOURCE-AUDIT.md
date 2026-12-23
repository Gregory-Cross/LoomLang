# Separate source audit, 2026-12-23 UTC

The parent Dot, which did not author the page, independently opened all nine outside linked sources and read their relevant passages, checked against the revised 66-line page (SHA 2bda559204315154f944550b456dd46b0af038c571bb4d653c8ff766494a208b). Source opening and wording audit were separate from the two page-only simulated readers. Parent's actual audit outcomes, summarized without claiming formal independent proof:

- Lean https://lean-lang.org/doc/reference/latest/External-Kernels/ lines98–123: small proof checker, independently implemented kernels (ports caveat) and same NDJSON terms. Supported.
- LRAT https://www.cs.cmu.edu/~mheule/publications/lrat.pdf abstract lines9–17 and intro21–24: hints and certified checkers, unsatisfiability. Supported.
- Wasmtime https://docs.wasmtime.dev/api/wasmtime/struct.Config.html lines296–314: fuel stop/periodic yield, trap accounting imprecision, configurable cost; supplemental Store API lines463–470 exact. Supported.
- EELS https://github.com/ethereum/execution-specs README lines213–215: executable Python reference and generated fixtures to validate clients. Supported.
- EIP3155 https://eips.ethereum.org/EIPS/eip-3155 lines9–13 review, 61–93 gas/optional/SHOULD order, 111–131 optional trace/compatibility. Supported, not mandatory consensus or same-byte trace.
- RAML https://www.cs.cmu.edu/~janh/assets/pdf/HoffmannAH12a.pdf p5 lines169–194: configurable metrics, measured counters, symbolic bound vs failure. Supported.
- JCS https://www.rfc-editor.org/rfc/rfc8785.html §§3.1,3.2.1–3.2.3: binary64/string recommendation, UTF16 key sort. Supported.
- CakeML https://cakeml.org/ lines5–9: verified functional compiler, official non-www accessible. Supported.
- CakeML author paper https://cakeml.org/jfp19.pdf §2.3 lines419–437 and Fig7/10 lines1566–1605,1664–1678: successful compiler under configurations and installed machine assumptions; permits Resource_limit_hit after matching source I/O prefix. Supported within scope, one terminology correction: I/O prefix, not generic output alone. Final page applied requested wording "earlier resource-limit stop (such as out-of-memory) after a matching I/O prefix". Same nine opened source links and claim scope; no broad physical/failure guarantee.

Parent additionally checked exact E3 width formula and W32/C3 vs W31/C3 hand illustration, no new run. Reproducible Builds definition (proposal only) independently opened lines3–15. No novelty or unsupported comparisons found. Independent audit is of the peer-authored literature descriptions and source statements by a separate contributor to this card, not review of Dot's old 0349 work.
