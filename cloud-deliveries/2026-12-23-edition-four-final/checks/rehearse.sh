# rehearse.sh INSTALL.md REPO WORK [moved] : runs the sh blocks of the page, in one shell, in a fresh clone
set -e; page=$(realpath $1); rm -rf $3; mkdir -p $3; git clone -q $2 $3/repo; cd $3/repo; git config user.name Claude; git config user.email noreply@anthropic.com; git checkout -q -B main ${START:-4f07c55f64c65d85cfdf6802b48e21183f93eb77}
if [ "$4" = moved ]; then echo x > contrib/x.txt; git add -A; git commit -qm "small 1"; echo >> README.md; git commit -qam "small 2"; fi
set +e; python3 - "$page" > ../blocks.sh <<'PYX'
import re,sys
print("\n".join(re.findall(r"^```sh\n(.*?)^```$",open(sys.argv[1]).read(),re.M|re.S)))
PYX
export P=$(cd .. && pwd)/loom-four; bash ../blocks.sh 2>&1
git checkout -q main; BASE=$(git rev-list HEAD | sed -n 15p); git revert --no-edit $BASE..HEAD > /dev/null 2>&1; echo "after Back, differs from the start in: $(git diff --stat $BASE | wc -l) lines"
