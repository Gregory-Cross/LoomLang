"""Read-only pin dependency inventory; does not renew a gate or make a pass claim."""
from pathlib import Path
import hashlib,json
p=Path(__file__).resolve().parent
src=p/'reference/ocaml'
old=(src/'src/nat.ml').read_bytes();new=(p/'horner.ml').read_bytes()
marker=b'let to_decimal (x : t) ='
def typed_candidate_span(b):
 i=b.index(marker);assert b.endswith(b'  end\n');return b[i:-1]
old_b=hashlib.blake2b(typed_candidate_span(old),digest_size=32).hexdigest();new_b=hashlib.blake2b(typed_candidate_span(new),digest_size=32).hexdigest()
guard=(src/'tools/source-gate/guard_tree.ml').read_text()
assert f'(* nat.ml to_decimal *) "{old_b}"' in guard
rules=[r for r in json.loads((src/'tools/source-gate/scope-rules.json').read_bytes())['rules'] if 'nat.ml' in r.get('whole_file_dependencies',{})]
assert all(r['whole_file_dependencies']['nat.ml']==hashlib.sha256(old).hexdigest() for r in rules)
print(json.dumps({'old_decl_blake2b256':old_b,'new_decl_blake2b256':new_b,
 'scope_rules_reopen':[r['rule'] for r in rules],'standing':'read-only inventory, not typed gate result or permission to renew'},indent=2))
