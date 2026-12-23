from pathlib import Path
P=Path(__file__).parent/'pages'
def edit(path,a,b):
 f=P/path;s=f.read_text();assert a in s,(path,a);f.write_text(s.replace(a,b,1))
edit('README.md','3 of **construction** (room for new values)','3 of **construction** (new logical cells, not reusable memory bytes)')
edit('README.md','even when you know the mathematical sum.','even when you know the mathematical sum. The [first start](docs/start/first.json) and [expected paid-step table](docs/start/RECORD.md) show the details. The browser shows steps; the reference evaluator writes records.\n\nA more useful example is [checking an equations certificate](docs/start/RUN.md#a-program-worth-running): three supplied multipliers make every unknown disappear and leave 1 = 0. You can check the contradiction without trusting whoever found those multipliers.')
edit('README.md','None yet. Programs are JSON files.','No conventional source syntax chosen. Programs are JSON files.')
edit('README.md','Edition 3 has no multiplication, no fractions and no text.','Edition 3 has no multiplication primitive, fraction values or text-valued expressions.')
edit('docs/start/WRITE.md','Loom has no written syntax yet.','Loom has no conventional source syntax chosen yet.')
edit('docs/start/WRITE.md','don\'t begin with an empty file, because every member is needed.','keep the complete template rather than starting empty. The required selection triple is read as syntax even when its semantic faults are ignored by the ordinary observer.')
edit('docs/start/WRITE.md','You have whole numbers from 0 up, of any size, ordered groups of values (tuples) and labelled values (cases).','You have whole numbers from 0 up, with no fixed mathematical width; the tool still has finite document, time and storage limits. You also have ordered groups of values (tuples) and labelled values (cases).')
edit('docs/start/WRITE.md','There are no negative numbers, fractions, texts, input during a run or imports.','Edition 3 has no negative number, fraction or text-valued expression, interactive input during a run or imports.')
edit('docs/start/SHEET.md','| whole number from 0, any size | `7` |','| whole number from 0, no fixed mathematical width (finite tool limits still apply) | `7`, or `["natural",3,"111"]` (width and low-bit-first digits) |')
edit('docs/start/MESSAGES.md','A pool entry is a number, or a list that begins with `"tuple"` or `"case"`.','A pool entry is a natural numeral, or a list starting with natural (binary input), tuple or case; see the sheet for its form.')
edit('docs/start/MESSAGES.md','[first.json](first.json) shows what it looks like. The next row is an exception.','[first.json](first.json) shows what it looks like. For a misspelt profile, the next row is different.')
edit('docs/start/ENDINGS.md','A host interruption, process error, missing final record or transport failure isn\'t an answer.','A scheduled reference interruption may have a complete stop projection and retain payment. An external interruption with a missing final record, process error or transport failure is incomplete, not an answer.')
