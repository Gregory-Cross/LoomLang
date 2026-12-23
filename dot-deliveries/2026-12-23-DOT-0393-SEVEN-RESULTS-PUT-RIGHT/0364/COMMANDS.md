- Inputs: parent card intake materialized files at named commits; I read
  manifest rows for 0364 only, verified the 25 byte lengths and SHA-256
  digests before reading and retained that manifest subset in BOUND-0364.json.
- patch NEIGHBOURS-LONG.md < history/0364-corrections.patch applied to
  a copy of the archived original page, log patch.log. Copy peer short
  text as NEIGHBOURS.md, then tighten wording and annotate source scope.
- Public web opens of arXiv metadata, PDF and versioned PDF
  https://arxiv.org/pdf/1611.00692v1; read §2, Theorem 2 and §§7–8
  in parsed full-report text. DOI https://doi.org/10.1145/3428272 failed;
  opened project full PDF https://cakeml.org/oopsla20.pdf, read §§1,3,6,7.1.
  Date UTC 2026-12-23. No downloads installed or external executable run.
- Frozen expectations and SHA-256 of test inputs before sequential run:
  ulimit -v 1048576; timeout 12 python -B check-editorial.py > EDITORIAL-CHECK.log 2>&1.
  Exit status separately stored in EDITORIAL-CHECK.exit.
  sha256sum -c freeze.sha256 succeeds following run.
- The historical original checks and earlier peer execution remain labeled
  in history/. No claim to have rerun the peer script, which is absent.
