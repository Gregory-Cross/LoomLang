# Reproduction (desk only)

The public source inputs are blobs at commit 7bae139e15a710fc57c1136afbb8a795c8b267cc. For each path in INPUT_BINDINGS.json, the acquisition operation is git show <commit>:<path> and SHA-256 on its exact bytes. Acquisition and sealing were performed before the reader received inputs. No working tree was taken as authoritative.

To replay, create a directory Q containing inputs/ with these exact source paths, public-inputs.json copied from INPUT_BINDINGS.json, and delivery/ containing the deliverables. Run one check at a time:

    flock queue-check.lock bash -c 'ulimit -v 1048576; python -B Q/delivery/CHECK.py Q'

Replace Q with the chosen directory. The script verifies source hashes, checks the edition nonempty-line mapping, writes SOURCE-TABLE.md, checks the text's sentence-length units, and verifies profile prerequisite unions and additional-population totals. No native or evaluator work is done.

The frozen reader input's bytes now reside in READER-INPUT.txt. For the freeze, SHA-256 was calculated on that text, the questions and the author key before independent reading. READER-FREEZE.txt records these digests at their original relative names.

The reader receives the text and questions alone, not source files or the answer key. Its answer file was compared manually against the author key without changing its answers.
