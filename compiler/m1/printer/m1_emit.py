"""Emit the private M1 translation unit and its source correspondence."""

import re


_SIZE_MAX = (1 << 64) - 1
_WRAPPER = "m1_status m1_program_run(const m1_offer *offer, FILE *records, const char **diagnostic)"


def _require(condition, message):
    if not condition:
        raise ValueError(message)


def _size(value):
    _require(type(value) is int and 0 <= value <= _SIZE_MAX, "outside Windows x64 size_t")
    return f"((size_t){value}ULL)"


def _index(value, count):
    _size(value)
    _require(value < count, "index outside its table")
    return value


def _string(value):
    _require(isinstance(value, str) and "\0" not in value, "expected UTF-8 text without NUL")
    encoded = value.encode("utf-8", errors="strict")
    # Fixed-width octal escapes cannot consume a following digit.
    body = "".join(
        chr(byte) if 32 <= byte <= 126 and byte not in (34, 63, 92) else f"\\{byte:03o}"
        for byte in encoded
    )
    return f'"{body}"'


def _decimal(value):
    _require(type(value) is int and value >= 0, "expected an exact natural")
    return str(value)


class _Source:
    def __init__(self):
        self.parts = []
        self.position = 0
        self.references = []
        self.support = {}

    def write(self, text):
        start = self.position
        self.position += len(text)
        self.parts.append(text)
        return self.span(start)

    def span(self, start):
        return {"start": start, "end": self.position}

    def fields(self, fields, separator):
        spans = {}
        for index, (name, text) in enumerate(fields):
            if index:
                self.write(separator)
            span = self.write(text)
            if name is not None:
                spans[name] = span
        return spans

    def runtime(self, symbol, arguments, context, target="observed", indent="    "):
        start = self.position
        self.write(indent + (f"{target} = " if target else ""))
        token = self.write(symbol)
        self.write("(")
        operand_spans = self.fields(arguments, ", ")
        self.write(");\n")
        self.references.append({
            "symbol": symbol,
            "range": token,
            "statement_range": self.span(start),
            "operands": dict(operand_spans),
            "context": context,
            "intended_provider": {"role": "selected-runtime", "symbol": symbol},
        })
        return operand_spans

    def support_range(self, name, start, obligations):
        self.support[name] = {"range": self.span(start), "obligations": obligations}


