# PARTIAL · Bounded content-interning checks

Cloud author work started 2026-12-22T05:37:15Z. Toy baseline froze 2026-12-22T05:40:07Z. Coordinator report assembly 2026-12-22T05:43:54Z.

Three private Max lanes: toy table and one-seam faults; independent full-content/owner oracle; concrete source offers, meters and sizing family. Coordinator verified inputs, set the source boundaries, cross-checked final counts and publication.

Lessons: Logical identity of immutable content and a live backing allocation are different. A correct total can coexist with a false hit, so retain the stage/name and owner checks.

New ideas: First replay one cheap live-hit/later-miss pair, then the least growth witness after binding observed occupancy and growth policy. Sweep all old keys in a separate probe if partial migration is in scope.

No native or third-party store inspection, no actual hash tested, no installation or adverse security claim.
