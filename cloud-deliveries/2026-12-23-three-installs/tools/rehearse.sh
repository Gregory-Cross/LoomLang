#!/bin/bash
# rehearse.sh SCRATCH PAGE NAME ADDRESS : a stand-in for GitHub (bare), the team's repository, a computer-wide private identity, then the page
S=$1; PAGE=$2; N=$3; A=$4; export LOOM_SCRATCH=$S; rm -rf $S/hub $S/team $S/W-$N
git clone -q --bare /home/user/LoomLang $S/hub; git -C $S/hub update-ref refs/heads/main 875e89adacfd5bb1d9f25c46ac66f5e5d81348d2; git -C $S/hub symbolic-ref HEAD refs/heads/main
export GIT_CONFIG_GLOBAL=$S/global-$N; export GIT_AUTHOR_EMAIL=private@example.org GIT_COMMITTER_NAME='Private Person'   # and signing, and author.email: the page has to beat them all
printf '[commit]\n\tgpgsign = true\n[author]\n\temail = private@example.org\n[user]\n\tname = Private Person\n\temail = private@example.org\n[url "%s"]\n\tinsteadOf = https://github.com/Gregory-Cross/LoomLang.git\n' $S/hub > $GIT_CONFIG_GLOBAL
git clone -q $S/hub $S/team
mkdir -p $S/bin-$N; printf '#!/bin/bash\nexec python3 %s/tools/py.py "$@"\n' $S > $S/bin-$N/py; chmod +x $S/bin-$N/py
python3 $S/tools/rehearse.py $PAGE $S/reh-$N.ps1 $S/W-$N $A
mkdir -p $S/tool/ocaml/bin; export LOOM_OCAML_TOOLCHAIN=$S/tool POWERSHELL_TELEMETRY_OPTOUT=1 PATH=$S/bin-$N:/opt/lean/lean-4.34.0-linux/bin:$PATH NO_COLOR=1 TERM=dumb
cd $S; $S/pw/pwsh -NoProfile -File $S/reh-$N.ps1 > $S/reh-$N.txt 2>&1; echo "exit $?" >> $S/reh-$N.txt
