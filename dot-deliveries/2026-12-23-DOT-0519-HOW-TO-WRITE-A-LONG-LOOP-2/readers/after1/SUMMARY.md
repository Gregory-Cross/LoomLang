# Revised pages novice exercise 1

Read only the six page-after files assigned. Invariant: s is the largest of zero and all entries before i; for non-negative inputs this is the largest seen so far once i>0. Initial s=0; empty case returns 0 by choice. Stop when i=n, otherwise let-bind t[i], select the greater of it and s using order.2 and increment i. This uses a choice as a call argument and fresh sites for repeated local reads.

First draft frozen before running:
SHA256 4ac271c2e2611364b40c0d8ca70e8aa12f0942f2b98d54a9a6ea7f9a3a7ccdc9

Attempt 1: legal completed result 9 (expected 9); exit 0, empty stderr, one final public projection, 119 LF lines, 256875 bytes, last committed pair [548,36], record SHA256 5f4fb27e85d612bf51cc5abc09ca3ac198c11066268ac00b30f41f328eed1290. Executed on Dot Linux with 45s timeout and 4 GiB address space under shared build lock. No refusals, wrong answers or subsequent attempts. Raw record retained privately.
