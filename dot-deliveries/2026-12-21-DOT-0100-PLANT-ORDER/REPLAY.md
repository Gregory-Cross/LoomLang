# Commands and limits

**SOURCE.** Tool versions and exact portable-check invocations are in `RUN.log`. Bash 5.2.37, Git 2.56.1, Python 3.12.16, GNU coreutils 9.7. The first prediction/fixture hash capture precedes episode execution. The two Python checks ran serially with a 1,048,576 KiB virtual-memory limit and a 20-second wall limit each, and `-B` prevented bytecode cache writes. Per file 512 KiB, per AST 40,000 nodes, per literal 64 rows, per tuple 32 items, maximum 120 fixtures. All ran within the limits. No installed-package changes.

**SOURCE.** In separate cloud scratch I ran this public clone command and checked the exact commit:

```bash
pin=928720a550f0a51cc93b88a417163b16562f5a94
export GIT_TERMINAL_PROMPT=0
git -c credential.helper= clone --no-checkout --depth 1 --filter=blob:none --no-tags https://github.com/Gregory-Cross/LoomLang.git public
git -C public --no-replace-objects --no-lazy-fetch rev-parse "$pin^{commit}"
```

The pin was already present. With each explicit `p` and expected `sha` listed in `INPUT_BINDINGS.json`, and with the parent directory created in `inputs/` only, I extracted and bound the exact bytes using:

```bash
git -c credential.helper= -C public --no-replace-objects cat-file blob "$pin:$p" > "inputs/$p"
printf '%s  %s\n' "$sha" "inputs/$p" | sha256sum --check -
```

All 15 checks reported OK, no checkout or repository script execution. Extraction started at 2026-12-21T15:40:05Z and finished at 2026-12-21T15:42:17Z.

**PROPOSED replay.** Place the delivered files in a new scratch `delivery/` and the exact permitted inputs in sibling `inputs/`. Run from their parent directory. Reproduce `PLANT-ORDER.json` and `CHECK-RESULTS.json` there only.

```bash
(ulimit -Sv 1048576; timeout 20s python3 -B delivery/plant_order_check.py inputs delivery)
(ulimit -Sv 1048576; timeout 20s python3 -B delivery/crosscheck_text.py)
```

The second command is a separate authored cross-check, not independent review. A draft of that text cross-check initially misread the singleton trailing comma and failed its equality assertion; the final command normalizes the comma before tokenization. This did not change the input blobs, the freeze, the AST checker or the fixture results.

**NOT RUN.** No repository imports, test suites, recorder images, native run, historical captures, or private pin checker.
