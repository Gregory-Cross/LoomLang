# Reproduction and execution record

**SOURCE:** Card 0304 public base and 0308 amendment; INPUT_BINDINGS.json enumerates the checked 153 named public inputs. Verified all bytes before reading in scratch. BUILD-DEPENDENCIES.json records the additional exact public evaluator dependency closure needed by the requested build, using the regular staging functions and source locks in pinned run.py. Rechecked 245 source/fixture dependency files and all 18 regular staged byte identities. Reproduced workshop base at this pin by the parent; OCaml 4.14.1 regular ELF SHA-256 c2712bb7b6997cb68345c4a4b0e1208b360543e348b70e640f46e50d9c57ffad (same reference tree and executable bytes as 0302). No Windows installed/accepted claim.

**Actual build/run strategy:** one process under a shared advisory serial build/check lock. In the cloud scratch stage copy original regular object/interface/source inputs. Each mutant changes only the staged program.ml exact bound span(s), recompiles program and dependent driver using the 4.14.1 compatibility module from workshop; links compat,nat,json,json_in,probe_switch,core,resolved_graph,arithmetic,program,admission,driver in that order. Per compile command timeout 30 seconds. Each start receives the exact public bytes over program-stdin and key/observer derived from its document, fresh process; per child timeout 2 seconds, file cap 8,000,000 bytes per channel, address-space limit 1 GiB inherited. Prior baseline used 0302 checked runner's 12 second per-run cap, same address-space and stream controls. No resource cap is a pass.

From the provided scratch arrangement, the native stages were:

    python -B delivery/runner.py campaign --prepared PREPARED --base BASE_BUILD --prefix OCAML_PREFIX --delivery delivery --work FRESH_WORK --lock SHARED_LOCK --prior PRIOR_BANK
    python -B delivery/supplement-run.py --prepared PREPARED --base BASE_BUILD --prefix OCAML_PREFIX --delivery delivery --work FRESH_WORK --lock SHARED_LOCK
    python -B delivery/unit-run.py --prepared PREPARED --base BASE_BUILD --prefix OCAML_PREFIX --delivery delivery --work FRESH_WORK --lock SHARED_LOCK

Then each adaptive*-run.py executed the separately frozen exact targeted cases using the same base and bounds. Prior search executed cover.py prior (first incrementally then idempotently after campaign), followed by cover.py cover. The speed-only wait comparison was separately frozen, all three panels showed identity and no reason to switch original runner; no changes to native campaign method.

**One command for replay** given the prepared workshop base and bound source bytes:

    bash REPLAY.sh WORKSHOP_BASE OCAML_PREFIX HASH_BOUND_INPUTS FRESH_WORKSPACE SHARED_BUILD_LOCK

The prerequisite prepared workshop is the reproducible 0302 Linux toolchain/evaluator procedure at the 0304 pin. It includes the pinned public regular OCaml staged code and base executable. prior-replay.py reconstructs exact old starts and answer ID join from those explicit amended bound bytes; root's original precheck scripts included here for historical commands. After baseline, campaign, supplementary source mutations, adaptive docs, prior search and cover, the command writes its matrix/coverage in new scratch. Package the compact tables with package.py using the matching prepared/work/delivery/prior locations. The separate wrapper is syntax-checked but not executed from an empty folder end-to-end again (all constituent native runs and comparisons were performed). No original checkout files edited, no private or installed-PC data included.
