# SOURCE — Linux reference build used in this card

Public LoomLang base: 724fd4f12a90571677c37e7b324894c4d02a4260. The parent independently compared the reference/ocaml tree against the prior workshop pin and found the identical tree 22ea2be9752edd2053461e4f10e01fb579fc0141. Its staged 18 source hashes match. Reconnection did not preserve the previous local prefix, so the tools were rebuilt from the sealed 0302 scripts and official archive hashes. The prepare script changed the base pin only; the OCaml compatibility shim is unchanged.

Restored tools: OCaml 4.14.1, GMP 6.3.0 (portable --disable-assembly), GNU m4 1.4.19, Zarith 1.13, GCC 14.2, Python 3.12.16. The Zarith smoke run returned Z.version 1.13 and exactly 2^128+17. The native evaluator ELF digest is c2712bb7b6997cb68345c4a4b0e1208b360543e348b70e640f46e50d9c57ffad, matching the workshop's known build. The parent controlled build serialization.

No changes to the owner's source checkout or native installation. These are reference evaluator runs on Linux by Dot, not compiled Loom programs, not accepted/installed runs, and not proof assistant executions. K0 and H0 remain document labels; no independent installation receipt or compiler relation is inferred.
