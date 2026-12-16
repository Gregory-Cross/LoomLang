"""Conservative, token-based guard and reporter inventory for staged Loom OCaml."""

from __future__ import annotations

from bisect import bisect_right
from collections import Counter, defaultdict, deque
from dataclasses import dataclass, field
import hashlib
from pathlib import Path
import re

import compiler_tree
from compiler_tree import STATE_LIMIT as MAX_STATES, StateLimit, check_state_count


MAX_FILE_BYTES = 2_000_000
IMPLEMENTATIONS = (
    "admission.ml", "arithmetic.ml", "core.ml", "driver.ml", "json.ml",
    "json_in.ml", "nat.ml", "probe_switch.ml", "program.ml", "resolved_graph.ml",
)
INTERFACES = tuple(
    name + "i" for name in IMPLEMENTATIONS if name not in {"driver.ml", "probe_switch.ml"}
)
GUARD = "Probe_switch.Guard.test"
RELATIONS = {"Eq", "Ne", "Lt", "Le", "Gt", "Ge"}
GUARD_RELATIONS = RELATIONS | {f"Probe_switch.Guard.{relation}" for relation in RELATIONS}
SORTS = {"Int", "Byte", "Text", "Bool", "Natural", "Octets", "Optional_text", "Optional_int", "Optional_bool"}
GUARD_SORTS = SORTS | {f"Probe_switch.Guard.{sort}" for sort in SORTS}
COMPARISONS = {"=", "<>", "<", ">", "<=", ">=", "==", "!="}
PREDICATES = re.compile(
    r"(?:^|\.)(equal|compare|mem|memq|mem_assoc|mem_assq|for_all|for_all2|"
    r"exists|exists2|starts_with|ends_with|is_empty|is_some|is_none|"
    r"find|find_opt|find_map|assoc|assoc_opt|assq|assq_opt|nth_opt)$"
)
ACCESS = re.compile(
    r"(?:^|\.)(sub|blit|blit_string|length|nth|nth_opt|hd|tl|get|get_uint8|"
    r"unsafe_get|unsafe_sub|unsafe_blit|find|find_opt|find_map|assoc|assoc_opt|assq|"
    r"assq_opt|mem|memq|mem_assoc|mem_assq|split_on_char|split_on_chars|to_seq|"
    r"of_seq|to_list|of_list|take|drop|init|map|map2|mapi|iter|iteri|iteri2|"
    r"flat_map|concat_map|filter|filter_map|filteri|fold_left|fold_left2|fold_right|"
    r"fold_right2|rev|rev_map|sort|stable_sort|for_all|for_all2|exists|exists2|"
    r"equal|compare|starts_with|ends_with|index|index_opt|rindex|rindex_opt|"
    r"bindings|keys|values|elements|parse|decode|decode_decimal|copy|trim|"
    r"lowercase_ascii|uppercase_ascii|hash|input|input_byte|input_char|really_input)$"
)
TRAVERSAL_MODULES = {
    "Array", "ArrayLabels", "Bytes", "BytesLabels", "List", "ListLabels", "Seq",
    "String", "StringLabels", "Map", "Hashtbl", "Option", "Obj", "Queue", "Stack",
    "Set", "Buffer", "Stdlib", "Json_in", "Nat", "Core", "Resolved_graph", "Program",
}
SINKS = {
    "Probe_switch.admission_step", "Probe_switch.program_step", "Probe_switch.site",
    "Probe_switch.trace", "Probe_switch.read", "Probe_switch.step", "diag",
    "prerr_endline", "Printf.eprintf", "observe", "observe_check", "report", "fault",
    "pre_read", "pre_entry_read", "use_value",
}
SITE_PROJECTORS = {
    "site_value", "Intake_site.read_at", "Intake_site.arm", "Intake_site.scan",
    "Intake_site.rejected", "Intake_site.scan_predicate", "Intake_site.scan_indexed",
    "Intake_site.scan_fold", "Intake_site.scan_two", "Intake_site.optional_use",
}
KEYWORDS = set(("and as assert begin class constraint do done downto else end exception "
                "external false for fun function functor if in include inherit initializer "
                "lazy let match method module mutable new nonrec object of open or private "
                "rec sig struct then to true try type val virtual when while with").split())
TOKEN = re.compile(
    r"(?P<space>\s+)|(?P<comment>\(\*)|(?P<quoted>\{(?P<quote>[a-z_]*)\|)|"
    r'(?P<string>"(?:[^"\\]|\\[\s\S])*")|'
    r"(?P<char>'(?:[^'\\\n]|\\(?:[0-9]{3}|x[0-9A-Fa-f]{2}|o[0-7]{3}|[^\n]))')|"
    r"(?P<typevar>'[A-Za-z_][\w']*)|"
    r"(?P<name>(?:[A-Z][\w']*\.)*[A-Za-z_][\w']*)|"
    r"(?P<number>[0-9][\w]*(?:\.[0-9_]+)?(?:[eE][-+]?[0-9_]+)?)|"
    r"(?P<special>\[\||\|\]|->|::|:=|<-|;;|\.\.)|"
    r"(?P<op>[!$%&*+\-/:<=>?@^|~]+)|(?P<punct>[()\[\]{},.;`#])"
)
COMMENT_FRAGMENT = re.compile(r'\(\*|\*\)|"(?:[^"\\]|\\[\s\S])*"')
OPEN = {"(": ")", "[": "]", "[|": "|]", "{": "}",
        "begin": "end", "struct": "end", "sig": "end", "object": "end"}
CLOSE = set(OPEN.values())


class ScanError(ValueError):
    pass


