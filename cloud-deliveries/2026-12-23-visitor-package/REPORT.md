# One package for visitors

Written 2026-12-23T17:16:22Z, after everything else was pushed. Base: main at 93fdc265e41a1e910689d3c11165d84f41b45463, still the newest main then.

| Part | Verdict |
|---|---|
| Viewer, second reading | **RETURN**, left out: a changed price passes without a warning, beside words that sound like a check ([VIEWER.md](viewer/VIEWER.md)) |
| Pages, shelf and page for a model, joined | **Ready for the owner's yes or no**: `VISITORS.patch`, SHA-256 95233cb51e649a97486e925c1a37a39d560f0c7126b8fd0762377f69893bdeba |
| Linux from nothing | **Works** on Ubuntu 24.04 as printed |
| Second build script with OCaml 4.14.1 | **PROPOSED**, apart: `BUILD-4.14.patch`, SHA-256 1b94baa26432bf188c26624f97259a9cf46d8dcd752374da1617aeeb19bae6f8 |

**For the owner:** [OWNER.md](OWNER.md).

## Still open

1. The repaired pages have not been read again: above all, what a certificate holds on shelf pages 08 to 13 ([SENTENCES.md](SENTENCES.md)). No person has read any of it.
2. No program checks a whole record against its start. Both newcomers named this as the reason to stop.
3. The viewer's next repair needs a reader who isn't me, and its words must then be joined with the pages.
4. Small things that the readers found and I left are marked "open" in [READERS.md](readers/READERS.md).

## What was done

- **SOURCE, way in.** In an empty Ubuntu 24.04 without git, Python, GCC or OCaml, the printed commands install 136 packages in 53 s, build, and give the recorded output of all 13 sets ([log](linux/ubuntu-24.04.txt)). `git clone` was led to a local clone with the pages, and `sudo` was a stand-in, since the system had only root. The script of the first patch already supplies the two missing functions of `List`.
- **SOURCE, the other script.** `playground/test/build_reference.py` stops at `List.find_index` with 4.14.1. With the patch all 13 sets agree. A fault planted in the replacement of `filter_mapi` is noticed. One planted in `find_index` is **not**: no set shows it, nor did three faulty starts of mine. INFERENCE: it serves only the messages of the probe build. So the 13 sets are no evidence for that function; it is one line, and I read it.
- **SOURCE, shelf.** 26 of 26 endings and prices on the evaluator built from main; the same 26 starts give the same in the playground, in Chromium. Program 07 is new; its ending and both prices were worked out from the price list before the first run. All 15 "Try" cases come out as the pages say.
- **SOURCE, joining.** The six pages keep their order; the shelf is page 7, the page for a model page 8. That page uses JSON, not the notation of the other sheet, because our pages say that Loom has no written syntax, and a notation would be the owner's decision. Its JSON form had tested as well as the notation in the author's trials.
- **SOURCE, check.** `python3 docs/start/check_pages.py`, in the patch: 83 as printed, 0 not, in 28 s. Seen to fail with six planted faults, one of each kind ([log](checks/planted.txt)). It doesn't look at the browser or the "Try" lines. The older browser check gives 395 of 395 on the joined pages; no link is broken.
- **SOURCE, private things.** None added. The names in the patch are public on main already.

## NOT RUN

macOS and Windows (macOS only read, and the page says so); OCaml 5 and 4.13; Ubuntu 22.04 (setting up that system failed here) and Debian (its server isn't reachable from here); Firefox and Safari; the pages as GitHub draws them; a clone from GitHub that has the pages. `compiler/check_pins.py` ends INCOMPLETE on Linux, so it says nothing about the digests in `examples/run.py`; that script checks them itself at each run.

Lessons: ask a reader to build something new from a page, not to judge the page: the printed examples of 08 to 13 were too small to show what their numbers mean, and only a new question showed it.

New ideas: PROPOSED (1) for each check, change every number of its input by one and list which changes it doesn't notice, then print that list beside the check (viewer, read_record.py); (2) the program that checks a record against its start should come before more examples, since both newcomers would stay for it; (3) let the installer run `check_pages.py` after each change of the evaluator.
