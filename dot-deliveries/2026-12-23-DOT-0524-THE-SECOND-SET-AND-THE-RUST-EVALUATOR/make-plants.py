from pathlib import Path
import difflib,json
src=Path('inputs/contrib/evaluator-rust/src')
mut=[
 ('F01','machine.rs','usize::try_from(i).ok()?','usize::from(i as u8)'),
 ('F02','machine.rs','usize::try_from(i).ok()?','usize::from(i as u16)'),
 ('F03','nat.rs','None => Nat::from_limbs(vec![x.wrapping_add(*y), 1]),','None => Nat::Small(x.wrapping_add(*y)),'),
 ('F04','nat.rs','a.iter().rev().cmp(b.iter().rev())','a.iter().rev().take(a.len().saturating_sub(1)).cmp(b.iter().rev().take(b.len().saturating_sub(1)))'),
 ('F05','machine.rs','self.operands.drain(first..).collect()','self.operands.drain(first..).take(sites.len().saturating_sub(1)).collect()'),
 ('F06','output.rs','let mut members: Vec<_> = members.iter().collect();\n                members.sort_by_key(|(name, _)| *name);','let unordered: std::collections::HashMap<_, _> = members.iter().map(|(k,v)| (*k,v)).collect();\n                let members: Vec<_> = unordered.into_iter().collect();'),
 ('F07','output.rs','write!(out, "\\"{}\\"", text.replace','let text = if text.is_ascii() { text } else { &text[..1] };\n    write!(out, "\\"{}\\"", text.replace'),
 ('F08','machine.rs','if stop == Some(After::Hold) {','if false && stop == Some(After::Hold) {')]
out=Path('delivery/plants');out.mkdir(exist_ok=True)
for ID,name,old,new in mut:
 text=(src/name).read_text();assert text.count(old)==1,(ID,old)
 after=text.replace(old,new)
 patch=''.join(difflib.unified_diff(text.splitlines(True),after.splitlines(True),fromfile='a/src/'+name,tofile='b/src/'+name))
 (out/(ID+'.patch')).write_text(patch)
 print(ID,name,text[:text.index(old)].count('\n')+1)
