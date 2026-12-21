# Commands and limits

The public clone used `git clone --no-checkout --no-tags --depth=1 https://github.com/Gregory-Cross/LoomLang.git <public-clone>`; the clone contained the named pin. No checkout was made. In the work log the clone is the sibling directory `../public`. To reproduce, set `clone` to a fresh public clone containing the pin. Commands start in the delivery directory.

### Public source check and reading

```sh
set -euo pipefail
export LC_ALL=C TZ=UTC
ulimit -v 1048576
clone=../public
pin=928720a550f0a51cc93b88a417163b16562f5a94
test "$(git -C "$clone" rev-parse "$pin^{commit}")" = "$pin"
while read -r want path; do
  actual=$(git -C "$clone" cat-file blob "$pin:$path" | sha256sum)
  actual=${actual%% *}
  test "$want" = "$actual"
  printf 'PASS %s  %s\n' "$actual" "$path"
done <<'EXPECTED'
5f327b6146edfadadd34c789c95bf825ecbb4b42069cae1dd96838414a32172c compiler/METER.md
8f0f8152ff60fa9b8124b203381f40c9ba6dd44201cf6ec3c1b4f513d01dc3a1 compiler/src/meter.ml
a8877ea3bd777a87c71eff3bf7437310e2905a39c26b878c86a053b0fd923a7d compiler/src/meter.mli
685dfffc3599b85216310bd3e788ad281509c70a5335b175632d48b2f7c6a092 compiler/src/meter_probe.ml
EXPECTED
for f in compiler/METER.md compiler/src/meter.ml compiler/src/meter.mli compiler/src/meter_probe.ml; do
  printf '\n-- %s --\n' "$f"
  git -C "$clone" cat-file blob "$pin:$f" | nl -ba
done
```

`INPUT-CHECK.log` includes the traced digest commands, UTC from `date -u +start=%Y-%m-%dT%H:%M:%SZ` / `+end=%Y-%m-%dT%H:%M:%SZ`, `git --version`, `python3 -B --version` and first line of `sha256sum --version`. Only the four validated blobs were read for technical evidence.

### Freeze then run the desk check

```sh
date -u +recorded=%Y-%m-%dT%H:%M:%SZ
sha256sum FIXTURES.json PREDICTIONS.md
(
  ulimit -v 1048576
  date -u +started=%Y-%m-%dT%H:%M:%SZ
  python3 -B --version
  sha256sum check_nested.py FIXTURES.json PREDICTIONS.md
  LC_ALL=C TZ=UTC python3 -B -I check_nested.py > RESULTS.json
  rc=$?
  printf 'exit=%s\n' "$rc"
  date -u +finished=%Y-%m-%dT%H:%M:%SZ
  if [ "$rc" = 0 ]; then sha256sum RESULTS.json; fi
  exit "$rc"
)
```

`RUN.log` captures the first actual run (exit zero). For reviewer replay, direct stdout to a distinct scratch path if preserving the sealed file. The checker verifies the address-space ceiling itself; it reads at most 4,097 bytes to enforce the 4,096-byte fixture limit, checks four fixed cases and three fixed mutation modes serially, and stops with `CAPPED` before recording a 17th observation on a trace. There are no external packages, background jobs, runtime imports from the public sources, or native builds.
