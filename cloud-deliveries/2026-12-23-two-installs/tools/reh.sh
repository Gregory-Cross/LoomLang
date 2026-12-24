# reh.sh shelf|evaluator : a public repository with the delivery, a repository of the team on main, the page run in it
S=SCRATCH; k=$1; D=REPOSITORY/cloud-deliveries/2026-12-23-two-installs; rm -rf $S/pub-$k $S/team-$k $S/W-$k
git clone -q $S/base $S/pub-$k; cd $S/pub-$k; git config user.name Claude; git config user.email noreply@anthropic.com; git checkout -q -B main 875e89ad; git checkout -q -b claude/cloud-2026-12-23-two-installs; mkdir -p cloud-deliveries; cp -r $D cloud-deliveries/; git add -A; git commit -qm x; git checkout -q main
git clone -q --branch main $S/pub-$k $S/team-$k; cd $S/team-$k; python3 $S/w/reh.py $D/$k/INSTALL.md $S/w/reh-$k.ps1 $S/W-$k $S/img/base/evaluator
export POWERSHELL_TELEMETRY_OPTOUT=1 GIT_CONFIG_GLOBAL=$S/w/global; printf '[user]\n name = Private Person\n email = private@example.org\n' > $S/w/global
$S/mm/pw/bin/pwsh -NoProfile -File $S/w/reh-$k.ps1 > $S/w/reh-$k.txt 2>&1; echo "DONE" >> $S/w/reh-$k.txt; git log -2 --format='%an %ae %cn %ce %s' >> $S/w/reh-$k.txt
