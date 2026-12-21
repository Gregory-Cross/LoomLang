# SEALED: 0099 public F6 locations, author evidence only

SOURCE. Cloud work began at 2026-12-21T15:39:20Z (the checkout command clock); packaging time 2026-12-21T15:43:28Z. No local files were written, no other lane was contacted, no external review was claimed, and no repository source was changed or executed.

INFERENCE. Report, ten keyed translations, predeclared byte controls and exact observed outcomes are complete. Historical streams, private names, compiled replay and open-item closure remain outside this packet. The coordinating Dot independently reselected the same ten positions and neighbours from the pinned public table and checked the scoped difference/detector predicates, including A7 context limits and A8 exact prefix and truncation. That is a within-Dot cross-check, not an independent review for integration.

Highest-reasoning helper: the Dot's private Max-effort author helper handled selection extraction, source comparison, the detector model and controlled synthetic run. The coordinating Dot cross-checked the source and handles verification and delivery. No Codex or ChatGPT Work task was started or managed.

Lessons: A display phase is not an identity. Full target-record equality, equality of a tested set of fields, and exact deletion of a suffix are different checks.

New ideas: Carry the full row key with every crosswalk entry; then challenge a reviewer map with swapped A6 fixtures and two A8 healthy streams sharing the exact prefix but differing in the omitted reader.

PROPOSED. Independent review can recompute selected rows and fixture digests from the public table, hand-derive the source predicates, and test AG03/AW14 selection and a same-prefix A8 alternate last reader without running the author scripts. Routing and independence remain with the coordinator.

## Reproduction and limits

SOURCE. Git 2.56.1 and Python 3.12.16. From clean cloud scratch the public repository was fetched with `GIT_TERMINAL_PROMPT=0 git -c credential.helper= -c core.hooksPath=/dev/null clone --no-checkout --filter=blob:none --single-branch https://github.com/Gregory-Cross/LoomLang.git public`. `git -C public rev-parse --verify '928720a550f0a51cc93b88a417163b16562f5a94^{commit}'` selected the exact commit. Only the four public paths in INPUT_BINDINGS.json were extracted into `inputs/<path>` using `GIT_TERMINAL_PROMPT=0 git -c credential.helper= -C public --no-optional-locks --no-replace-objects cat-file blob 928720a550f0a51cc93b88a417163b16562f5a94:<path>`; `sha256sum -c` verified each named raw blob. No checkout or import was needed. Embedded paths were opaque.

SOURCE. From the delivery directory, run these separately, each under `ulimit -v 1048576` (KiB). The first command needs a fresh output folder; it refuses to replace a frozen pretest file. To replay this packet, run the second and third against the existing sealed fixtures in a writeable copy.

1. `python -B f6.py prepare --inputs ../inputs --output .`
2. `python -B f6.py check --inputs ../inputs --output .`
3. `python -B boundary_audit.py`

SOURCE. prepare.log, check.log and boundary.log give the actual commands, clocks and outcomes. The runner uses standard-library Python, no external packages or compiled code; a 1 MiB read cap, 16 KiB synthetic byte stream cap, eight lines per stream and 50-fixture cap. The check is serial. Row digests use raw bytes. New files are UTF-8 without BOM.