def _tables(source, form, labels, profile, root, entry, origin_operands):
    tables = {}
    definitions = []

    def row(fields, trailing=",\n"):
        start = source.position
        source.write("    {")
        spans = source.fields(fields, ", ")
        source.write("}" + trailing)
        return {"range": source.span(start), "fields": spans}

    start = source.position
    source.write("static const m1_definition printed_definitions[] = {\n")
    for d, arity, _, _ in form["defs"]:
        label = labels["definitions"][d]
        parameters = label["parameters"]
        _require(label["id"] == d and len(parameters) == arity, "definition label mismatch")
        formal = [_string(parameter) for parameter in parameters]
        if arity == 1:
            formal.append("NULL")
        item_start = source.position
        source.write("    {")
        fields = source.fields([
            ("label", _string(label["label"])), ("arity", _size(arity)),
        ], ", ")
        source.write(", {")
        fields.update(source.fields([
            ("parameter_0", formal[0]), ("parameter_1", formal[1]),
        ], ", "))
        source.write("}},\n")
        definitions.append({
            "index": d, "label": label["label"], "entry_site": label["entry_site"],
            "parameter_slots": [{"slot": i, "label": p} for i, p in enumerate(parameters)],
            "table_range": source.span(item_start), "table_fields": fields,
        })
    source.write("};\n\n")
    tables["definitions"] = {"range": source.span(start), "count": len(definitions)}

    start = source.position
    source.write("static const m1_origin printed_origins[] = {\n")
    origin_rows = []
    for origin_index, (definition, site, opcode, path) in enumerate(form["origins"]):
        index, label_definition, label_site, occurrence, label = labels["origins"][origin_index]
        _require((index, label_definition, label_site) == (origin_index, definition, site),
                 "origin label index mismatch")
        definition_label = labels["definitions"][definition]
        if site is None:
            _require(origin_index == entry and occurrence == "entry" and
                     label == definition_label["entry_site"], "entry label mismatch")
        else:
            _require(occurrence == definition_label["sites"][_index(site, len(definition_label["sites"]))],
                     "occurrence label mismatch")
        operand, children = origin_operands[origin_index]
        start_row = source.position
        source.write("    {")
        fields = source.fields([
            ("opcode", f"M1_{opcode.upper()}"), ("definition", _size(definition)),
            ("occurrence", _string(occurrence)), ("label", _string(label)),
            ("operand", _size(operand)),
        ], ", ")
        source.write(", {")
        native_children = children if children else (0, 0)
        fields.update(source.fields([
            ("child_0", _size(native_children[0])), ("child_1", _size(native_children[1])),
        ], ", "))
        source.write("}},\n")
        origin_rows.append({
            "index": origin_index, "definition": definition, "site": site, "opcode": opcode,
            "path": path, "occurrence": occurrence, "label": label,
            "operand": None if opcode == "entry" else operand, "children": children,
            "range": source.span(start_row), "fields": fields,
        })
    source.write("};\n\n")
    tables["origins"] = {"range": source.span(start), "count": len(origin_rows), "rows": origin_rows}

    start = source.position
    constants = []
    if form["constants"]:
        source.write("static const m1_natural_entry printed_constants[] = {\n")
        for index, (key, value) in enumerate(form["constants"]):
            _require(labels["constants"][index] == key, "constant label mismatch")
            decimal = _decimal(value)
            item = row([("key", _string(key)), ("decimal", _string(decimal))])
            constants.append({"index": index, "key": key, "decimal": decimal, **item})
        source.write("};\n\n")
    tables["constants"] = {
        "range": source.span(start) if constants else None, "count": len(constants), "rows": constants,
    }
    start = source.position
    source.write("static const m1_image printed_image = {\n    ")
    fields = source.fields([
        ("subject_sha256", _string(form["subject"])), ("profile", _string(profile)),
        ("entry_origin", _size(entry)), ("definitions", "printed_definitions"),
        ("definition_count", _size(len(definitions))), ("origins", "printed_origins"),
        ("origin_count", _size(len(origin_rows))),
        ("constants", "printed_constants" if constants else "NULL"),
        ("constant_count", _size(len(constants))),
    ], ",\n    ")
    source.write("\n};\n\n")
    tables["image"] = {"range": source.span(start), "fields": fields, "entry_definition": root}
    return tables, definitions