def reachable_count(start, successors, state_counts=None):
    """Count distinct reachable states and refuse before reaching the bound."""
    seen = {start}
    queue = deque([start])
    while queue:
        for _, target in successors(queue.popleft()):
            if target in seen:
                continue
            if len(seen) + 1 >= MAX_STATES:
                raise StateLimit("reporter_search", len(seen) + 1)
            seen.add(target)
            queue.append(target)
    check_state_count(state_counts, "reporter_search", len(seen))
    return len(seen)


@dataclass(slots=True)
class Token:
    text: str
    kind: str
    line: int
    column: int
    probe: bool
    parent: int = -1
    mate: int = -1


@dataclass(slots=True)
class Binding:
    start: int
    eq: int
    end: int
    scope_end: int
    name: str
    module: str
    alias: str | None
    local: bool
    recursive: bool
    parameters: frozenset[str]
    direct: list[tuple[int, str]] = field(default_factory=list)
    calls: list[tuple[int, tuple[str, int]]] = field(default_factory=list)


@dataclass(slots=True)
class Unit:
    name: str
    digest: str
    tokens: list[Token]
    lines: list[str]
    bindings: list[Binding] = field(default_factory=list)
    names: dict[str, list[int]] = field(default_factory=lambda: defaultdict(list))
    module_aliases: dict[str, str] = field(default_factory=dict)
    unresolved_occurrences: list[tuple[int, int]] = field(default_factory=list)
    typed_counts: tuple[int, ...] = ()
    active_digest: str | None = None
    ordinary_guards: set[int] = field(default_factory=set)
    typed_calls: set[int] = field(default_factory=set)
    consumers: dict[int, set[tuple[str, str]]] = field(default_factory=dict)
    consumer_open: dict[int, str] = field(default_factory=dict)
    guard_providers: list[str] = field(default_factory=list)
    non_comparisons: set[int] = field(default_factory=set)
    reporter: dict[int, str] = field(default_factory=dict)
    accepted: dict[int, int] = field(default_factory=dict)
    owner: dict[int, int] = field(default_factory=dict)
    lexical_shadows: dict[str, list[tuple[int, int]]] = field(default_factory=lambda: defaultdict(list))

    def text(self, index: int) -> str:
        return self.tokens[index].text if 0 <= index < len(self.tokens) else ""

    def src(self, index: int) -> dict:
        token = self.tokens[index]
        return {**self.location(index), "source": self.lines[token.line - 1].strip()}

    def location(self, index: int) -> dict:
        token = self.tokens[index]
        return {"file": self.name, "line": token.line, "column": token.column, "token": token.text}

    def siblings(self, start: int, end: int):
        index = start
        while index < end:
            yield index
            mate = self.tokens[index].mate
            index = mate + 1 if mate > index else index + 1


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def read_bytes(path: Path) -> bytes:
    with path.open("rb") as file:
        data = file.read(MAX_FILE_BYTES + 1)
    if len(data) > MAX_FILE_BYTES:
        raise ScanError(f"CAPPED file bytes for {path}")
    return data


def lex(name: str, data: bytes, tokens_before: int = 0, *, state_counts=None) -> Unit:
    source = data.decode("utf-8")
    tokens = []
    pairs = []
    probe_depth = 0
    offset = 0
    line = 1
    column = 1

    def refuse(message):
        check_state_count(state_counts, "source_tokens", tokens_before + len(tokens))
        raise ScanError(message)

    while offset < len(source):
        match = TOKEN.match(source, offset)
        if not match:
            refuse(f"{name}:{line}:{column} unsupported token {source[offset:offset+24]!r}")
        kind = match.lastgroup
        end = match.end()
        if kind == "comment":
            depth = 1
            for frag in COMMENT_FRAGMENT.finditer(source, end):
                depth += (frag[0] == "(*") - (frag[0] == "*)")
                if not depth:
                    end = frag.end()
                    break
            else:
                refuse(f"{name}:{line}:{column} unclosed comment")
            comment = source[offset + 2:end - 2].strip()
            if comment == "probe only":
                probe_depth += 1
            if comment == "end probe only":
                probe_depth -= 1
                if probe_depth < 0:
                    refuse(f"{name}:{line}:{column} unmatched probe-only marker")
        elif kind == "quoted":
            close = "|" + match["quote"] + "}"
            found = source.find(close, end)
            if found < 0:
                refuse(f"{name}:{line}:{column} unclosed quoted string")
            end = found + len(close)
            kind = "string"
        value = source[offset:end]
        if kind not in {"space", "comment"}:
            aggregate = tokens_before + len(tokens) + 1
            if aggregate >= MAX_STATES:
                raise StateLimit("source_tokens", aggregate, name)
            token = Token(value, kind, line, column, bool(probe_depth))
            token.parent = pairs[-1] if pairs else -1
            index = len(tokens)
            tokens.append(token)
            if value in OPEN:
                pairs.append(index)
            elif value in CLOSE:
                if not pairs or OPEN[tokens[pairs[-1]].text] != value:
                    refuse(f"{name}:{line}:{column} mismatched delimiter {value!r}")
                opener = pairs.pop()
                token.mate = opener
                token.parent = tokens[opener].parent
                tokens[opener].mate = index
        newlines = value.count("\n")
        if newlines:
            line += newlines
            column = len(value) - value.rfind("\n")
        else:
            column += len(value)
        offset = end
    if pairs or probe_depth:
        refuse(f"{name} unclosed delimiter or probe-only marker")
    return Unit(name, sha(data), tokens, source.splitlines())


