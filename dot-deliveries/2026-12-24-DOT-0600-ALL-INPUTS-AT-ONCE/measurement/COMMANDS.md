Run on Linux by Dot. Exact card base input bytes and explicit final-series patch SHA/length were checked (INPUT-CHECK.log); 721 explicit entries. Parent handles expanded 0585/0596 manifests. Copy only reference/ocaml/src to fresh scratch, then apply last-lines-four/series/1-evaluator.patch scoped with git apply --include='reference/ocaml/src/**' (no commit/branch). Compare all 22 resulting files byte-for-byte against earlier cached regular OCaml 4.14.1 + Zarith evaluator source (E4, prior actual Linux build); SOURCE-MATCH.log. Same cached binary SHA 72af4fbb6f2ed4f521e5a60a287808e2afaed76c025f78dae0e595f4613c1bd8. Not a fresh build, installed run, compiler run, or E3/E4 qualification.

python -B make_program.py program.json
python -B networks.py > NETWORKS.jsonl
python -B primitive_price.py > PRIMITIVE-TARIFF.tsv
python -B measure-r0.py EVALUATOR SHARED_LOCK n4-full n4-drop
python -B measure-r0.py EVALUATOR SHARED_LOCK n5-full n5-drop ... n16-full n16-drop
python -B faults.py EVALUATOR SHARED_LOCK
python -B measure.py EVALUATOR SHARED_LOCK affected IDs (see replay)
Each native start individually under 4GiB virtual memory and shared exclusive lock, 60s timeout +2s kill; parser retains only one ≤8MiB line at a time, cap2GiB stream. Record bytes hashed unmodified, no raw records saved. Native wall seconds excludes lock acquisition; including_lock includes waiting. Exit0 and public projection necessary but accounting/debit prefix match also checked; independent exhaustive binary oracle checks all expected classifications and each witness. Timeouts are incomplete, not valid no.