def _form_indices(form, labels):
    _require(form["format"] == "M1-form-1" and labels["format"] == "M1-labels-1", "wrong form or labels format")
    _require(form["subject"] == labels["subject"] and re.fullmatch("[0-9a-f]{64}", form["subject"]),
             "subject digest mismatch")
    defs, origins, constants = form["defs"], form["origins"], form["constants"]
    for key, values in (("definitions", defs), ("origins", origins), ("constants", constants)):
        _require(len(values) == len(labels[key]), f"{key} count mismatch")
        _size(len(values))
    root = _index(form["entry"], len(defs))
    _require(defs[root][2] and defs[root][2][0][0] == "enter", "missing root entry instruction")
    entry = _index(defs[root][2][0][1], len(origins))
    _require(origins[entry] == [root, None, "entry", []], "entry origin mismatch")
    origin_operands = {entry: (0, [])}
    temps = {}
    calls = {}
    callees = []
    for expected, (d, arity, body, exit_instruction) in enumerate(defs):
        _require(_index(d, len(defs)) == expected and arity == (1 if d == root else 2),
                 "definition identity or arity mismatch")
        temps[d] = {}
        for instruction, command in enumerate(body):
            opcode = command[0]
            if opcode == "enter":
                _require(d == root and instruction == 0 and command == ["enter", entry],
                         "entry must be first in the root")
                continue
            _require(opcode in ("local", "literal", "call"), "unrecognized checked opcode")
            _, temp, origin, operand, *tail = command
            _size(temp)
            _require(temp not in temps[d], "duplicate temporary")
            _index(origin, len(origins))
            _require(origin not in origin_operands and origins[origin][0] == d and
                     origins[origin][2] == opcode, "operation origin mismatch")
            children = []
            if opcode == "call":
                _index(operand, len(defs))
                _require(d == root and operand != root and d not in calls, "outside the private M1 call shape")
                [arguments] = tail
                _require(len(arguments) == 2 and arguments[0] != arguments[1], "expected two ordered arguments")
                _require(all(argument in temps[d] and temps[d][argument]["opcode"] in ("local", "literal")
                             for argument in arguments), "unacquired argument")
                _require([temps[d][argument]["instruction"] for argument in arguments] ==
                         [instruction - 2, instruction - 1], "expected adjacent ordered argument reads")
                for position, argument in enumerate(arguments, 1):
                    child = temps[d][argument]["origin"]
                    _require(origins[child][3] == [[d, origins[origin][1], position, origins[child][1]]],
                             "child origin path mismatch")
                    children.append(child)
                calls[d] = {"instruction": instruction, "origin": origin, "callee": operand,
                            "arguments": arguments, "children": children}
                callees.append(operand)
            else:
                _require(not tail, "unexpected read operands")
                _index(operand, arity if opcode == "local" else len(constants))
            origin_operands[origin] = (operand, children)
            temps[d][temp] = {"instruction": instruction, "origin": origin, "opcode": opcode}
        _require(exit_instruction[0] == "return" and exit_instruction[1] in temps[d],
                 "missing owning return temporary")
    _require(len(origin_operands) == len(origins), "missing origin instruction")
    _require(callees == [d for d in range(len(defs)) if d != root], "definition activation outside private M1")
    return root, entry, origin_operands, temps, calls


