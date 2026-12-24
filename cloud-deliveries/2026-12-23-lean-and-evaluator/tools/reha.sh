S=$1; r=$S/ra; rm -rf $r $r-w $S/puba; git init -q $S/puba; mkdir -p $S/puba/cloud-deliveries/2026-12-23-lean-and-evaluator; cp -r $S/a $S/puba/cloud-deliveries/2026-12-23-lean-and-evaluator/; cd $S/puba; git config user.name Claude; git config user.email noreply@anthropic.com; git add -A; git commit -qm x; git branch -M claude/cloud-2026-12-23-lean-and-evaluator
git clone -q $S/tr/e0 $r; cd $r; git config user.name Claude; git config user.email noreply@anthropic.com; git remote add pkg $S/puba
python3 $S/w/reh.py $S/a/INSTALL.md $S/w/reha.ps1 main x; sed -i "s#^\$P = [^;]*;#\$P = '$r-w';#; /checks\//d; /@loomE3/d" $S/w/reha.ps1
sed -i "s#^function py.*##" $S/w/reha.ps1
$S/pw/pwsh -NoProfile -File $S/w/reha.ps1 2>&1 | cut -c1-200
