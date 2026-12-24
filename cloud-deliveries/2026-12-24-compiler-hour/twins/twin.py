"""Shared by the Python twins: reading the input, the clock, and the record.
Without `record` the functions of pNN.py run as they stand, with nothing added.
With `record` their source is rewritten first: each arithmetic operator, divmod and
comparison writes one line. `if a < b: .. elif a == b:` is one comparison, as in Loom.
A choice by the number of a case (`not kind`, `claim == 1`) is no operation in Loom and writes none."""
import ast, sys, time

OPS = {ast.Add: 'add', ast.Sub: 'sub', ast.Mult: 'mul', ast.LShift: 'shl', ast.RShift: 'shr',
       ast.BitAnd: 'and', ast.BitOr: 'or', ast.BitXor: 'xor'}

def load(path):
    with open(path) as f:
        tok = iter(f.read().split())
    def value():
        k, n = next(tok), int(next(tok))
        if k == 'N':
            return n
        if k == 'T':
            return tuple([value() for _ in range(n)])
        return n, value()                       # a case: (number, content)
    return value()

class Record(ast.NodeTransformer):
    def visit_If(self, n):
        t = n.test
        if len(n.orelse) == 1 and isinstance(n.orelse[0], ast.If) and isinstance(t, ast.Compare):
            u = n.orelse[0].test
            if isinstance(u, ast.Compare) and ast.dump(u.left) == ast.dump(t.left) \
                    and ast.dump(u.comparators[0]) == ast.dump(t.comparators[0]):
                u.same = True
        return self.generic_visit(n)
    def call(self, *a):
        return ast.Call(ast.Name('_op', ast.Load()), list(a), [])
    def visit_BinOp(self, n):
        self.generic_visit(n)
        return self.call(ast.Constant(OPS[type(n.op)]), n.left, n.right, ast.Constant(None))
    def visit_Compare(self, n):
        if getattr(n, 'same', False) or isinstance(n.left, ast.Name) and n.left.id == 'claim':
            return n
        self.generic_visit(n)
        assert len(n.ops) == 1
        return self.call(ast.Constant('compare'), n.left, n.comparators[0], ast.Constant(type(n.ops[0]).__name__))
    def visit_Call(self, n):
        self.generic_visit(n)
        if isinstance(n.func, ast.Name) and n.func.id == 'divmod':
            return self.call(ast.Constant('divmod'), n.args[0], n.args[1], ast.Constant(None))
        return n

def _op(op, a, b, how):
    a, b = int(a), int(b)
    w = sys.stdout.write
    if op == 'compare':
        w('compare %d %d %s\n' % (a, b, 'less' if a < b else 'equal' if a == b else 'greater'))
        return {'Lt': a < b, 'LtE': a <= b, 'Eq': a == b, 'NotEq': a != b, 'Gt': a > b, 'GtE': a >= b}[how]
    if op == 'divmod':
        r = divmod(a, b)
        w('divmod %d %d %d %d\n' % (a, b, r[0], r[1]))
        return r
    r = (a + b if op == 'add' else a - b if op == 'sub' else a * b if op == 'mul' else a << b if op == 'shl'
         else a >> b if op == 'shr' else a & b if op == 'and' else a | b if op == 'or' else a ^ b)
    w('%s %d %d %d\n' % (op, a, b, r))
    return r

def main(space, path):
    if len(sys.argv) not in (3, 4) or sys.argv[3:] not in ([], ['record']):
        sys.exit('usage: pNN.py INPUT.txt REPEAT [record]   (INPUT.txt from prep.py)')
    sys.setrecursionlimit(100000)
    sys.set_int_max_str_digits(0)
    x = load(sys.argv[1])
    repeat = int(sys.argv[2])
    run = space['run']
    if sys.argv[3:]:
        with open(path, encoding='utf-8') as f:
            tree = ast.parse(f.read())
        tree.body = [x for x in tree.body if isinstance(x, ast.FunctionDef) or isinstance(x, ast.Assign)]
        tree = ast.fix_missing_locations(Record().visit(tree))
        space = {'__name__': 'recording', '_op': _op}
        exec(compile(tree, path, 'exec'), space)
        run = space['run']
    t = time.perf_counter()
    for _ in range(repeat):
        r = run(x)
    t = time.perf_counter() - t
    sys.stdout.reconfigure(encoding='utf-8')
    print(r)
    print('%.9f' % (t / repeat), file=sys.stderr)
