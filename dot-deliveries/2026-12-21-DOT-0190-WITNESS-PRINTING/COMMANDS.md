# Reproduction commands

SOURCE · The 15 files listed in INPUT_BINDINGS.json were independently SHA-256-checked read-only against the pinned local Git blobs, then acquired one by one as blobs from a shallow bare fetch of LoomLang commit 53a9b44df5b2767e4c11f24c69d101d41089c653 in cloud scratch. No repository code or unlisted file was opened for technical work. All 15 acquired files passed SHA-256 checks before use.

Cloud commands (Git 2.56.1, Python 3.12.16). Locally stage the verified source files in inputs/ and this delivery in delivery/. Set one serial child memory bound; no native tooling.

```sh
git init --bare source.git
GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_SYSTEM=/dev/null GIT_TERMINAL_PROMPT=0 \
  git --git-dir=source.git -c credential.helper= -c core.hooksPath=/dev/null fetch \
  --depth=1 --no-tags https://github.com/Gregory-Cross/LoomLang.git 53a9b44df5b2767e4c11f24c69d101d41089c653
# For each bound path, create the corresponding inputs/ parent, acquire the exact blob, and verify its expected hash:
git --git-dir=source.git cat-file blob "53a9b44df5b2767e4c11f24c69d101d41089c653:$path" > "inputs/$path"
printf '%s  %s\n' "$expected_sha256" "inputs/$path" | sha256sum -c
(ulimit -v 1048576; python -B delivery/inventory.py inputs)
(ulimit -v 1048576; python -B delivery/check_offers.py)
```

The proposed-offers files are already staged and sealed in the packet. To regenerate your own copies, copy supplement.py into your own scratch and run it there with the same memory ceiling. Do not overwrite the originals as a reproduction step. PROPOSED-PREDICTIONS.json is the restricted logical check on those exact documents. Compiler, installed image, current release captures, unbound REF byte cases and actual transport fault injection: NOT RUN.

Frozen author deck and independent replay, each check serial:

```sh
cd delivery
sha256sum -c FREEZE.sha256
(ulimit -v 1048576; python -B freeze.py ../inputs --verify)
(ulimit -v 1048576; python -B study.py ../inputs)
(ulimit -v 1048576; python -B cross_hand.py)
```

The freeze was recorded before any mutant run. Study output is deterministic and rewrites its two result files, so replay a copy if preserving a sealed delivery. No actual native printer was built or invoked. The model bounds observation paths at 8,192, depth at 64 and stream accumulation at 300,000 bytes; these are desk-model bounds, not Loom bounds.
