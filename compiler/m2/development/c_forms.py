# Early hint only. The assembly reader decides. Use trusted a1_bundle
# inputs for one mode at a time, with the shared build slot held by the
# caller. Each .c is a separate translation unit. Standalone headers are
# roots only in header-only input. GCC markers locate expanded tokens at
# their use, not their definition. System declarations are opaque. This
# is not a C type checker. Unknown bare callees are treated as direct,
# external data requires a declaration or bundle export, and only simple
# child.c field.read receivers qualify. A parse error can end a unit.
# Pointer subtraction requires two known pointer or array operands.
# An opaque alias or undeclared function cannot establish a pointer.
# Use the exact bundle basename and case in includes.
# Other spellings can lose system macro expansions or cause unparsed.
"""Scan an A1 source mapping or distinct .c and .h files with GCC -E."""
import argparse
from collections import ChainMap
import hashlib
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile

try:
    import pycparser
    from pycparser import c_ast as a, c_parser as cp
except ImportError:
    pycparser = None

STATIC = "uninitialized-static"
POINTER = "function-pointer"
SUBTRACTION = "pointer-subtraction"
DATA = "undefined-data"
UNKNOWN = "unparsed"


class Capped(Exception):
    pass


# From the recorded AG01 compile. Bundle prefixes already contain the
# defines. The specialized a1.h selects the production or development arm.
TOOLS = (
    (Path(r'C:\LoomBuild\toolchains\ocaml-check-20261117-1500\msys64\mingw64\bin\gcc.exe'),
     '28af7c96b3de562d11910b6b19398d454664ad6e5279442c65248ac03f0031f2'),
    (Path(r'C:\LoomBuild\toolchains\ocaml-check-20261117-1500\msys64\mingw64\lib\gcc\x86_64-w64-mingw32\16.2.0\cc1.exe'),
     '26491145fcd72c0be6d12f647ceffc59e04d7d6e1ad40f68888b5097c1fdea36'),
)
FLAGS = ('-std=c11', '-O0', '-fno-inline', '-fno-lto', '-Wall', '-Wextra', '-Werror')
OPAQUE = ("bool uintmax_t size_t ptrdiff_t FILE uintptr_t intptr_t DWORD HANDLE BOOL LPVOID "
          "uint8_t uint16_t uint32_t uint64_t int8_t int16_t int32_t int64_t")
MARK = re.compile(r'^#\s+(\d+)\s+"([^"]+)"((?:\s+\d+)*)\s*$')
TOKEN = re.compile(
    r'"(?:[^"\\\n]|\\.)*"|\'(?:[^\'\\\n]|\\.)*\'|'
    r'\b__attribute__\s*\(\s*\(\s*(?:noinline|unused|aligned\(\d+\))'
    r'(?:\s*,\s*(?:noinline|unused|aligned\(\d+\)))*\s*\)\s*\)'
    r'|[A-Za-z_]\w*|\S')


def pinned():
    for path, digest in TOOLS:
        with path.open('rb') as stream:
            if hashlib.file_digest(stream, 'sha256').hexdigest() != digest:
                return False
    return True


def marked(output, root, units, hits):
    """Discard system spans, retain source positions even across includes."""
    chunks = []
    name, line, system = root, 1, False
    last = (root, 1)
    depth = tokens = 0
    for i, row in enumerate(output.split('\n')):
        if i >= 500000:
            raise Capped('preprocessed lines')
        marker = MARK.fullmatch(row)
        if marker:
            line = int(marker[1])
            path = marker[2]
            name = Path(path).name
            # Flag 3 also surrounds expansions of system macros such as
            # bool and NULL at bundle locations. Keep those tokens in place.
            system = (path in ('<built-in>', '<command-line>') or
                      '3' in marker[3].split() and path not in units)
            if not system and name not in units:
                hits.add((root, 1, UNKNOWN))
                system = True
            if not system:
                chunks.append(f'#line {line} "{name}"\n')
            continue
        if not system:
            if row.strip():
                last = name, line
            if row.startswith('#'):
                hits.add((name, line, UNKNOWN))
            for m in TOKEN.finditer(row):
                tokens += 1
                if tokens >= 500000:
                    raise Capped('tokens')
                if m[0] in ('asm', '__asm', '__asm__', '__extension__'):
                    hits.add((name, line, UNKNOWN))
                if m[0] in ('(', '[', '{'):
                    depth += 1
                    if depth >= 100:
                        raise Capped('nesting')
                elif m[0] in (')', ']', '}'):
                    depth -= 1
            chunks.append(TOKEN.sub(lambda m: ' '*len(m[0]) if m[0].startswith(
                '__attribute__(') else m[0], row) + '\n')
        line += 1
    return ''.join(chunks), last


