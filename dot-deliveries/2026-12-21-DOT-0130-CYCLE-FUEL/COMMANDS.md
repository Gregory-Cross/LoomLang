# Commands and limits

Public input extraction ran from a fresh cloud clone, with no checkout and no execution of Loom sources. In its parent directory (not this delivery folder), the commands were:

```bash
export GIT_TERMINAL_PROMPT=0 GIT_CONFIG_NOSYSTEM=1 GIT_CONFIG_GLOBAL=/dev/null
git -c core.hooksPath=/dev/null clone --no-checkout --filter=blob:none --no-tags https://github.com/Gregory-Cross/LoomLang.git public
pin=928720a550f0a51cc93b88a417163b16562f5a94
git -C public rev-parse --verify "$pin^{commit}"
# For each of the six path/SHA-256 rows in INPUT_BINDINGS.json:
git -C public show "$pin:$repo_path" >"public-inputs/$repo_path"
sha256sum "public-inputs/$repo_path"
# Byte recheck, again for each row:
git -C public show "$pin:$path" | sha256sum
cmp "public-inputs/$path" <(git -C public show "$pin:$path")
```

Each pin and digest was explicitly compared with its required value; any mismatch would stop the work. The named paths, verified hashes, tool version and clock are in SOURCE-VERIFY.log. No checkout, import or inspection of other paths was needed.

From this delivery folder, these are the commands used to write the fixed synthetic bytes and generate/recheck the comparisons:

```bash
mkdir fixtures
printf '%s\n' 'def f[x]=f[x]' >fixtures/self.loom
printf '%s\n' 'def f[x]=g[x]' 'def g[y]=f[y]' >fixtures/mutual.loom
od -An -t x1 fixtures/self.loom fixtures/mutual.loom
git --version
python3 --version
sha256sum --version | sed -n '1p'
sha256sum PREDICTIONS.md check_cycles.py fixtures/self.loom fixtures/mutual.loom
(ulimit -v 1048576; python3 -B -I check_cycles.py --write-new)
sha256sum CYCLES.json
(ulimit -v 1048576; python3 -B -I check_cycles.py --verify-existing)
```

The exclusive-create mode only works if CYCLES.json does not exist; use the non-writing verify mode in the sealed delivery. Checks ran one at a time under Python 3.12.16, Git 2.56.1 and GNU sha256sum 9.7. The Bash limit is 1,048,576 KiB; the checker also sets its address-space ceiling at 1,073,741,824 bytes or a lower inherited limit. There are 65 budgets per start, at most 132 attempted event bills and 400 administrative transitions per run; the fixed fixture shape is at most two definitions (28 fixture bytes). CAPPED marks a reached limit without a stop record; NOT RUN marks an unavailable selection. Both counts were zero. UTC times were obtained with `date -u` and written before/after each run in RUN.log; no machine paths or private inputs are required to reproduce it.
