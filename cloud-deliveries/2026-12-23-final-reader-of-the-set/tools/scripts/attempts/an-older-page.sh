# the page of an older commit than the one that is checked out, set elsewhere in the repository
mkdir $G/r/else; mv $E/tests $G/r/else/tests; mkdir -p $E; E=$G/r/else; (cd $G/r; echo "A run may stop." >> compiler/m2/editions/E3/EDITION.md; git add -u; git commit -qm x)
