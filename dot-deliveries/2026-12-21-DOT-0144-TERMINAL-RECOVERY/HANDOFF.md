# DOT-0144 handoff

Bounded author check passed for 116/116 paths, six rejected wrong models and
all 16 descriptor mappings (10 path shapes, 106 absent). Start with REPORT.md.
Raw-blob inputs and output bytes are enumerated in the manifests. No
production or reviewer standing is claimed; no source changes, integration,
native execution or independent review were done.

Lessons: A write fault while handling an encoder fault takes a different scope
from the same class of fault on normal stdout. Empty stderr is not a
terminal-attempt witness.

New ideas: If a later fixture is authorized, pair a detailed-construction
failure with separate terminal-write entry and exit/hook markers before adding
more stream cases. It tests an absence the current descriptor traces cannot
distinguish.
