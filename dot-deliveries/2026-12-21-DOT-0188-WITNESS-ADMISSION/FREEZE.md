# 0188 | Blind freeze before mutation and CASES-ADMISSION reveal

**Purpose.** Predict the E3 boundary from the pin's EDITION/PROGRAM-INPUT plus CHOICE, CASE and MATCH. B16 fixture metadata was inspected solely to identify its separate route; neither its case rows nor CASES-ADMISSION were used in the E3 model or predictions. No incumbent Loom implementation, probe, native executable, repo tooling or historical captured output is used.

**Primary outputs.** Document failure, exactly one located report, exact-count failure, zero-ground B14 screen failure, or admitted to the entry boundary. For reports compare all members and one exact canonical text control. Exit/row emptiness are part of expected results; model-diagnostic labels are not attributed to the image. A D verdict takes precedence over grounds; B14 takes effect only after zero grounds. Crossed limits, external binding, actual entry execution and unknown/legacy profile routes stay out of this executable model.

**Cases.** Freeze 28 written predictions with full offers emitted deterministically by hand_cases.py. Make any later mutation-seeking offers separately identified and keep the first prediction file unchanged. Mutate one condition at a time, rerun the unchanged predictions plus labelled discriminators, and distinguish a publicly changed verdict, a change visible only in this model's diagnostics, a provably equivalent mutation within the E3 route, and an actual untested premise. No extrapolation to production.

**Design for execution.** Serial Python standard library, -B, 1 GiB virtual address limit; fixed small constructed offers only. No reader fuzzing, native runs, pressure tests or near-cap probes. Compare original exact byte hashes prior to opening the held case sheet.