def binding_index(unit: Unit) -> None:
    tokens = unit.tokens
    # Nested local lets pair with `in` at the same delimiter level. A new
    # section declaration or closing delimiter bounds unmatched module lets.
    local_open: dict[int, list[int]] = defaultdict(list)
    ends = {}
    declarations = defaultdict(list)
    section_starts = {"let", "type", "module", "exception", "external", "open", "include"}
    for index, token in enumerate(tokens):
        if token.column == 1 and token.text in section_starts:
            declarations[token.parent].append(index)
        if token.text == "let" and unit.text(index - 1) not in {"module", "open", "and"}:
            local_open[token.parent].append(index)
        elif token.text == "in" and local_open[token.parent]:
            ends[local_open[token.parent].pop()] = index

    module_at = {}
    for index, token in enumerate(tokens):
        if token.text != "module" or unit.text(index - 1) == "let":
            continue
        name = unit.text(index + 1)
        if not name or not name[0].isupper():
            continue
        enclosing_end = tokens[token.parent].mate if token.parent >= 0 else len(tokens)
        for point in unit.siblings(index + 2, enclosing_end):
            if unit.text(point) in section_starts:
                break
            if unit.text(point) == "=":
                unit.non_comparisons.add(point)
                target = unit.text(point + 1)
                if target == "struct":
                    module_at[point + 1] = name
                elif target and target[0].isupper():
                    unit.module_aliases[name] = target
                break

    for index, token in enumerate(tokens):
        term = token.text
        if term not in {"let", "and", "type", "module", "external"}:
            continue
        if unit.text(index + 1) in {"module", "open", "exception"}:
            continue
        cursor = index + 1
        recursive = unit.text(cursor) == "rec"
        if unit.text(cursor) in {"rec", "nonrec"}:
            cursor += 1
        name = unit.text(cursor)
        parent_end = tokens[token.parent].mate if token.parent >= 0 else len(tokens)
        end = ends.get(index, parent_end)
        for part in unit.siblings(cursor, end):
            current = unit.text(part)
            if current in {"in", ";;", "->", "then", "do", "with", "let", "type", "module", "end"}:
                break
            if current != "=":
                continue
            unit.non_comparisons.add(part)
            if term not in {"let", "and"} or tokens[cursor].kind != "name" or name in KEYWORDS:
                break
            if index not in ends:
                peers = declarations[token.parent]
                after = bisect_right(peers, index)
                if after < len(peers):
                    end = min(end, peers[after])
            tail = list(unit.siblings(part + 1, end)) if end - part < 20 else []
            alias = tokens[tail[0]].text if part == cursor + 1 and len(tail) == 1 else None
            parent = token.parent
            while parent >= 0 and parent not in module_at:
                parent = tokens[parent].parent
            module = module_at.get(parent, "")
            # A local function inside a parenthesized arm cannot escape it.
            # Nearest preceding definitions take precedence in that interval.
            parameters = frozenset(tokens[k].text for k in range(cursor + 1, part)
                                   if tokens[k].kind == "name" and tokens[k].text[0].islower() and
                                   tokens[k].text not in KEYWORDS and unit.text(k - 1) != ":")
            binding = Binding(index, part, end, parent_end, name, module, alias, index in ends,
                              recursive, parameters)
            unit.names[name].append(len(unit.bindings))
            if module:
                unit.names[f"{module}.{name}"].append(len(unit.bindings))
            unit.bindings.append(binding)
            break

    for index, token in enumerate(tokens):
        if token.text != "=" or token.parent < 0 or unit.text(token.parent) != "{":
            continue
        previous = index - 1
        if tokens[previous].kind == "name" and unit.text(previous - 1) in {"{", ";", "with"}:
            unit.non_comparisons.add(index)

    for binding in unit.bindings:
        if unit.text(binding.start) == "and":
            continue
        # A following binding at the same depth is not part of this initializer
        # when the source gives a matching `in` only to the last `and` binding.
        for index in unit.siblings(binding.eq + 1, binding.end):
            if unit.text(index) in {"and", ";;"}:
                binding.end = index
                break
        for name in binding.parameters:
            unit.lexical_shadows[name].append((binding.eq + 1, binding.end))

    begins = defaultdict(list)
    for number, binding in enumerate(unit.bindings):
        begins[binding.eq + 1].append(number)
    active = []
    for index in range(len(tokens)):
        while active and unit.bindings[active[-1]].end <= index:
            active.pop()
        active.extend(begins.get(index, []))
        if active:
            unit.owner[index] = active[-1]
    for binding in unit.bindings:
        # Module-level definitions persist. A nested local binding cannot be a
        # candidate for a reporter in a sibling declaration's initializer.
        owner = unit.owner.get(binding.start)
        if binding.local and owner is not None:
            binding.scope_end = min(binding.scope_end, unit.bindings[owner].end)


def strip(unit: Unit, start: int, end: int) -> tuple[int, int]:
    while start < end and unit.text(start) in {"(", "begin"} and unit.tokens[start].mate == end - 1:
        start += 1
        end -= 1
    return start, end


def atom_end(unit: Unit, start: int) -> int:
    if unit.text(start) in OPEN:
        return unit.tokens[start].mate + 1
    return start + 1 if 0 <= start < len(unit.tokens) else start


def sink(unit: Unit, index: int) -> bool:
    return unit.text(index) in SINKS