def _helpers(source):
    start = source.position
    source.write("""typedef struct {
    m1_run *run;
    m1_status status;
    m1_status runtime_status;
    const char *diagnostic;
    int defer_unwind;
} printed_flow;

static int printed_fatal(m1_status status)
{
    return status == M1_INVALID || status == M1_INCOMPLETE || status == M1_INJECTED;
}

static int printed_empty(const m1_value *cell)
{
    return cell->run == NULL && cell->ordinal == 0;
}

static int printed_owner(const printed_flow *flow, const m1_value *cell)
{
    return cell->run == flow->run && cell->ordinal != 0;
}

static void printed_failure(printed_flow *flow, m1_status status, const char *reason,
                            int from_runtime)
{
    if (printed_fatal(flow->status))
        return;
    flow->status = status;
    flow->diagnostic = reason;
    if (from_runtime && flow->run != NULL) {
""")
    source.runtime("m1_diagnostic", [(None, "flow->run")], {"support": "status_and_effects"},
                   target="const char *runtime_diagnostic", indent="        ")
    source.write("""        if (runtime_diagnostic != NULL)
            flow->diagnostic = runtime_diagnostic;
    }
}

static void printed_edge(printed_flow *flow, m1_status observed, m1_status expected,
                         m1_status alternative, int effects, const char *reason)
{
    flow->runtime_status = observed;
    if (printed_fatal(observed))
        printed_failure(flow, observed, reason, 1);
    else if (observed != expected && observed != alternative)
        printed_failure(flow, M1_INVALID, reason, 0);
    else if (!printed_fatal(flow->status))
        flow->status = observed;
    if (!effects)
        printed_failure(flow, M1_INVALID, reason, 0);
}

""")
    source.support_range("status_and_effects", start, [
        "Check the status and resource effects independently.",
        "Retain the first fatal status and its borrowed static diagnostic.",
        "Track runtime status separately when a printer-side failure initiates unwind.",
    ])

    start = source.position
    source.write("""static void printed_move(printed_flow *flow, m1_frame *frame, m1_value *from, m1_value *out)
{
    m1_status observed;
    size_t ordinal;
    int effects;
    if (!printed_owner(flow, from) || !printed_empty(out) || from == out) {
        printed_failure(flow, M1_INVALID, "M1 printer: invalid move cells", 0);
        return;
    }
    ordinal = from->ordinal;
""")
    source.runtime("m1_return_value", [(None, "flow->run"), (None, "frame"), ("source", "from"), ("destination", "out")],
                   {"support": "move_owner"})
    source.write("""    if (observed == M1_OK)
        effects = printed_empty(from) && printed_owner(flow, out) && out->ordinal == ordinal;
    else
        effects = printed_owner(flow, from) && from->ordinal == ordinal && printed_empty(out);
    printed_edge(flow, observed, M1_OK, M1_OK, effects, "M1 printer: return status or effect");
}

""")
    source.support_range("move_owner", start, ["Move the same owner into a distinct live empty cell before leave."])

    start = source.position
    source.write("""static void printed_leave(printed_flow *flow, m1_frame **frame)
{
    m1_status observed;
    m1_status expected = flow->runtime_status;
    if (*frame == NULL || flow->defer_unwind)
        return;
""")
    source.runtime("m1_leave", [(None, "flow->run"), ("frame", "frame")], {"support": "leave_frame"})
    source.write("""    printed_edge(flow, observed, expected, expected, *frame == NULL,
                 "M1 printer: leave status or effect");
    if (*frame != NULL)
        flow->defer_unwind = 1;
}

""")
    source.support_range("leave_frame", start, [
        "End the innermost borrows before releasing their argument owners.",
        "Check the cleared frame pointer even when a cut or fatal status propagates.",
        "If the frame is retained, keep its cells live and let close handle remaining unwind.",
    ])

    start = source.position
    source.write("""static void printed_release(printed_flow *flow, m1_value *cell)
{
    m1_status observed;
    m1_status expected = flow->runtime_status;
    if (printed_empty(cell) || flow->defer_unwind)
        return;
""")
    source.runtime("m1_release", [(None, "flow->run"), ("owner", "cell")], {"support": "release_owner"})
    source.write("""    printed_edge(flow, observed, expected, expected, printed_empty(cell),
                 "M1 printer: release status or effect");
    if (!printed_empty(cell))
        flow->defer_unwind = 1;
}

""")
    source.support_range("release_owner", start, [
        "Skip empty cells and clear acquired owners in reverse order as borrows end.",
        "Check the cleared owner cell even when WORK_CUT, DONE or a fatal status propagates.",
        "If the owner remains live, preserve reverse cleanup order by deferring the remainder to close.",
    ])


def _cell(definition, temp):
    return f"d{definition}_t{temp}"


def _cell_use(definition, temp):
    return f"&cells->{_cell(definition, temp)}"


