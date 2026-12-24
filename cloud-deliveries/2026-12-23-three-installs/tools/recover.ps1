$PSNativeCommandArgumentPassing = 'Legacy'
$S = $env:LOOM_SCRATCH; $W = "$S/rc"; $P = "$S/out/p"; $Base = '875e89adacfd5bb1d9f25c46ac66f5e5d81348d2'; $New = "$Base..HEAD"
Remove-Item -Recurse -Force $W -ErrorAction SilentlyContinue
git clone -q --bare "$S/hub" "$W/hub"; git -C "$W/hub" update-ref refs/heads/main $Base
git clone -q --branch main "$W/hub" "$W/repo"; Set-Location "$W/repo"
function Put($k) {
  foreach ($f in Get-ChildItem "$P/$k-*.patch" | Sort-Object Name) { git apply --index $f.FullName; if ($LASTEXITCODE) { throw "STOP at $($f.Name)" } }
}
function Commit($k) {
  git commit -q -F "$P/$k.msg"; if ($LASTEXITCODE) { throw "STOP at commit $k" }
  "$k $(git rev-parse 'HEAD^{tree}')"
}
function Id($Name, $Mail) {
  Remove-Item Env:GIT_AUTHOR_*, Env:GIT_COMMITTER_* -ErrorAction SilentlyContinue
  foreach ($who in 'user', 'author', 'committer') { git config "$who.name" $Name; git config "$who.email" $Mail }
  git config user.useConfigOnly true; git config commit.gpgsign false
  foreach ($v in 'GIT_AUTHOR_IDENT', 'GIT_COMMITTER_IDENT') { @(git log $Base --format='%ae%n%ce') -ccontains ((git var $v) -replace '^.*<(.*)>.*$', '$1') }
}
'--- a private address typed: must be False, False'; Id 'X' 'x@home.example'
'--- commits 01 and 02 with it, then 03 with a patch that does not fit'
foreach ($k in '01', '02') { Put $k; Commit $k }
Add-Content examples/README.md 'dirt'; git add -A
try { Put '03' } catch { "$_" }
'--- reset, what is there, the rest'
git reset -q --hard; git log --oneline "-2"
foreach ($k in '03', '04', '05') { Put $k; Commit $k }
'--- step 10 must show the wrong address'
git log --format='%ae%n%ce' $New | Where-Object { @(git log $Base --format='%ae%n%ce') -cnotcontains $_ } | Sort-Object -Unique
'--- step 4 again: True, True; block D; the same tree'
Id 'Claude A (Coordinator)' 'claude-a@loom.invalid'
git rebase -q --exec 'git commit -q --amend --no-edit --no-gpg-sign --reset-author' $Base
git log --format='%an | %ae | %cn | %ce' $New | Sort-Object -Unique; (git log --format=%h $New).Count; git rev-parse 'HEAD^{tree}'
'--- main moves: another file, then blocks E and F'
git clone -q "$W/hub" "$W/other"; Set-Content "$W/other/NEW.md" 'x'; git -C "$W/other" add NEW.md; git -C "$W/other" -c user.name=O -c user.email=noreply@anthropic.com -c commit.gpgsign=false commit -q -m other; git -C "$W/other" push -q origin HEAD:main
git push -q origin HEAD:main; "push exit $LASTEXITCODE"
git fetch -q origin main
$Theirs = git diff --name-only $Base origin/main
'files in both:'; git diff --name-only $Base HEAD | Where-Object { $Theirs -ccontains $_ }
git rebase -q origin/main
$Base = git rev-parse origin/main; $New = "$Base..HEAD"
(git log --format=%h $New).Count; git log --format='%an | %ae | %cn | %ce' $New | Sort-Object -Unique
git push -q origin HEAD:main; "push exit $LASTEXITCODE"
'--- block A on the moved main: nothing for NEW.md'
git diff --name-only 875e89adacfd5bb1d9f25c46ac66f5e5d81348d2 origin/main~5 -- README.md compiler/check_pins.py compiler/m2/development compiler/m2/editions contrib docs/start docs/spec examples reference