def reporter_index(unit: Unit) -> None:
    tokens = unit.tokens
    for index, token in enumerate(tokens):
        if token.probe:
            unit.reporter[index] = "probe-only region"
        callee = token.text
        if callee in SITE_PROJECTORS and unit.text(index + 1).isdigit():
            begin = index + 2
            end = atom_end(unit, begin)
            if callee == "Intake_site.scan_two":
                end = atom_end(unit, end)
            for point in range(begin, end):
                unit.reporter[point] = "generated projection or arm callback"
        if callee == "observe" and unit.text(index - 1) == "~" and unit.text(index + 1) == ":":
            begin = index + 2
            for point in range(begin, atom_end(unit, begin)):
                unit.reporter[point] = "observer callback"
        if not sink(unit, index):
            continue
        if index == 0 or unit.text(index - 1) in {"let", "rec", "~", "?"}:
            continue
        if callee in {"report", "diag"} and unit.text(index + 1) not in {"[", "("}:
            continue
        # These are the direct invocation argument expressions, stopping before
        # a peer expression or the enclosing OCaml delimiter.
        parent = token.parent
        enclosing_end = tokens[parent].mate if parent >= 0 else len(tokens)
        for point in unit.siblings(index + 1, enclosing_end):
            if unit.text(point) in {";", "in", "let", "then", "else", "with", "|", "->", ",", "end"}:
                break
            for arg in range(point, atom_end(unit, point)):
                unit.reporter[arg] = f"argument of {callee}"


def guard_index(unit: Unit) -> list[dict]:
    out = []
    for index, token in enumerate(unit.tokens):
        if token.text != GUARD or index in unit.ordinary_guards:
            continue
        site, sort, relation = (unit.text(index + n) for n in (1, 2, 3))
        left = index + 4
        right = atom_end(unit, left)
        # Only the closed constructor API with two explicit operand expressions
        # qualifies. Nested tests and accesses are still inspected independently.
        valid_site = (site.startswith(('"', "{|")) or
                      (re.fullmatch(r"[a-z_][A-Za-z0-9_']*", site) and site not in KEYWORDS))
        if (not valid_site or sort not in GUARD_SORTS or relation not in GUARD_RELATIONS or
                unit.text(left) != "(" or unit.text(right) != "("):
            out.append({"kind": "unrecognized-guard-call", **unit.src(index)})
            continue
        unit.accepted[index] = atom_end(unit, right)
    return out


def is_predicate(value: str) -> bool:
    return value == "compare" or ("." in value and bool(PREDICATES.search(value)))


def primitive(unit: Unit, index: int) -> bool:
    name = unit.text(index)
    return ((name in COMPARISONS and index not in unit.non_comparisons) or is_predicate(name))


def field_access(unit: Unit, index: int) -> str | None:
    token = unit.text(index)
    if token not in {".", "!"}:
        return None
    if token == "!":
        return "mutable cell dereference"
    following = unit.text(index + 1)
    if following in {"(", "[", "{"}:
        return "indexed access"
    if following and unit.tokens[index + 1].kind == "name":
        return f"record field {following}"
    return None


def access(unit: Unit, index: int) -> str | None:
    name = unit.text(index)
    field = field_access(unit, index)
    if field:
        return field
    if "." not in name:
        return None
    root = name.split(".", 1)[0]
    module = unit.module_aliases.get(root, root)
    if module == "Obj":
        return f"{name} reflective operation"
    if module == "Digest" and name.rsplit(".", 1)[-1] in {"string", "bytes", "substring", "subbytes", "channel"}:
        return f"{name} access or traversal"
    if (module in TRAVERSAL_MODULES or module.split(".")[0] in TRAVERSAL_MODULES) and ACCESS.search(name):
        return f"{name} access or traversal"
    return None


def declaration_reference(unit: Unit, index: int) -> bool:
    return unit.text(index - 1) in {"let", "rec", "and", "module", "type", "external", "val", "~", "?", "."}


def resolve(units: dict[str, Unit], unit: Unit, index: int) -> tuple[str, int] | None:
    name = unit.text(index)
    if declaration_reference(unit, index) or name in KEYWORDS:
        return None
    module, dot, local = name.partition(".")
    if not dot or name in unit.names:
        for binding_index in reversed(unit.names.get(name, [])):
            binding = unit.bindings[binding_index]
            earliest = binding.eq + 1 if binding.recursive else binding.end + int(binding.local)
            if index >= earliest and binding.start < index < binding.scope_end and not any(
                    binding.start < start <= index < end for start, end in unit.lexical_shadows.get(name, [])):
                return unit.name, binding_index
        return None
    target = units.get(unit.module_aliases.get(module, module).lower() + ".ml")
    if target:
        for binding_index in reversed(target.names.get(local, [])):
            binding = target.bindings[binding_index]
            if target.tokens[binding.start].parent == -1 or binding.module:
                return target.name, binding_index
    return None


def expand_module_aliases(unit: Unit, state_counts=None) -> None:
    aliases = unit.module_aliases.copy()
    for name, target in aliases.items():
        seen = {name}
        while target in aliases and target not in seen:
            seen.add(target)
            if len(seen) >= MAX_STATES:
                raise StateLimit("module_alias_chain", len(seen), unit.name)
            target = aliases[target]
        check_state_count(state_counts, "module_alias_chain", len(seen))
        if target in seen:
            continue  # `module String = String` reaches the outer binding.
        unit.module_aliases[name] = target


def graph_index(units: dict[str, Unit]) -> None:
    # Assign a token to the innermost initializer. Captured values' earlier
    # initializers do not become effects of a reporter simply by being named.
    for unit in units.values():
        bindings = unit.bindings
        for index, token in enumerate(unit.tokens):
            owner = unit.owner.get(index)
            if owner is None:
                continue
            binding = bindings[owner]
            effect = access(unit, index)
            if effect:
                binding.direct.append((index, effect))
            if token.text in {"match", "function"} and not any(
                    detail == "structural pattern dispatch" for _, detail in binding.direct):
                binding.direct.append((index, "structural pattern dispatch"))
            destination = resolve(units, unit, index)
            if destination is None:
                continue
            other = units[destination[0]].bindings[destination[1]]
            if (other.alias or other.eq > other.start + 2 or
                    units[destination[0]].text(other.eq + 1) in {"fun", "function"}):
                binding.calls.append((index, destination))
        for binding_id, binding in enumerate(bindings):
            parent = unit.owner.get(binding.start)
            if (parent is not None and binding.eq == binding.start + 2 and
                    unit.text(binding.eq + 1) not in {"fun", "function"}):
                bindings[parent].calls.append((binding.start, (unit.name, binding_id)))