def _definition_body(source, definition, symbols, call, instructions, owner_cells, definitions):
    d, _, body, exit_instruction = definition
    start = source.position
    signature = (f"static void {symbols[d]}(printed_flow *flow, m1_frame *frame,\n"
                 "    printed_cells *cells, m1_value *out)")
    prototype_range = source.write(signature)
    source.write("\n{\n    m1_status observed;\n")
    if call:
        source.write("    m1_frame *callee = NULL;\n    size_t first_ordinal, second_ordinal;\n")
    acquired = []
    for instruction, command in enumerate(body):
        opcode = command[0]
        if opcode == "enter":
            continue
        _, temp, origin, operand, *_ = command
        acquired.append(temp)
        target = _cell_use(d, temp)
        context = {"definition": d, "instruction": instruction, "opcode": opcode, "origin": origin}
        if call and temp == call["arguments"][0]:
            start_arguments = source.position
            source.runtime("m1_arguments", [(None, "flow->run"), (None, "frame"),
                                           ("call_origin", _size(call["origin"]))],
                           {**context, "support": f"arguments_d{d}", "call_origin": call["origin"]})
            source.write("""    printed_edge(flow, observed, M1_OK, M1_OK, 1, "M1 printer: arguments status");
    if (flow->status != M1_OK)
        goto cleanup;

""")
            source.support_range(f"arguments_d{d}", start_arguments, [
                f"Start ordered arguments for origin {call['origin']} before child {origin}.",
                "On failure enter definition cleanup before acquiring a child owner.",
            ])
        step_start = source.position
        if opcode == "call":
            first, second = (_cell_use(d, arg) for arg in call["arguments"])
            source.write("    if (!printed_owner(flow, " + first + ") || !printed_owner(flow, " + second + ")) {\n"
                         '        printed_failure(flow, M1_INVALID, "M1 printer: missing argument owner", 0);\n'
                         "        goto cleanup;\n"
                         "    }\n"
                         f"    first_ordinal = ({first})->ordinal;\n"
                         f"    second_ordinal = ({second})->ordinal;\n")
            operand_ranges = source.runtime("m1_call", [
                (None, "flow->run"), (None, "frame"), ("origin", _size(origin)),
                ("first_argument", first), ("second_argument", second), ("callee_frame", "&callee"),
            ], context)
            source.write(f"""    printed_edge(flow, observed, M1_OK, M1_WORK_CUT,
                 ((observed == M1_OK) == (callee != NULL)) &&
                 printed_owner(flow, {first}) && ({first})->ordinal == first_ordinal &&
                 printed_owner(flow, {second}) && ({second})->ordinal == second_ordinal,
                 "M1 printer: call status or effect");
    if (flow->status == M1_OK)
        """)
            operand_ranges["callee"] = source.write(symbols[operand])
            source.write(f"""(flow, callee, cells, {target});
    printed_leave(flow, &callee);
""")
            extra = {"callee": operand, "children": call["children"], "argument_temporaries": call["arguments"]}
            owner_cells[_cell(d, temp)]["from_definition"] = operand
            for child_temp in call["arguments"]:
                owner_cells[_cell(d, child_temp)]["borrowed_by_call_origin"] = origin
        else:
            operand_name = "slot" if opcode == "local" else "constant"
            operand_ranges = source.runtime(f"m1_{opcode}", [
                (None, "flow->run"), (None, "frame"), ("origin", _size(origin)),
                (operand_name, _size(operand)), ("destination", target),
            ], context)
            source.write(f"""    printed_edge(flow, observed, M1_OK, M1_WORK_CUT,
                 observed == M1_OK ? printed_owner(flow, {target}) : printed_empty({target}),
                 "M1 printer: {opcode} status or effect");
""")
            extra = {"operand": operand, "operand_kind": operand_name}
        source.write("    if (flow->status != M1_OK)\n        goto cleanup;\n\n")
        row = {**context, **extra, "temporary": temp, "operands": operand_ranges, "range": source.span(step_start)}
        instructions.append(row)
        owner_cells[_cell(d, temp)]["acquisition_range"] = row["range"]
    temp = exit_instruction[1]
    exit_start = source.position
    source.write("    printed_move(flow, frame, ")
    move_source = source.write(_cell_use(d, temp))
    source.write(", ")
    move_out = source.write("out")
    source.write(");\n\n")
    exit_range = source.span(exit_start)
    instructions.append({"definition": d, "instruction": len(body), "opcode": "return", "temporary": temp,
                         "operands": {"source": move_source, "destination": move_out}, "range": exit_range})
    owner_cells[_cell(d, temp)]["move_range"] = exit_range
    cleanup_start = source.position
    source.write("cleanup:\n")
    for temp in reversed(acquired):
        release = source.write(f"    printed_release(flow, {_cell_use(d, temp)});\n")
        owner_cells[_cell(d, temp)]["release_range"] = release
    source.write("}\n\n")
    source.support_range(f"cleanup_d{d}", cleanup_start, [
        "Release remaining acquired cells in reverse instruction order.",
        "Keep an incoming result destination in the enclosing wrapper's storage.",
    ])
    definitions[d].update({
        "symbol": symbols[d], "prototype": signature, "prototype_range": prototype_range,
        "range": source.span(start), "result_convention": "move into the caller's distinct empty owner cell",
    })


