# Page-only simulated reader A — Pell d=5

Read only START-HERE.md and GALLERY.md to learn the interface. Did not read gallery.py source, author examples or panel, or any other source. I executed the provided CLI as a user. This is a simulated reader, not actual human novice feedback.

**Question and independent reasoning.** The exact file QUESTION.json is a positive fundamental Pell claim with d=5, x=9, y=4; evidence a0=2, period [[2,1,4]]. The hand proof and predicted SHOWN/exit0 were frozen before invoking the tool (FREEZE.md). The enclosing question/evidence object was an inference from the page wording; it was accepted. I didn't know whether “q=1” is the row’s start or post-transition state until checking the explicit d=2 miniature in the page. The d=2 example was sufficient to disambiguate the row order; I did not inspect its fixture. A fully wrapped JSON example on the page itself would make the first attempt easier. The page's use of q for the complete quotient denominator could be introduced more directly (“m, q, a: the three integers of the next complete quotient”). The exact work and construction prices were not derivable from the page and were not part of my frozen prediction.

**Execution.** From q0371/delivery, I ran:
    (ulimit -v 1048576; python -B gallery.py pell ../../q0371-reader-a/QUESTION.json --evaluator <workspace>/workshop-base356/build/evaluator --lock <workspace>/loom-workshop-r5/build.lock --start ../../q0371-reader-a/START.json --record ../../q0371-reader-a/RECORD.jsonl)

The tool reported SHOWN, exact work 6,387, construction 521, 959 paid events, expected pell.0(empty). Exit 0, stderr 0 bytes. This is an actual Linux Dot gallery CLI run on the supplied evaluator, not an installed or accepted version. Parent process was capped at 1 GiB via ulimit; the CLI managed native execution and shared lock with the provided options. I did not inspect its child cap implementation. The measured output file length and SHA-256 agreed with the printed result. No proof of a different question or whole-gallery claim inferred.

**Exact artifact bindings (SHA-256):**
- Executable: c2712bb7b6997cb68345c4a4b0e1208b360543e348b70e640f46e50d9c57ffad (checked, matches page).
- QUESTION.json: eec5fc063394323e612f3b024cca223755c2a4a6d03d65b15f3ee520faa8d53f, 87 bytes.
- Generated START.json: 49b4e5d7356e2286cf798f361c2ca4d3ce68bd8dacd9b75b8942588e306d7de7, 48,498 bytes.
- RECORD.jsonl: 11b07fa15c01382616855e18ab6aff31c105902330b0b0c349ebe13222f2754c, 3,561,953 bytes.
- stdout.txt: 7f21f73f4dad7c9ffafdb347271874ca908717c800577cf496e02913916f0392, 388 bytes.
- stderr.txt: e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855, 0 bytes.

The post-run frozen-hash check was first invoked in the child directory although the manifest names parent-relative files; it reported missing paths, not different hashes. A recheck from the workspace succeeded for both files unchanged. The prediction and question were not edited.