def projected_expression(unit: Unit, start: int, end: int) -> tuple[int, int]:
    """Peel the staged wrappers that return their semantic argument unchanged."""
    while start < end:
        start, end = strip(unit, start, end)
        if unit.text(start) == "not" and unit.text(start + 1) == "(" and atom_end(unit, start + 1) == end:
            start += 1
            continue
        if unit.text(start) in {"site_value", "Intake_site.read_at"} and unit.text(start + 1).isdigit():
            value = atom_end(unit, start + 2)
            if value < end and atom_end(unit, value) == end:
                start = value
                continue
        if unit.text(start) == "let" and unit.text(start + 1) == "(" and unit.text(start + 2) == ")":
            if unit.text(start + 3) == "=" and unit.text(start + 4) in {"site_arm", "Intake_site.arm"}:
                body = next((point for point in unit.siblings(start + 5, end) if unit.text(point) == "in"), end)
                if body + 1 < end:
                    start = body + 1
                    continue
        return start, end
    return start, end


def parts(unit: Unit, start: int, end: int):
    """Return leaves of the short-circuit portion of a delimited expression."""
    pending = [(start, end)]
    while pending:
        left, right = projected_expression(unit, *pending.pop())
        if left >= right:
            continue
        separators = [index for index in unit.siblings(left, right) if unit.text(index) in {"&&", "||", "&", "or"}]
        if separators:
            ranges = zip([left] + [point + 1 for point in separators], separators + [right], strict=True)
            pending.extend(reversed(list(ranges)))
        else:
            yield left, right


def condition_ranges(unit: Unit):
    tokens = unit.tokens
    waiting = defaultdict(list)
    closes = {"then": "if", "do": "while", "->": "when"}
    for index, token in enumerate(tokens):
        if token.text in {"if", "while", "when"}:
            waiting[(token.parent, token.text)].append(index + 1)
        elif token.text in closes:
            candidates = waiting[(token.parent, closes[token.text])]
            if candidates:
                yield candidates.pop(), index


def guard_findings(unit: Unit) -> list[dict]:
    out = guard_index(unit)
    tokens = unit.tokens
    for index, token in enumerate(tokens):
        if token.probe:
            continue
        if primitive(unit, index):
            out.append({"kind": "uncovered-primitive", **unit.src(index)})
        if token.text == "match":
            out.append({"kind": "uncovered-pattern-selector", **unit.src(index)})
        if token.text == "function" and index not in unit.reporter:
            out.append({"kind": "uncovered-pattern-selector", **unit.src(index)})
        if token.text not in {"->", "&&", "||", "&", "or"}:
            continue
        if token.text == "->":
            # A case headed by a literal/constructor/tuple or list may decide
            # by multiple pattern tests before its expression can run.
            cursor = index - 1
            while cursor >= 0 and tokens[cursor].parent == token.parent:
                if unit.text(cursor) in {"|", "function", "with"}:
                    start = cursor + 1
                    if start < index:
                        out.append({"kind": "uncovered-pattern-arm", **unit.src(start)})
                        for point in range(start, index):
                            piece = tokens[point]
                            if piece.text == "when":
                                break
                            if (piece.kind in {"string", "char", "number"} or piece.text in {"::", "true", "false"} or
                                    (piece.text == "[" and unit.text(point + 1) == "]") or
                                    (piece.kind == "name" and piece.text[0].isupper())):
                                out.append({"kind": "uncovered-pattern-test", **unit.src(point)})
                    break
                if unit.text(cursor) in {"fun", "let", "in", "=", ";", "->", "then", "else"}:
                    break
                mate = tokens[cursor].mate
                cursor = mate - 1 if 0 <= mate < cursor else cursor - 1
        else:
            # Assign each short-circuit operator both nearest atom spans. An
            # atom can include a complete parenthesized nested decision.
            parent = token.parent
            start = parent + 1
            end = tokens[parent].mate if parent >= 0 else len(tokens)
            boundaries = {";", ",", "=", "in", "then", "else", "do", "->", "with", "|", "when",
                          "fun", "if", "while", "&&", "||", "&", "or", "let", "and"}
            # Equalities that are expressions are part of their respective atom.
            def boundary(i):
                return unit.text(i) in boundaries and (unit.text(i) != "=" or i in unit.non_comparisons)

            left = index - 1
            while left >= start and not boundary(left):
                mate = tokens[left].mate
                left = mate - 1 if 0 <= mate < left else left - 1
            right = next((i for i in unit.siblings(index + 1, end) if boundary(i)), end)
            for side, bounds in (("left", (left + 1, index)), ("right", (index + 1, right))):
                for lo, hi in parts(unit, *bounds):
                    if unit.accepted.get(lo) == hi:
                        continue
                    anchor = next((i for i in unit.siblings(lo, hi) if primitive(unit, i)), lo)
                    out.append({"kind": "uncovered-short-circuit-operand", "side": side,
                                "operator": unit.src(index), **unit.src(anchor)})
    for start, end in condition_ranges(unit):
        if all(token.probe for token in tokens[start:end]):
            continue
        for lo, hi in parts(unit, start, end):
            if unit.accepted.get(lo) == hi or any(primitive(unit, i) for i in range(lo, hi)):
                continue
            out.append({"kind": "unclassified-condition", **unit.src(lo)})
    return out


