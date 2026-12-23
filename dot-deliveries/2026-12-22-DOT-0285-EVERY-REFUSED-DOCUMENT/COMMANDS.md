# Reproduction
From isolated delivery scratch with named staged public input catalogue one level up, under one 1 GiB virtual memory cap and serialized checks:
    ulimit -v 1048576
    python -B generate.py
    python -B run.py
    python -B supplement.py
    python -B distances.py
    python -B audit.py

Author runs used an external serialization lock. Original run failed duplicate test-name identity before evaluating any pair; name-only correction recorded in REPORT.md. RUN-FIRST.log path redacted. Source bytes verified before use and again by audit. No compiler import, evaluator, native build, real host faults, oversized documents or private inputs. Expected dataset hashes in EXPECTATIONS.sha256/SUPPLEMENT.sha256, before comparing. Replay does not write to repository.
