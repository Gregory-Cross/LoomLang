# Independent, page-only simulated newcomer
SOURCE: a private reader uninvolved in drafting was given the draft quickstart page and README sentences only, without seeing the 0343 reader walks or author results. It did not run commands or actually install anything.
- It understood the prerequisites, would run ocamlopt, GCC and Python version checks, clone and detach to the cited revision, save the standalone script beside the clone, and run the build from the parent folder.
- It understood the B2/T03 example's return of 5 and that the optional 13 PASS lines compare 904 observer runs against expectations.
- It would stop if tools or script were missing, if lock verification/build failed or if a digest mismatched. It did not construe the teaching build as Windows/pinned or independent acceptance.
- It noted that the script download location should be explicit, replacement build names must be used consistently in all three commands, and the package list did not show an install command or a git version check.
PROPOSED: these three wording nits are applied to the final 33-line page, including an explicitly untrialled example apt-get command. Actual blind fresh-machine execution remains NOT RUN; a simulation cannot show that a newcomer gets past package installation.
