# Make the patches from the tree of the list. The texts of the pages and the proofs come from the folder text/.
. $1/env.sh; T=$S/text; rm -rf $T $S/out $S/t_*; mkdir -p $T $S/out
cp -r $S/wired/reference/lean/E4-shelf/Shelf4/{Refute,Squares,Back.lean} $T/; cp $S/wired/examples/23-refutation/README.md $T/23.md; cp $S/wired/examples/24-never-negative/README.md $T/24.md; cp $S/wired/examples/23-refutation/{from_solver.py,eight.cnf,eight.drup,eight.lrat} $T/; cp $S/wired/reference/lean/E4-shelf/checks/fingerprints.txt $T/
clone(){ git clone -q $S/$1 $S/$2; git -C $S/$2 config user.name Claude; git -C $S/$2 config user.email noreply@anthropic.com; }
put(){ cd $S/$1; git add -A; git diff --cached --check | grep -v "README.md" ; git commit -qm "$3"; git show --format= --binary --full-index HEAD > $S/out/$2.patch; echo "$3" > $S/out/$2.msg; echo "$2 $(git rev-parse HEAD^{tree})"; cd - >/dev/null; }
p23(){ python3 $S/my/runner.py $S/$1 23; (cd $S/my; python3 shelf.py $S/$1 23); cp $T/23.md $S/$1/examples/23-refutation/README.md; cp $T/{from_solver.py,eight.cnf,eight.drup,eight.lrat} $S/$1/examples/23-refutation/; python3 $S/my/words.py $S/$1 23; }
p24(){ python3 $S/my/runner.py $S/$1 24; (cd $S/my; python3 shelf.py $S/$1 24); cp $T/24.md $S/$1/examples/24-never-negative/README.md; python3 $S/my/words.py $S/$1 24; }
clone base t_all
R=$S/t_all/reference/lean/E4-shelf; cp -r $T/{Refute,Squares,Back.lean} $R/Shelf4/
cp -r $S/base/examples/23-refutation $S/base/examples/24-never-negative $S/t_all/examples/; python3 $S/my/proofs.py $S/t_all; rm -r $S/t_all/examples/{23-refutation,24-never-negative}; cp $T/fingerprints.txt $R/checks/
put t_all 1-proofs-23-24 "Prove programs 23 and 24: conditions that nothing satisfies, and a polynomial that is never negative"
clone t_all t_24
p23 t_all; put t_all 2-program-23 "Put program 23 on the shelf: conditions that nothing can satisfy"
p24 t_all; put t_all 3-program-24 "Put program 24 on the shelf: never negative, shown by squares"
p24 t_24; put t_24 3-program-24.without-23 "Put program 24 on the shelf: never negative, shown by squares"