def _wrapper(source, root, entry, root_symbol, instructions, owner_cells):
    start = source.position
    prototype_range = source.write(_WRAPPER)
    source.write("""
{
    printed_cells cells = {0};
    printed_flow flow = {NULL, M1_OK, M1_OK, NULL, 0};
    m1_frame *root = NULL;
    m1_status observed;
    if (diagnostic != NULL)
        *diagnostic = NULL;

""")
    owner_cells["result"]["initialization_range"] = source.span(start)
    opening = source.position
    source.runtime("m1_open", [(None, "&flow.run"), ("image", "&printed_image"), ("offer", "offer"),
                               ("records", "records")], {"support": "open_admit"})
    source.write("""    printed_edge(&flow, observed, M1_OK, M1_OK, observed != M1_OK || flow.run != NULL,
                 "M1 printer: open status or effect");
    if (flow.status != M1_OK)
        goto close_run;
""")
    source.runtime("m1_admit", [(None, "flow.run")], {"support": "open_admit"})
    source.write("""    printed_edge(&flow, observed, M1_OK, M1_REPORT, 1, "M1 printer: admit status");
    if (flow.status != M1_OK)
        goto close_run;

""")
    source.support_range("open_admit", opening, [
        "On REPORT or fatal admission skip semantic entry and go to teardown.",
        "Close any published run even after an open error.",
    ])
    entry_start = source.position
    context = {"definition": root, "instruction": 0, "opcode": "enter", "origin": entry}
    operands = source.runtime("m1_enter", [(None, "flow.run"), ("origin", _size(entry)), ("frame", "&root")], context)
    source.write("""    printed_edge(&flow, observed, M1_OK, M1_WORK_CUT,
                 (observed == M1_OK) == (root != NULL),
                 "M1 printer: entry status or effect");
    if (flow.status == M1_OK)
        """)
    operands["definition"] = source.write(root_symbol)
    source.write("(&flow, root, &cells, &cells.result);\n")
    instructions.insert(0, {**context, "operands": operands, "range": source.span(entry_start)})
    owner_cells["result"]["from_definition"] = root
    owner_cells["result"]["acquisition_range"] = source.span(entry_start)
    projection_start = source.position
    source.write("""    printed_leave(&flow, &root);

    if (flow.status == M1_OK || flow.status == M1_WORK_CUT) {
        const m1_value *result = flow.status == M1_OK ? &cells.result : NULL;
        if (result != NULL && !printed_owner(&flow, result)) {
            printed_failure(&flow, M1_INVALID, "M1 printer: missing projection owner", 0);
        } else {
            size_t projection_ordinal = result == NULL ? 0 : result->ordinal;
""")
    source.runtime("m1_project", [(None, "flow.run"), ("result", "result")], {"support": "project"},
                   indent="            ")
    source.write("""            printed_edge(&flow, observed, M1_DONE, M1_DONE,
                         result == NULL ||
                         (printed_owner(&flow, result) && result->ordinal == projection_ordinal),
                         "M1 printer: project status or effect");
        }
    }
""")
    owner_cells["result"]["projection_range"] = source.span(projection_start)
    owner_cells["result"]["release_range"] = source.write("    printed_release(&flow, &cells.result);\n\n")
    source.support_range("project", projection_start, [
        "After unwind project once with null on a cut or borrow the root result owner.",
        "Omit projection after a fatal edge and release a retained output after projection.",
    ])
    teardown_start = source.position
    source.write("""close_run:
    if (diagnostic != NULL)
        *diagnostic = flow.diagnostic;
    if (flow.run != NULL)
""")
    source.runtime("m1_close", [(None, "flow.run")], {"support": "teardown"}, target=None, indent="        ")
    source.write("""    return flow.status;
}
""")
    source.support_range("teardown", teardown_start, [
        "Use the first diagnostic before closing its run, with its static text retained for the caller.",
        "Close a non-null run exactly once while image, offer, stream and every owner address remain live.",
    ])
    return {"symbol": "m1_program_run", "prototype": _WRAPPER, "prototype_range": prototype_range,
            "range": source.span(start),
            "diagnostic": "optional out pointer, cleared on entry, receives borrowed static text on a fatal exit"}


