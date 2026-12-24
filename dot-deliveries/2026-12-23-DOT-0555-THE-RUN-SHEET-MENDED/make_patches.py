"""Generate two exact text patches from named source paths, no Git metadata writes."""
import pathlib,difflib,sys
q=pathlib.Path(sys.argv[1]);d=q/'delivery';base=q/'inputs';post=d/'visitor'
def patch(path,before,after):
 old=before.read_text().splitlines(keepends=True) if before else []
 new=after.read_text().splitlines(keepends=True)
 return f'diff --git a/{path} b/{path}\n'+('new file mode 100644\n' if before is None else '')+''.join(difflib.unified_diff(old,new,fromfile='a/'+path if before else '/dev/null',tofile='b/'+path))
p1=''.join(patch('docs/start/'+f,None,d/f) for f in ('run_sheet.py','test_run_sheet.py','test_fixes.py'))
p2=patch('docs/start/RUN-SHEET.md',None,d/'RUN-SHEET.md')+''.join(patch('docs/start/'+f,base/'docs/start'/f,post/'docs/start'/f) for f in ('CHECK-A-RECORD.md','RECORD.md','RUN.md','check_pages.py'))
(d/'1-tool-tests.patch').write_text(p1);(d/'2-visitor-pages.patch').write_text(p2)