def uncovered_helper_calls(units: dict[str, Unit], comparisons: list[dict], state_counts=None) -> list[dict]:
    owners = {}
    for unit in units.values():
        owners[unit.name] = {(token.line, token.column): unit.owner[index]
                             for index, token in enumerate(unit.tokens) if index in unit.owner}
    uncovered = defaultdict(list)
    for row in comparisons:
        if row["kind"] != "uncovered-primitive":
            continue
        point = owners[row["file"]].get((row["line"], row["column"]))
        if point is not None:
            key = row["file"], point
            uncovered[key].append({name: row[name] for name in ("file", "line", "column", "token")})
    findings = []
    for unit in units.values():
        for index, token in enumerate(unit.tokens):
            if token.probe or token.kind != "name":
                continue
            destination = resolve(units, unit, index)
            if destination not in uncovered:
                continue
            binding = units[destination[0]].bindings[destination[1]]
            if binding.eq <= binding.start + 2 or unit.text(index + 1) in {"in", ";", ")", "", "->", "then", "else"}:
                continue
            # Report the call and its uncovered primitives with distinct locations.
            # The token method establishes candidate calls even when a helper
            # returns a composition whose earlier branch may suppress a comparison.
            findings.append({"kind": "uncovered-comparison-helper-call", **unit.src(index),
                             "comparison_sites": uncovered[destination]})
            if len(findings) >= MAX_STATES:
                raise StateLimit("helper_findings", len(findings))
    check_state_count(state_counts, "helper_findings", len(findings))
    return findings


def reporter_findings(units: dict[str, Unit], unit: Unit, state_counts=None) -> tuple[list[dict], int]:
    out = []
    explored = 0
    roots = defaultdict(list)

    def emit(row):
        check_state_count(state_counts, "reporter_findings", len(out) + 1, unit.name)
        out.append(row)

    for index, reason in unit.reporter.items():
        effect = access(unit, index)
        if effect:
            emit({"kind": "reporter-access", "access": effect, "reporter": reason, **unit.src(index)})
        destination = resolve(units, unit, index)
        if destination is None:
            name = unit.text(index)
            shadows = unit.lexical_shadows.get(name, [])
            start = unit.text(index - 1) in {"(", "[", ",", "=", "->", ";", "then", "else", "in"}
            next_index = index + 1
            argument = unit.text(next_index) == "(" or (next_index < len(unit.tokens) and
                       unit.tokens[next_index].kind in {"name", "string", "number", "char"} and
                       unit.text(next_index) not in KEYWORDS)
            if start and argument and any(lo <= index < hi for lo, hi in shadows):
                emit({"kind": "reporter-dynamic-callee", "reporter": reason, **unit.src(index)})
            continue
        callee = units[destination[0]].bindings[destination[1]]
        if callee.alias or callee.eq > callee.start + 2 or units[destination[0]].text(callee.eq + 1) in {"fun", "function"}:
            roots[destination].append(index)

    lost_values, explored_value_uses = reporter_only_bindings(units, unit, state_counts)
    explored += explored_value_uses
    for definition, sites in lost_values.items():
        roots[definition].extend(sites)

    for root, sites in roots.items():
        predecessors = {root: None}
        effects = []

        def successors(state):
            filename, binding_index = state
            current = units[filename]
            binding = current.bindings[binding_index]
            effects.extend((state, point, effect) for point, effect in binding.direct)
            for location, target in binding.calls:
                if target not in predecessors:
                    predecessors[target] = state, location
                    yield location, target

        explored += reachable_count(root, successors, state_counts)
        check_state_count(state_counts, "reporter_unit_states", explored, unit.name)
        for target, location, effect in effects:
            path = [units[target[0]].location(location)]
            current = target
            while predecessors[current] is not None:
                parent, point = predecessors[current]
                path.append(units[parent[0]].location(point))
                current = parent
            for point in sorted(set(sites)):
                if effect == "structural pattern dispatch":
                    kind = "reporter-callee-pattern"
                elif root in lost_values:
                    kind = "reporter-only-binding-access"
                else:
                    kind = "reporter-callee-access"
                emit({"kind": kind, "access": effect,
                      "path": list(reversed(path)), "reporter": unit.reporter.get(point, "reporter-only value"),
                      **unit.src(point)})

    tokens = unit.tokens
    for index in unit.reporter:
        if unit.text(index) not in {"fun", "let"}:
            continue
        start = index + 1
        if unit.text(start) != "(":
            continue
        end = atom_end(unit, start)
        pattern = [point for point in range(start, end) if unit.text(point) == ","]
        if not pattern:
            continue
        # Aggregate destructuring in a reporter is an access even in the absence
        # of an accessor call. Report the bound fields used by the diagnostic.
        delimiter = "->" if unit.text(index) == "fun" else "="
        needle = next((point for point in unit.siblings(end, len(tokens))
                       if unit.text(point) == delimiter), None)
        if needle is None:
            continue
        scope_end = tokens[tokens[index].parent].mate if tokens[index].parent >= 0 else len(tokens)
        sinks = []
        for point in range(needle + 1, scope_end):
            if point not in unit.reporter:
                break
            if sink(unit, point) and unit.text(point + 1) in {"[", "("}:
                sinks.append((point + 1, atom_end(unit, point + 1)))
        for point in range(start, end):
            if (tokens[point].kind != "name" or not unit.text(point)[0].islower() or
                    unit.text(point) in KEYWORDS or unit.text(point - 1) == "as"):
                continue
            if any(unit.text(used) == unit.text(point) for lo, hi in sinks for used in range(lo, hi)):
                emit({"kind": "reporter-pattern-projection", "binding": unit.text(point),
                      "reporter": unit.reporter[index], **unit.src(point)})
    check_state_count(state_counts, "reporter_unit_states", explored, unit.name)
    return out, explored


