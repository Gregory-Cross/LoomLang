# Reproduction in fresh scratch

**SOURCE.** The public repository and exact Git commit fetched here were
`Gregory-Cross/LoomLang` and `928720a550f0a51cc93b88a417163b16562f5a94`.
Commands below use a new empty scratch folder, with this delivery's files under
`delivery/`. The read-only blob checkout bypasses text filters; no repository
program or referenced capture is opened or executed.

```sh
set -euo pipefail
date -u +%Y-%m-%dT%H:%M:%SZ
git --version
python --version
mkdir -p src inputs delivery
git init -q src
GIT_TERMINAL_PROMPT=0 git -C src -c credential.helper= fetch --no-tags --depth=1 --filter=blob:none https://github.com/Gregory-Cross/LoomLang 928720a550f0a51cc93b88a417163b16562f5a94
test "$(git -C src rev-parse FETCH_HEAD)" = 928720a550f0a51cc93b88a417163b16562f5a94
for path in 'compiler/m2/OPEN-ITEM.md' 'compiler/m2/frozen/A1/addenda/SJ/KEYS.json' 'compiler/m2/frozen/A1/addenda/SJ/CONTROLS.json' 'compiler/m2/frozen/A1/addenda/SJ/RECEIPTS.json' 'compiler/m2/frozen/A1/addenda/SJ/EDGES.json' 'compiler/m2/frozen/A1/addenda/SJ/CHECKS.json' 'compiler/m2/frozen/A1/addenda/SJ/starts/SJ1.json' 'compiler/m2/frozen/A1/addenda/SJ/starts/SJ2.json' 'compiler/m2/frozen/A1/addenda/SJ/starts/SJ3.json' 'compiler/m2/frozen/A1/addenda/SJ/starts/SJ4.json'; do
  mkdir -p "inputs/${path%/*}"
  GIT_TERMINAL_PROMPT=0 git -C src -c credential.helper= show "928720a550f0a51cc93b88a417163b16562f5a94:$path" > "inputs/$path"
  sha256sum "inputs/$path"
done
```

**SOURCE.** The actual bounded check commands (logs `CHECK.log`,
`PROJECTION.log`) were:

```sh
( ulimit -v 1048576; timeout 30s python -I -B delivery/check_sj_join.py inputs delivery/INPUT_BINDINGS.json delivery/FIXTURES.json delivery/SJ-JOIN.json )
( ulimit -v 1048576; timeout 30s python -I -B delivery/audit_projection.py inputs delivery/SJ-JOIN.json )
```

**INFERENCE.** The second command recomputes the advertised metadata
projection directly from the pinned sources without importing the checker.
It is an author cross-check, not the independent review or a second evidence
purchase. Acquisition began at the UTC date printed by the fetch command
(2026-12-21T15:38:49Z). Versions and clocked test bounds are in CHECK.log.
