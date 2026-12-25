# Windows owner paper walkthrough

**Monday choice:** I would leave both 4.34.0 folders and my normal Windows proof workflow alone. I'd first decide that I want independent proof acceptance rather than merely repeat the local regression. I'd choose an already-approved disposable Linux verification environment, preferably a free public-repository Ubuntu runner only if its isolation, source handling and permissions are confirmed. I wouldn't make Windows/WSL changes to get there. If no eligible environment is already ready, I'd postpone the pilot.

**Before approving a pilot:** I'd want the smallest trusted example and its exact trusted challenge statement identified, the two separately pinned versions (existing 4.34.0, proposed 4.37.1), and a clear definition of which source/configuration and dependency files I trust. I'd ask what constitutes a successful independent result: expected statement match, build closure and axiom checks, plus Loom-specific edition/source and module-coverage checks. I'd want the old checks retained alongside the new ones until that comparison passes. I would expect the pilot to report time, memory, disk and exact versions, not assume a runner's advertised resources are sufficient.

**Unclear from the plan alone:**
- Does the named hosted runner actually provide Lean's required sandbox in its default configuration? The plan makes this conditional, appropriately; it does not establish that any currently approved environment qualifies.
- Who identifies and attests the trusted challenge/dependency/configuration files before a candidate is considered? What is the exact first candidate, and where do I see the authoritative statement and version bindings?
- What concrete evidence is returned by each official command, and what precise failure or unsupported state halts the pilot? The page names broad checks but doesn't define a comparison acceptance checklist or how to interpret an output mismatch.

I would approve planning only, not an install, configuration alteration, command execution, or migration. The page makes the no-workaround and postpone conditions understandable. This is a paper-reader judgment of PLAN.md alone; no external source, environment, toolchain, or execution was checked.
