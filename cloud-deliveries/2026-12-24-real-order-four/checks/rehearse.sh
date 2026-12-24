#!/bin/bash
# rehearse.sh SCRATCH PAGE NAME ROOT [FROM [TO [both]]] : the page under the settings of Windows: core.autocrlf=true, the code page cp1252, a private identity and signing for the whole computer
S=$1 PAGE=$2 N=$3; H=$(cd $(dirname $0); pwd); export LOOM_SCRATCH=$S LOOM_OCAML_TOOLCHAIN=$S/gt SystemRoot=/outside POWERSHELL_TELEMETRY_OPTOUT=1 NO_COLOR=1 TERM=dumb LC_ALL=en_US.CP1252 LANG=en_US.CP1252
mkdir -p $S/bin-w $S/run; printf '#!/bin/bash\nexec /usr/local/bin/python3 -X utf8=0 %s/py_standin.py "$@"\n' $H > $S/bin-w/py.exe; cp $S/bin-w/py.exe $S/bin-w/py; printf '#!/bin/bash\nexec bash -c "$2"\n' > $S/bin-w/cmd; chmod +x $S/bin-w/*
export GIT_CONFIG_GLOBAL=$S/run/$N.gitconfig GIT_AUTHOR_EMAIL=private@example.org GIT_COMMITTER_NAME='Private Person'
printf '[core]\n\tautocrlf = true\n[commit]\n\tgpgsign = true\n[author]\n\temail = private@example.org\n[user]\n\tname = Private Person\n\temail = private@example.org\n[url "%s"]\n\tinsteadOf = https://github.com/Gregory-Cross/LoomLang.git\n' $S/hub/L.git > $GIT_CONFIG_GLOBAL
export PATH=$S/bin-w:$S/lean/lean-4.34.0-linux/bin:$PATH; python3 $H/rehearse.py "$PAGE" $S/run/$N.ps1 "$4" "$5" "$6" "$7"
cd $S/run; /usr/bin/time -f '%e s' $S/pw/pwsh -NoProfile -File $S/run/$N.ps1 > $S/run/$N.txt 2>&1; echo "exit $?" >> $S/run/$N.txt