def preprocess(directory, root, units, hits):
    gcc = TOOLS[0][0]
    system = os.environ['SystemRoot']
    env = dict(SystemRoot=system, WINDIR=system, LC_ALL='C',
               PATH=str(gcc.parent) + os.pathsep + str(Path(system)/'System32'),
               TEMP=str(directory), TMP=str(directory))
    command = [str(gcc), *FLAGS, '-I', str(directory), '-E', '-x', 'c', root]
    with tempfile.TemporaryFile(dir=directory) as out, tempfile.TemporaryFile(dir=directory) as err:
        result = subprocess.run(command, env=env, cwd=directory, stdout=out,
                                stderr=err, timeout=30, stdin=subprocess.DEVNULL)
        if result.returncode:
            err.seek(0)
            for row in err.read(65536).decode('utf-8', 'replace').splitlines():
                m = re.match(r'(.+?):(\d+):(?:\d+:)?\s*(?:fatal )?error:', row)
                if m and Path(m[1]).name in units:
                    hits.add((Path(m[1]).name, int(m[2]), UNKNOWN))
                    break
            else:
                hits.add((root, 1, UNKNOWN))
            return None
        out.seek(0)
        data = out.read(32 << 20)
        if len(data) >= 32 << 20:
            raise Capped('preprocessed bytes')
        return marked(data.decode('utf-8').replace('\r\n', '\n'), root, units, hits)


def parse(text, root, trailing_align=None):
    class Parser(cp.CParser):
        def _add_declaration_specifier(self, declspec, newspec, kind):
            # The AST separates alignment from the other specifiers. Keep
            # its order relative to a tag definition, even across #line.
            if (trailing_align is not None and kind == 'alignment'
                    and declspec and declspec['type']):
                trailing_align.add(newspec)
            return super()._add_declaration_specifier(declspec, newspec, kind)

        def _parse_error(self, msg, coord):
            if isinstance(coord, str) and ':' not in coord:
                token = self._peek()
                if token is not None:
                    coord = self._tok_coord(token)
            super()._parse_error(msg, coord)

        def _parse_postfix_expression(self):
            start = self._peek()
            node = super()._parse_postfix_expression()
            if isinstance(node, a.FuncCall) and start.type == 'LPAREN':
                node.coord = self._tok_coord(start)
            return node

    return Parser().parse('typedef int ' + ','.join(OPAQUE.split()) + ';\n' + text,
                          filename=root)


PLAIN = set("""
FileAST Alignas ArrayDesignator ArrayRef Assignment BinaryOp Break Case Cast
CompoundLiteral Constant Continue DeclList Default DoWhile EllipsisParam Enum
EnumeratorList ExprList FuncDecl Goto IdentifierType If InitList Label ParamList
PtrDecl Return StaticAssert Switch TernaryOp TypeDecl UnaryOp While ArrayDecl
EmptyStatement
""".split())