def reporter_only_bindings(units: dict[str, Unit], unit: Unit, state_counts=None) -> tuple[dict, int]:
    """Find value initializers used only by instrumentation or another alias."""
    uses = defaultdict(list)
    for index, token in enumerate(unit.tokens):
        # Qualified use and opaque export paths are outside this local proof.
        if token.kind == "name" and "." not in token.text:
            candidate = resolve(units, unit, index)
            if candidate is not None:
                uses[candidate].append(index)
    lost = {}
    explored = 0
    for binding_id, binding in enumerate(unit.bindings):
        if not binding.local or binding.parameters or not (binding.direct or binding.calls):
            continue
        if unit.text(binding.eq + 1) in {"fun", "function"}:
            continue
        start = unit.name, binding_id
        diagnostic_uses = set()
        semantic_uses = set()

        def successors(state):
            for use in uses[state]:
                if use in unit.reporter:
                    diagnostic_uses.add(use)
                    continue
                owner = unit.owner.get(use)
                if owner is not None and unit.bindings[owner].alias == unit.text(use):
                    yield use, (unit.name, owner)
                else:
                    semantic_uses.add(use)

        explored += reachable_count(start, successors, state_counts)
        check_state_count(state_counts, "reporter_value_use_states", explored, unit.name)
        if diagnostic_uses and not semantic_uses:
            lost[start] = sorted(diagnostic_uses)
    return lost, explored


def _index_units(inputs: dict[str, bytes], state_counts=None) -> tuple[dict[str, Unit], int]:
    units = {}
    state_count = 0
    for name, raw in inputs.items():
        unit = lex(name, raw, state_count, state_counts=state_counts)
        units[name] = unit
        state_count += len(unit.tokens)
        check_state_count(state_counts, "source_tokens", state_count)
    for unit in units.values():
        binding_index(unit)
        expand_module_aliases(unit, state_counts)
        reporter_index(unit)
    graph_index(units)
    return units, state_count


def _inventory_report(units, state_count, rows, exceptions, state_counts=None):
    reporter_states = 0
    check_state_count(state_counts, "finding_rows", len(rows))
    for name, unit in units.items():
        if name.endswith(".mli"):
            continue
        rows.extend(guard_findings(unit))
        check_state_count(state_counts, "finding_rows", len(rows))
        findings, count = reporter_findings(units, unit, state_counts)
        reporter_states += count
        check_state_count(state_counts, "reporter_states", reporter_states)
        check_state_count(state_counts, "finding_rows", len(rows) + len(findings))
        rows.extend(findings)
    helpers = uncovered_helper_calls(units, rows, state_counts)
    check_state_count(state_counts, "finding_rows", len(rows) + len(helpers))
    rows.extend(helpers)
    leftovers = sorted(rows, key=lambda row: (row["file"], row["line"], row["column"], row["kind"]))
    used = []
    for exception in exceptions:
        key = {field: exception[field] for field in ("file", "line", "column", "kind", "token")}
        if not exception.get("reason") or units[key["file"]].digest != exception["sha256"]:
            raise ScanError(f"allowlist entry requires matching whole-file digest and reason: {key}")
        matches = [i for i, found in enumerate(leftovers) if all(found[field] == value for field, value in key.items())]
        if len(matches) != 1:
            raise ScanError(f"allowlist entry requires one exact finding: {key}; got {len(matches)}")
        used.append({**leftovers.pop(matches[0]), "reason": exception["reason"]})
    report = {"verdict": "uncovered" if leftovers else "covered-by-token-rules",
            "tokens": state_count, "reporter_states": reporter_states,
            "source_sha256": {name: unit.digest for name, unit in units.items()},
            "recognized_guard_calls": sum(len(unit.accepted) for unit in units.values()),
            "recognized_guards": [
                {**unit.src(index), "site": unit.text(index + 1), "sort": unit.text(index + 2),
                 "relation": unit.text(index + 3),
                 "operands": [[unit.location(first), unit.location(unit.tokens[first].mate)]
                              for first in (index + 4, atom_end(unit, index + 4))]}
                for unit in units.values() for index in unit.accepted
            ],
            "findings_by_kind": dict(sorted(Counter(row["kind"] for row in leftovers).items())),
            "allowlisted": used, "findings": leftovers}
    return report


def indexed_inventory(inputs: dict[str, bytes], exceptions=(), ocaml_root=None, *,
                      state_counts=None) -> tuple[dict, dict[str, Unit]]:
    units, state_count = _index_units(inputs, state_counts)
    typed_rows = compiler_tree.findings(inputs, units, ocaml_root, state_counts=state_counts)
    return _inventory_report(units, state_count, typed_rows, exceptions, state_counts), units


def inventory(inputs: dict[str, bytes], exceptions=()) -> dict:
    return indexed_inventory(inputs, exceptions)[0]


