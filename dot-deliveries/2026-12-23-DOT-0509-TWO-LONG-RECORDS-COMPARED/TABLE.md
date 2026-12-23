# Twenty controls — zero-based byte offsets
Synthetic streams derive from the bound kept result fixture; no native attestation. Expected verdict is conditional on healthy endings and authentic launcher evidence except incomplete cases. A byte comparison can only establish a difference, not cause.

| case | independent first byte | original core result | reported byte | all seven small blocks invariant | disposition |
|---|---:|---|---:|---|---|
| healthy | None | equal if attested | — | True | matches original stated conditional behavior |
| first-digit | 38 | mismatch if attested | 38 | True | matches original stated conditional behavior |
| middle-digit | 1918 | mismatch if attested | 1918 | True | matches original stated conditional behavior |
| last-digit | 3640 | mismatch if attested | 3640 | True | matches original stated conditional behavior |
| lost | 1906 | mismatch if attested | 1906 | True | matches original stated conditional behavior |
| doubled | 3631 | mismatch if attested | 3631 | True | matches original stated conditional behavior |
| exchange | 14 | mismatch if attested | 14 | True | matches original stated conditional behavior |
| inside-cut | 3920 | mismatch if attested | 3920 | True | matches original stated conditional behavior |
| at-LF-cut | 3926 | mismatch if attested | 3926 | True | matches original stated conditional behavior |
| after-LF-cut | 3629 | mismatch if attested | 3629 | True | matches original stated conditional behavior |
| ref-exit | None | incomplete | — | True | matches original stated conditional behavior |
| img-exit | None | incomplete | — | True | matches original stated conditional behavior |
| both-exit | None | incomplete | — | True | matches original stated conditional behavior |
| both-cut | None | incomplete | — | True | matches original stated conditional behavior |
| both-empty | None | incomplete | — | True | matches original stated conditional behavior |
| ref-stderr | None | incomplete | — | True | matches original stated conditional behavior |
| img-stderr | None | incomplete | — | True | matches original stated conditional behavior |
| member-order | 2 | mismatch if attested | 2 | True | matches original stated conditional behavior |
| both-wrong-event-id | None | equal if attested | — | True | shared malformed, original scoped equality not semantic pass; PATCH rejects |
| both-CRLF | None | equal if attested | — | True | shared malformed, original scoped equality not semantic pass; PATCH rejects |

All ten recorded raw mismatch offsets match independent first-byte oracle. Missing-byte controls label a short side and count conditionally only when that side ends normally; here exits are synthetic 0. Both cut equal is incomplete (no LF), both empty incomplete (no final record). Wrong exits and stderr prevent agreement even when core bytes equal. The reference-own-exit/attestation distinction is not simulated as actual native evidence. Seven block sizes 1,2,3,5,7,31,127 compare each control to original 65,536-byte block outcome, so exercise boundaries on small records; not a universal proof of every possible partition.