class Unit:
    def __init__(self, root, sources, hits):
        self.root, self.sources, self.hits = root, sources, hits
        self.env = ChainMap()
        self.defined, self.exports, self.uses = set(), set(), []
        self.exempt = set()
        self.members = {}
        self.definition = None
        self.bindings = {}
        self.trailing_align = set()
        self.seen = set()
        self.specifiers = {}
        self.expressions = {}
        self.count = 0

    def where(self, node):
        coord = node.coord
        if not coord or coord.file not in self.sources:
            return self.root, 1
        return coord.file, coord.line

    def flag(self, node, form):
        self.hits.add((*self.where(node), form))

    def shape(self, t):
        if isinstance(t, (a.TypeDecl, a.Typename)):
            return self.shape(t.type)
        if isinstance(t, a.IdentifierType):
            # pycparser 3.12 copies an IdentifierType for each comma
            # declarator but shares the original specifier's Coord object.
            # Cache by identity, never by file and line (macro expansions).
            key = id(t.coord) if t.coord is not None else t
            if key not in self.specifiers:
                self.specifiers[key] = self.env.get(t.names[0], ('', ()))[1]
            return self.specifiers[key]
        if isinstance(t, (a.Struct, a.Union, a.Enum)):
            return (t,)
        if isinstance(t, (a.PtrDecl, a.FuncDecl, a.ArrayDecl)):
            return (type(t).__name__,) + self.shape(t.type)
        self.flag(t, UNKNOWN)
        return ()

    # Card 0464, ERRATUM-11 section 11.1. Only the installed field callback.
    def callback(self, d):
        t = d.type
        if d.name != 'read' or not isinstance(t, a.PtrDecl):
            return False
        fn = t.type
        if not isinstance(fn, a.FuncDecl) or not fn.args or len(fn.args.params) != 1:
            return False
        p = fn.args.params[0]
        return (isinstance(fn.type, a.TypeDecl)
                and isinstance(fn.type.type, a.IdentifierType)
                and fn.type.type.names in (['bool'], ['_Bool'])
                and isinstance(p, (a.Typename, a.Decl))
                and isinstance(p.type, a.PtrDecl)
                and isinstance(p.type.type, a.TypeDecl)
                and isinstance(p.type.type.type, a.IdentifierType)
                and p.type.type.type.names == ['wire'])

    def receiver(self, expr):
        if isinstance(expr, a.ID):
            return self.env.get(expr.name, ('', ()))[1]
        if isinstance(expr, a.ArrayRef) or isinstance(expr, a.UnaryOp) and expr.op == '*':
            t = self.receiver(expr.name if isinstance(expr, a.ArrayRef) else expr.expr)
            if t and t[0] in ('PtrDecl', 'ArrayDecl'):
                return t[1:]
        return ()

    # Keep callback recognition on its original, narrower receiver path.
    # A tag has a separate namespace. References and a later definition
    # share a member table, even through a forward typedef. Capture field
    # shapes where declared, before a use can shadow a typedef or tag.
    def record(self, node, standalone):
        fields = {}
        if node.name:
            key = (type(node), node.name)
            if standalone or node.decls is not None or key not in self.env:
                self.env.maps[0].setdefault(key, fields)
            fields = self.env[key]
        self.members[node] = fields

    @staticmethod
    def pointer(t):
        return bool(t) and t[0] in ('PtrDecl', 'ArrayDecl')

    def expression(self, x):
        # Cache within this translation unit. Nested differences must not
        # walk their subtrees again. None is unresolved, () is scalar.
        if x not in self.expressions:
            t = self.infer(x)
            # An enum object or cast can be an integer offset.
            self.expressions[x] = () if t and isinstance(t[0], a.Enum) else t
        return self.expressions[x]

    def infer(self, x):
        if isinstance(x, a.ID):
            return self.env.get(x.name, ('', None))[1]
        if isinstance(x, a.Constant):
            return ('ArrayDecl',) if x.type == 'string' else ()
        if isinstance(x, a.Cast):
            return self.shape(x.to_type)
        if isinstance(x, a.CompoundLiteral):
            return self.shape(x.type)
        if isinstance(x, a.StructRef):
            t = self.expression(x.name)
            if x.type == '->':
                t = t[1:] if self.pointer(t) else None
            if t and len(t) == 1:
                return self.members.get(t[0], {}).get(x.field.name)
        elif isinstance(x, a.ArrayRef):
            t = self.expression(x.name)
            if not self.pointer(t):
                t = self.expression(x.subscript)  # i[p]
            return t[1:] if self.pointer(t) else None
        elif isinstance(x, a.UnaryOp):
            if x.op == '&':
                return ('PtrDecl',) + (self.expression(x.expr) or ())
            if x.op == '*':
                t = self.expression(x.expr)
                return t[1:] if self.pointer(t) else None
            if x.op in ('++', '--', 'p++', 'p--'):
                return self.expression(x.expr)
            return ()
        elif isinstance(x, a.FuncCall):
            t = self.expression(x.name)
            if self.pointer(t):
                t = t[1:]
            return t[1:] if t and t[0] == 'FuncDecl' else None
        elif isinstance(x, a.Assignment):
            return self.expression(x.lvalue)
        elif isinstance(x, a.ExprList) and x.exprs:
            return self.expression(x.exprs[-1])
        elif isinstance(x, a.TernaryOp):
            left = self.expression(x.iftrue)
            right = self.expression(x.iffalse)
            # In a valid conditional a pointer branch establishes a
            # pointer result, including when the other branch is null.
            if self.pointer(left) or self.pointer(right):
                return left if self.pointer(left) else right
            # Two spellings of the same record tag have distinct syntax
            # nodes. Only a shared, resolved member table identifies the
            # same declaration across both arms, including shadowed tags.
            if left and right and isinstance(left[0], (a.Struct, a.Union)):
                fields = self.members.get(left[0])
                if fields is not None and fields is self.members.get(right[0]):
                    return left
                return None
            return left if left == right else None
        elif isinstance(x, a.BinaryOp):
            if x.op not in ('+', '-'):
                return ()
            left = self.expression(x.left)
            right = self.expression(x.right)
            if x.op == '-' and self.pointer(left) and self.pointer(right):
                self.flag(x, SUBTRACTION)
                return ()  # ptrdiff_t, including inside another difference
            if self.pointer(left):
                if x.op == '+' or right == ():
                    return ('PtrDecl',) + left[1:]
                return None
            if x.op == '+' and self.pointer(right):
                return ('PtrDecl',) + right[1:]
            return () if left == right == () else None
        return None

    def direct(self, expr):
        if isinstance(expr, a.ID):
            kind, t = self.env.get(expr.name, ('unknown', ()))
            return kind in ('unknown', 'function') and t[:2] != ('PtrDecl', 'FuncDecl')
        if isinstance(expr, a.StructRef) and expr.field.name == 'read':
            t = self.receiver(expr.name)
            if expr.type == '->' and t and t[0] in ('PtrDecl', 'ArrayDecl'):
                t = t[1:]
            elif expr.type != '.':
                return False
            return len(t) == 1 and t[0] in self.exempt
        return False

    def declarator(self, d, role, *, file_alias=False):
        # A return specifier precedes every parameter. Suffixes are then
        # read from the declared name outwards. A prototype's names last
        # to the end of that declarator, including later array bounds.
        base = d.type
        while isinstance(base, (a.PtrDecl, a.ArrayDecl, a.FuncDecl, a.TypeDecl)):
            base = base.type
        align = getattr(d, 'align', None) or []
        if not isinstance(align, list):
            align = [align]
        for item in align:
            if item not in self.trailing_align:
                self.visit(item)
        t = self.shape(d.type)
        # Register the existing field.read exception before visiting members.
        if (file_alias and d.name == 'field'
                and self.where(d)[0] == 'child.c' and len(t) == 1
                and isinstance(t[0], a.Struct) and not t[0].name
                and any(self.callback(x) for x in t[0].decls or [])):
            self.exempt.add(t[0])
        self.visit(base, role)
        for item in align:
            if item in self.trailing_align:
                self.visit(item)
        self.visit(d.type)
        return t

    def declaration(self, d, role):
        alias = isinstance(d, a.Typedef)
        t = self.declarator(d, 'tag' if not d.name else None,
                            file_alias=alias and role == 'file')
        if role == 'parameter' and t[:1] == ('FuncDecl',):
            t = ('PtrDecl',) + t
        function = t[:1] == ('FuncDecl',)
        if (any(x == 'PtrDecl' and y == 'FuncDecl' for x, y in zip(t, t[1:]))
                and not (role in self.exempt and self.callback(d))):
            self.flag(d, POINTER)
        # The name becomes visible after the declarator, before its initializer.
        if isinstance(role, (a.Struct, a.Union)):
            if d.name:
                self.members[role][d.name] = t
            elif len(t) == 1 and t[0] in self.members:
                self.members[role].update(self.members[t[0]])
        elif d.name:
            # parse() supplies dummy int declarations for system names.
            # Do not treat an opaque handle as a known integer offset.
            if alias and d.name in ('HANDLE', 'LPVOID', 'FILE') and not t:
                t = (None,)
            kind = 'alias' if alias else 'function' if function else 'local'
            if not alias and not function:
                if 'extern' in d.storage and d.init is None:
                    kind = 'extern'
                elif role == 'file':
                    self.defined.add(d.name)
                    if 'static' not in d.storage:
                        self.exports.add(d.name)
                    if d.init is None:
                        self.flag(d, STATIC)
            self.env[d.name] = kind, t
        for key, child in d.children():
            if key != 'type':
                self.visit(child)

    def scoped(self, node):
        self.env = self.env.new_child()
        children = node.children()
        if isinstance(node, a.DoWhile):
            children = reversed(children)  # body precedes the condition
        for key, child in children:
            # Even an unbraced arm or loop body has a separate scope.
            separate = key in ('iftrue', 'iffalse', 'stmt') and not isinstance(child, a.Compound)
            if separate:
                self.env = self.env.new_child()
            self.visit(child)
            if separate:
                self.env = self.env.parents
        self.env = self.env.parents

    def visit(self, node, role=None):
        self.count += 1
        if self.count >= 500000:
            raise Capped('syntax nodes')
        # Shared specifiers belong to one declaration. Revisiting a tag
        # after binding its first declarator could change its members.
        if isinstance(node, (a.Struct, a.Union, a.Enum, a.Alignas, a.IdentifierType)):
            if node in self.seen:
                return
            self.seen.add(node)
        if not isinstance(node, (a.Decl, a.Typename)):
            align = getattr(node, 'align', None)
            if align:
                for item in align if isinstance(align, list) else [align]:
                    self.visit(item)
        if isinstance(node, a.FileAST):
            for item in node.ext:
                self.visit(item, 'file')
        elif isinstance(node, a.FuncDef):
            if node.param_decls or not isinstance(node.decl.type, a.FuncDecl):
                self.flag(node.decl, UNKNOWN)
            self.definition = node.decl.type
            self.bindings = {}
            self.visit(node.decl, 'file')
            self.definition = None
            # Parameters and the outermost compound share one block.
            # A body definition can complete a parameter's forward tag.
            self.env = self.env.new_child(self.bindings)
            for old in node.param_decls or []:
                self.visit(old)
            self.visit(node.body, 'body')
            self.env = self.env.parents
        elif isinstance(node, (a.Decl, a.Typedef)):
            self.declaration(node, role)
        elif isinstance(node, (a.Struct, a.Union)):
            self.record(node, role == 'tag')
            for attribute in node.attributes or []:
                self.visit(attribute)
            for member in node.decls or []:
                self.visit(member, node)
        elif isinstance(node, a.Typename):
            t = self.declarator(node, None)
            for attribute in node.attributes or []:
                self.visit(attribute)
            if (('PtrDecl', 'FuncDecl') in zip(t, t[1:])
                    or role == 'parameter' and t[:1] == ('FuncDecl',)):
                self.flag(node if node.coord else node.type, POINTER)
        elif isinstance(node, a.FuncDecl):
            self.env = self.env.new_child(self.bindings if node is self.definition else None)
            if node.args:
                self.visit(node.args)
            self.visit(node.type)
            for attribute in node.attributes or []:
                self.visit(attribute)
            self.env = self.env.parents
        elif isinstance(node, a.ArrayDecl):
            if node.dim:
                self.visit(node.dim)
            self.visit(node.type)
            for attribute in node.attributes or []:
                self.visit(attribute)
        elif isinstance(node, a.ParamList):
            for param in node.params:
                if not isinstance(param, (a.Typename, a.Decl, a.EllipsisParam)):
                    self.flag(param, UNKNOWN)
                self.visit(param, 'parameter')
        elif isinstance(node, a.Compound) and role == 'body':
            for _, child in node.children():
                self.visit(child)
        elif isinstance(node, (a.For, a.While, a.DoWhile, a.If, a.Switch, a.Compound)):
            self.scoped(node)
        elif isinstance(node, a.Enumerator):
            if node.value:
                self.visit(node.value)
            self.env[node.name] = 'constant', ()
        elif isinstance(node, a.StructRef):
            self.visit(node.name)
        elif isinstance(node, a.NamedInitializer):
            for key in node.name:
                if not isinstance(key, a.ID):
                    self.visit(key)
            self.visit(node.expr)
        elif isinstance(node, a.ID):
            # A later operand can introduce an enumerator with this name.
            self.expression(node)
            kind = self.env.get(node.name, ('unknown', ()))[0]
            if kind in ('unknown', 'extern'):
                self.uses.append((node, kind))
        else:
            if isinstance(node, a.FuncCall):
                if not self.direct(node.name):
                    self.flag(node, POINTER)
            elif type(node).__name__ not in PLAIN:
                self.flag(node, UNKNOWN)
            for _, child in node.children():
                self.visit(child)
            if isinstance(node, a.BinaryOp) and node.op == '-':
                self.expression(node)