def emit(form, labels, profile, signed_names):
    """Return ASCII program.c bytes and the source-level map for a checked input tuple."""
    root, entry, origin_operands, temps, calls = _form_indices(form, labels)
    source = _Source()
    start = source.position
    source.write("""#include "m1_runtime.h"
#include <limits.h>

typedef char printed_abi_requires_8_bit_bytes_and_64_bit_size_t[
    CHAR_BIT == 8 && sizeof(size_t) == 8 ? 1 : -1];

""")
    source.support_range("translation_unit", start, [
        "Resolve the independently bound runtime header as the effective include at build.",
        "Require 8-bit bytes and 64-bit size_t.",
    ])
    tables, definitions = _tables(source, form, labels, profile, root, entry, origin_operands)
    symbols = [f"loom_m1_{form['subject']}_d{d}" for d in range(len(form["defs"]))]
    owner_cells = {"result": {"kind": "root_result"}}
    start = source.position
    source.write("typedef struct {\n")
    owner_cells["result"]["storage_range"] = source.write("    m1_value result;\n")
    for d, definition_temps in temps.items():
        for temp, data in definition_temps.items():
            cell = _cell(d, temp)
            owner_cells[cell] = {"kind": "temporary", "definition": d, "temporary": temp, **data,
                                 "storage_range": source.write(f"    m1_value {cell};\n")}
    source.write("} printed_cells;\n\n")
    source.support_range("owner_storage", start, ["All cells are in one zeroed wrapper object that outlives close."])
    _helpers(source)

    instructions = []
    # The only callee has no further call. Its definition precedes the caller.
    for d in [d for d in range(len(symbols)) if d != root] + [root]:
        _definition_body(source, form["defs"][d], symbols, calls.get(d), instructions, owner_cells, definitions)
    wrapper = _wrapper(source, root, entry, symbols[root], instructions, owner_cells)
    instructions.sort(key=lambda item: (item["definition"], item["instruction"]))
    source_text = "".join(source.parts)
    string_or_reference = r'"(?:[^"\\]|\\.)*"|\b(m1_\w+)\s*\('
    references = [(match.group(1), match.start(1)) for match in re.finditer(string_or_reference, source_text)
                  if match.group(1) not in (None, wrapper["symbol"])]
    _require(references == [(item["symbol"], item["range"]["start"]) for item in source.references],
             "direct runtime reference map mismatch")
    names = list(signed_names)
    _require(len(names) == len(set(names)) and {symbol for symbol, _ in references}.issubset(names),
             "direct runtime references disagree with signed names")
    return source_text.encode("ascii"), {
        "format": "M1-c-source-map-1",
        "source": "program.c",
        "subject": form["subject"],
        "profile": profile,
        "offsets": "zero-based half-open ASCII byte ranges",
        "entry_wrapper": wrapper,
        "definitions": definitions,
        "instructions": instructions,
        "tables": tables,
        "support": source.support,
        "references": source.references,
        "owner_cells": owner_cells,
    }
