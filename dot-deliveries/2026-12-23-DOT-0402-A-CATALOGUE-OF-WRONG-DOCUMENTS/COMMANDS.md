# Replay instructions
From card folder with exact inputs staged under inputs/ as bound:
1. python -B delivery/stage.py (create prepare/staged/ first); verifies 18 source and staged locks, no Windows launcher.
2. timeout 180 bash delivery/build.sh <existing-OCaml4.14.1-prefix> <shared-build-lock>. Uses flock and 1GiB; one native build.
3. (ulimit -v 1048576; python -B delivery/runner-final.py build/evaluator <shared-build-lock> <fresh-output> --mode controls), then catalogue, extra. For mutation, --start 0 --limit 500 and subsequent offsets 500,1000,1500,2000,2500,3000. Every output path fresh. Runner holds shared lock for one batch; process cap/child timeout/output limit independently enforced. No compiler output.
4. python -B delivery/unpack.py <fresh-folder>; verifies exact archived logs. python -B delivery/classify.py <restored-logs-folder> <fresh-tsv> reproduces mutation groups. Good candidate expectations in the final file retain observed two initial counter-controls, and the original unmodified freeze is also present.
5. Original plan was frozen, before any named control test, in FREEZE and CATALOGUE-FREEZE. Extra transport and independent-reader tests frozen in SUPPLEMENT-FREEZE; final replay frozen separately. Original runner reads original catalogue; extra uses the final runner. Input SHA checks applied to each of 396 staged file paths in INPUT_BINDINGS.json.
No Windows, no private paths, no source modifications other than own Linux compatibility module. Source lock transformation only using the bound staging function. Avoid double-locking the same slot.