def scan(units):
    """Caller holds the build slot. Supply one complete, trusted bundle."""
    if len(units) >= 128 or sum(map(len, units.values())) >= 32 << 20:
        raise Capped("input size")
    failure = sorted((name, 1, UNKNOWN) for name in units)
    if (getattr(pycparser, '__version__', None) != '3.12'
            or any(not re.fullmatch(r'[\w.-]+\.[ch]', n) for n in units)
            or len({n.casefold() for n in units}) != len(units)):
        return failure
    hits, results, exports = set(), [], set()
    roots = sorted(n for n in units if n.endswith('.c')) or sorted(units)
    try:
        if not pinned():
            return failure
        with tempfile.TemporaryDirectory(prefix='a1-forms-') as folder:
            directory = Path(folder)
            for name, data in units.items():
                (directory/name).write_bytes(data)
            for root in roots:
                source = preprocess(directory, root, units, hits)
                if source is None:
                    continue
                text, last = source
                try:
                    unit = Unit(root, units, hits)
                    tree = parse(text, root, unit.trailing_align)
                except cp.ParseError as error:
                    m = re.match(r'([^:]+):(\d+):(\d+):', str(error))
                    if m and m[1] in units:
                        hits.add((m[1], int(m[2]), UNKNOWN))
                    else:
                        hits.add((*last, UNKNOWN))
                    continue
                unit.visit(tree)
                results.append(unit)
                exports.update(unit.exports)
    except (OSError, UnicodeError, subprocess.TimeoutExpired):
        return failure
    for unit in results:
        for node, kind in unit.uses:
            if node.name not in unit.defined and (kind == 'extern' or node.name in exports):
                unit.flag(node, DATA)
    return sorted(hits)


def check(units):
    """Print diagnostics for the bundle mapping and return its exit status."""
    hits = scan(units)
    for file, line, form in hits:
        print(f"{file}:{line}: {form}")
    return int(bool(hits))


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("files", nargs="+", type=Path)
    args = parser.parse_args(argv)
    try:
        units = {}
        total = 0
        if len(args.files) >= 128:
            raise Capped("input files")
        for path in args.files:
            if path.suffix not in (".c", ".h") or path.name in units:
                raise ValueError("expected distinct .c or .h names")
            with path.open("rb") as stream:
                data = stream.read((32 << 20) - total)
            total += len(data)
            if total >= 32 << 20:
                raise Capped("input bytes")
            units[path.name] = data
        return check(units)
    except (Capped, RecursionError) as error:
        print("CAPPED", error, file=sys.stderr)
        return 2
    except (OSError, ValueError) as error:
        print("INCOMPLETE", error, file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