def lexical_self_test() -> list[dict]:
    """Exercise token rules on the original standalone lexical fixtures."""
    def lexical_inventory(inputs, exceptions=()):
        units, state_count = _index_units(inputs)
        return _inventory_report(units, state_count, [], exceptions)

    snippets = (
        ("comment and string lookalikes", '''let meaning = "if bad = true then List.length input"
(* let junk = (* nested *) String.sub input 0 1 *)
let true_result = Probe_switch.Guard.test "answer" Bool Eq (true) (true)
''', set(), 1),
        ("guard-call short circuit", '''let f a b =
  if Probe_switch.Guard.test "a" Int Eq (a) (0) &&
     Probe_switch.Guard.test "b" Int Lt (b) (1) then 0 else 1
''', set(), 2),
        ("qualified constructors with a bound site", '''let f operation x y =
  if not (Probe_switch.Guard.test operation Probe_switch.Guard.Text Probe_switch.Guard.Eq (x) (y))
  then 0 else 1
''', set(), 1),
        ("direct extra read", '''let f input =
  (* probe only *)observe "extra" 0 (String.sub input 0 1) true;(* end probe only *)
  input
''', {"reporter-access"}, 0),
        ("renamed helper and function aliases", '''module S = String
module U = S
let shovel = U.sub
let retrieve arg = shovel arg 0 1
let renamed = retrieve
let f input =
  (* probe only *)observe "extra" 0 (renamed input) true;(* end probe only *)
  input
''', {"reporter-callee-access"}, 0),
        ("fresh read in a nested callee initializer", '''let helper a = let count = List.length a in count
let wrapper a = let read_count = helper in read_count a
let f src = (* probe only *)diag [wrapper src];(* end probe only *) src
''', {"reporter-callee-access"}, 0),
        ("precomputed diagnostic-only read", '''let f src =
  let diagnostic = String.sub src 0 1 in
  let another_name = diagnostic in
  (* probe only *)observe "only" 0 another_name true;(* end probe only *) src
''', {"reporter-only-binding-access"}, 0),
        ("stale sibling scope doesn't supply a reporter callee", '''let f xs =
  let renamed xs = List.length xs in renamed xs
let g renamed x =
  (* probe only *)observe "held" 0 renamed true;(* end probe only *) x
''', set(), 0),
        ("hidden short circuit under renamed helper", '''let unrelated a b = a > 0 && not b
let f a b = if unrelated a b then a else 0
''', {"uncovered-primitive", "uncovered-short-circuit-operand", "unclassified-condition",
      "uncovered-comparison-helper-call"}, 0),
        ("pattern guard and hidden conjunct in operand", '''let f a b = match a with
  | Some x when Probe_switch.Guard.test "test" Bool Eq ((x > 1) && b) (true) -> x
  | _ -> 0
''', {"uncovered-pattern-arm", "uncovered-pattern-test", "uncovered-primitive", "uncovered-short-circuit-operand"}, 1),
        ("closed guard rejects arbitrary relation", '''let f l r = Probe_switch.Guard.test "bad" Int comparator (l) (r)
''', {"unrecognized-guard-call"}, 0),
        ("closed guard rejects foreign constructor", '''let f l r = Probe_switch.Guard.test "bad" Other.Int Other.Eq (l) (r)
''', {"unrecognized-guard-call"}, 0),
        ("dynamic reporter callback", '''let reporter get input =
  (* probe only *)observe "unknown" 0 (get input) true;(* end probe only *) input
''', {"reporter-dynamic-callee"}, 0),
        ("callback aliases are checked", '''let find_middle a = List.nth a 1
let renamed = find_middle
let f l = Intake_site.read_at 123 renamed l
''', {"reporter-callee-access"}, 0),
        ("reporter helper case dispatch", '''let describe = function Some _ -> "seen" | None -> "missing"
let f x = (* probe only *)observe "shape" 0 (describe x) true;(* end probe only *) x
''', {"reporter-callee-pattern", "uncovered-pattern-arm", "uncovered-pattern-test",
      "uncovered-pattern-selector"}, 0),
        ("already held scalar", '''let f bs =
  let half = String.sub bs 0 1 in
  (* probe only *)observe "held" 0 half true;(* end probe only *)
  half
''', set(), 0),
    )
    controls = []
    required_payloads = {
        "renamed helper and function aliases": ("reporter-callee-access", "U.sub"),
        "fresh read in a nested callee initializer": ("reporter-callee-access", "List.length"),
        "precomputed diagnostic-only read": ("reporter-only-binding-access", "String.sub"),
        "callback aliases are checked": ("reporter-callee-access", "List.nth"),
        "reporter helper case dispatch": ("reporter-callee-pattern", "function"),
    }
    for name, source, expected, expected_calls in snippets:
        report = lexical_inventory({"control.ml": source.encode("utf-8")})
        actual = set(report["findings_by_kind"])
        required = required_payloads.get(name)
        payload_found = (required is None or any(row["kind"] == required[0] and
                         row["path"][-1]["token"] == required[1] for row in report["findings"]))
        controls.append({"control": name, "expected_kinds": sorted(expected), "actual_kinds": sorted(actual),
                         "expected_guard_calls": expected_calls, "actual_guard_calls": report["recognized_guard_calls"],
                         "pass": (expected <= actual if expected else not actual) and
                         expected_calls == report["recognized_guard_calls"] and payload_found,
                         "required_callee_effect": required, "findings": report["findings"]})
    source = {"control.ml": b"let f x = x = 0\n"}
    entry = {"kind": "uncovered-primitive", "token": "=", "file": "control.ml", "line": 1,
             "column": 13, "sha256": sha(source["control.ml"]), "reason": "fixture-only exact exception"}
    valid = lexical_inventory(source, [entry])
    controls.append({"control": "exact exception only", "pass": len(valid["allowlisted"]) == 1 and not valid["findings"]})
    try:
        lexical_inventory({"control.ml": b"let f x = x = 1\n"}, [entry])
    except ScanError as error:
        controls.append({"control": "stale exception rejected", "pass": "matching whole-file digest" in str(error)})
    else:
        controls.append({"control": "stale exception rejected", "pass": False})
    return controls
