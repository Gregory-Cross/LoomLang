# Early hint only. The assembly reader decides. Use trusted a1_bundle
# inputs for one mode at a time, with the shared build slot held by the
# caller. Each .c is a separate translation unit. Standalone headers are
# roots only in header-only input. GCC markers locate expanded tokens at
# their use, not their definition. System declarations are opaque. This
# is not a C type checker. Unknown bare callees are treated as direct,
# external data requires a declaration or bundle export, and only simple
# child.c field.read receivers qualify. A parse error can end a unit.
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


def parse(text, root):
    class Parser(cp.CParser):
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
            return self.env.get(t.names[0], ('', ()))[1]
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

    def declaration(self, d, role):
        t = self.shape(d.type)
        alias = isinstance(d, a.Typedef)
        if role == 'parameter' and t[:1] == ('FuncDecl',):
            t = ('PtrDecl',) + t
        function = t[:1] == ('FuncDecl',)
        if (alias and role == 'file' and d.name == 'field'
                and self.where(d)[0] == 'child.c' and len(t) == 1
                and isinstance(t[0], a.Struct) and not t[0].name
                and any(self.callback(x) for x in t[0].decls or [])):
            self.exempt.add(t[0])
        if (any(x == 'PtrDecl' and y == 'FuncDecl' for x, y in zip(t, t[1:]))
                and not (role in self.exempt and self.callback(d))):
            self.flag(d, POINTER)
        # The name becomes visible after the declarator, before its initializer.
        self.visit(d.type)
        if d.name and not isinstance(role, (a.Struct, a.Union)):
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
        for _, child in node.children():
            self.visit(child)
        self.env = self.env.parents

    def visit(self, node, role=None):
        self.count += 1
        if self.count >= 500000:
            raise Capped('syntax nodes')
        # Alignment arguments are nodes but are absent from children() in 3.12.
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
            self.visit(node.decl, 'file')
            self.env = self.env.new_child()
            if isinstance(node.decl.type, a.FuncDecl) and node.decl.type.args:
                for param in node.decl.type.args.params:
                    if isinstance(param, a.Decl) and param.name:
                        self.env[param.name] = 'local', self.shape(param.type)
            for old in node.param_decls or []:
                self.visit(old)
            self.visit(node.body)
            self.env = self.env.parents
        elif isinstance(node, (a.Decl, a.Typedef)):
            self.declaration(node, role)
        elif isinstance(node, (a.Struct, a.Union)):
            for attribute in node.attributes or []:
                self.visit(attribute)
            for member in node.decls or []:
                self.visit(member, node)
        elif isinstance(node, a.Typename):
            t = self.shape(node.type)
            if (('PtrDecl', 'FuncDecl') in zip(t, t[1:])
                    or role == 'parameter' and t[:1] == ('FuncDecl',)):
                self.flag(node if node.coord else node.type, POINTER)
            for _, child in node.children():
                self.visit(child)
        elif isinstance(node, a.ParamList):
            self.env = self.env.new_child()
            for param in node.params:
                if not isinstance(param, (a.Typename, a.Decl, a.EllipsisParam)):
                    self.flag(param, UNKNOWN)
                self.visit(param, 'parameter')
            self.env = self.env.parents
        elif isinstance(node, (a.For, a.Compound)):
            self.scoped(node)
        elif isinstance(node, a.StructRef):
            self.visit(node.name)
        elif isinstance(node, a.NamedInitializer):
            for key in node.name:
                if not isinstance(key, a.ID):
                    self.visit(key)
            self.visit(node.expr)
        elif isinstance(node, a.ID):
            kind = self.env.get(node.name, ('unknown', ()))[0]
            if kind in ('unknown', 'extern'):
                self.uses.append((node, kind))
        else:
            if isinstance(node, a.FuncCall):
                if not self.direct(node.name):
                    self.flag(node, POINTER)
            elif isinstance(node, a.Enumerator):
                self.env[node.name] = 'constant', ()
            elif type(node).__name__ not in PLAIN:
                self.flag(node, UNKNOWN)
            for _, child in node.children():
                self.visit(child)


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
                    tree = parse(text, root)
                except cp.ParseError as error:
                    m = re.match(r'([^:]+):(\d+):(\d+):', str(error))
                    if m and m[1] in units:
                        hits.add((m[1], int(m[2]), UNKNOWN))
                    else:
                        hits.add((*last, UNKNOWN))
                    continue
                unit = Unit(root, units, hits)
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
