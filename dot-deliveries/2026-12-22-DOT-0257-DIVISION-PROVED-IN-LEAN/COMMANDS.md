# Commands
- UTC start and finish from date command; inspect only five bound public files under inputs. Python independently SHA-256 verifies all.
- First proof-text freeze by sha256sum Division.lean desk.py FREEZE.md > PRE-RUN.sha256. Prior hash set retained as PRIOR-PRE-RUN.sha256; proof wording/scaffolding refined, desk code/panel unchanged.
- Final replay: sha256sum Division.lean desk.py FREEZE.md > PRE-RUN.sha256; flock shared queue-check.lock bash -c 'ulimit -v 1048576; python -B desk.py' > LOG.txt; sha256sum -c PRE-RUN.sha256 > HASH-CHECK.txt.
- grep literal Nat names and theorem declaration line locations into CORE-FACTS.txt and THEOREMS.txt; Python version in LOG.txt. No Lean invocation, version/build/parse/elaboration NOT RUN by card. No native runtime, repo imports, real evaluator, source edit or solver.
