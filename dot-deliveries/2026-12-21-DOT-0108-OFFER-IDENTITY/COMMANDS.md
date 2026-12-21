# Reproduce the bounded checks

From this delivery folder, use a Bash-compatible shell and a fresh no-checkout clone of the public repository. The pinned object, not the checkout or branch head, supplies the input. The timing and exact digest outputs are in `logs/`. Python 3.12.16 and Git 2.56.1 were used.

```sh
git -c protocol.version=2 clone --no-checkout --filter=blob:none --no-tags \
  https://github.com/Gregory-Cross/LoomLang.git ../public-LoomLang
(ulimit -v 1048576; python3 -B verify_public.py ../public-LoomLang)
(ulimit -v 1048576; python3 -B check.py)
```

`verify_public.py` reads only the six specified public blobs, via exact `git rev-parse`, `git cat-file -s` and `git cat-file blob` requests. The first author verification used `git show <pin>:<public-path> | sha256sum` on those same six inputs, compared with the card values. All six identities and byte counts are in `INPUT_BINDINGS.json`. The edition compare uses the raw descriptor digest, the parsed `descriptor_sha256` field, and the digest printed at E1-c. Neither command imports or executes repository code. No input-provided path is opened.

For authors reconstructing rather than checking the oracle, the original baseline copy and tape seal commands were:

```sh
mkdir -p fixtures
git -C ../public-LoomLang show \
  928720a550f0a51cc93b88a417163b16562f5a94:compiler/m2/frozen/A1/batch-A/starts/AG01.json \
  > fixtures/base.json
(ulimit -v 1048576; python3 -B seal_cases.py)
sha256sum PREDICTIONS.md BINDINGS.json seal_cases.py
wc -c expected/subject-base.json expected/offer-base.json expected/offer-linked.json
sha256sum expected/subject-base.json expected/offer-base.json expected/offer-linked.json
```

Do not reseal or rewrite the supplied predictions for a review. The checker only reads; the independent reviewer can work directly from the returned tapes and pinned inputs. The one-off seal command uses literal tapes and exact substitutions rather than calling the checker or canonicalizing output objects.

All Python checks ran serially under `ulimit -v 1048576` (1,073,741,824-byte hard and soft address-space limits), with bytecode caching disabled. The checker can read at most 36 cases and 36 pair comparisons, at most 8192 bytes per source fixture or tape and at most 65,536 bytes for the oracle manifest. The public input verifier permits only six fixed blob reads, at most 262,144 bytes per blob and 30 seconds per Git request. Exceeding a bound is CAPPED; an unavailable input or selection is NOT RUN. Actual case/check counts and maxima are in `logs/04-check.log`. UTC clock entries were taken with `date -u +%Y-%m-%dT%H:%M:%SZ`.
