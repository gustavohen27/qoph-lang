"""Qoph text parser: converts source syntax into canonical IR 0.1."""
import re

from validate import MAX_BYTES, MAX_LIST_ITEMS, MAX_OPS, validate_ir

NAME = r"[a-z_][a-z0-9_]{0,31}"
INPUT = re.compile(rf"input\s+({NAME})")
LIST = re.compile(rf"list\s+({NAME})\s*=\s*\[\s*((?:{NAME}(?:\s*,\s*{NAME})*)?)\s*\]")
GET = re.compile(rf"get\s+({NAME})\s*=\s*({NAME})\[({NAME})\]")
LEN = re.compile(rf"len\s+({NAME})\s*=\s*({NAME})")
LET_CONST = re.compile(rf"let\s+({NAME})\s*=\s*(-?(?:0|[1-9][0-9]*))")
LET_MATH = re.compile(rf"let\s+({NAME})\s*=\s*({NAME})\s*([+*\-])\s*({NAME})")
RET = re.compile(rf"return\s+({NAME})")
IF_GT = re.compile(rf"if\s+({NAME})\s*>\s*({NAME})\s+goto\s+({NAME})")
LABEL = re.compile(rf"({NAME}):")
LOW, HIGH = -(2**63), 2**63 - 1


def _error(code, line, column, message, hint):
    return {"ok": False, "stage": "parse", "code": code,
            "line": line, "column": column, "msg": message, "hint": hint}


def parse_text(source):
    """Return (IR, None) or (None, structured diagnostic)."""
    if not isinstance(source, str):
        return None, _error("P001", 1, 1, "source must be text", "provide Qoph source code as text")
    try:
        size = len(source.encode("utf-8"))
    except UnicodeEncodeError:
        return None, _error("P001", 1, 1, "invalid UTF-8 text", "provide valid UTF-8 text")
    if size > MAX_BYTES:
        return None, _error("P002", 1, 1, "program is too large", "1 MiB limit")

    ops, labels, jumps = [], {}, []
    for line_number, raw in enumerate(source.splitlines(), 1):
        text = raw.strip()
        if not text or text.startswith("#"):
            continue
        column = len(raw) - len(raw.lstrip()) + 1

        match = INPUT.fullmatch(text)
        if match:
            ops.append({"op": "input", "name": match.group(1)})
            if len(ops) > MAX_OPS:
                return None, _error("P002", line_number, column, "too many instructions", f"limit of {MAX_OPS} instructions")
            continue

        match = LIST.fullmatch(text)
        if match:
            target, raw_items = match.groups()
            items = [part.strip() for part in raw_items.split(",") if part.strip()]
            ops.append({"op": "list", "name": target, "items": items})
            if len(items) > MAX_LIST_ITEMS:
                return None, _error("P006", line_number, column, "list exceeds maximum length", f"use at most {MAX_LIST_ITEMS} items")
            if len(ops) > MAX_OPS:
                return None, _error("P002", line_number, column, "too many instructions", f"limit of {MAX_OPS} instructions")
            continue

        match = GET.fullmatch(text)
        if match:
            target, list_name, index_name = match.groups()
            ops.append({"op": "get", "name": target, "list": list_name, "index": index_name})
            continue

        match = LEN.fullmatch(text)
        if match:
            target, list_name = match.groups()
            ops.append({"op": "len", "name": target, "list": list_name})
            continue

        match = LABEL.fullmatch(text)
        if match:
            label = match.group(1)
            if label in labels:
                return None, _error("P004", line_number, column, "duplicate label", f"rename '{label}'")
            labels[label] = len(ops)
            continue

        match = LET_CONST.fullmatch(text)
        if match:
            name, literal = match.groups()
            try:
                value = int(literal)
            except ValueError:
                return None, _error("P001", line_number, column, "invalid integer literal", "use an i64 literal")
            if not LOW <= value <= HIGH:
                return None, _error("P003", line_number, column, "integer literal is outside the i64 range", "use a value between -2^63 and 2^63-1")
            ops.append({"op": "let", "name": name, "value": {"op": "const", "value": value}})
        else:
            match = LET_MATH.fullmatch(text)
            if match:
                name, left, symbol, right = match.groups()
                operation = {"+": "add", "-": "sub", "*": "mul"}[symbol]
                ops.append({"op": "let", "name": name, "value": {"op": operation, "args": [left, right]}})
            else:
                match = IF_GT.fullmatch(text)
                if match:
                    left, right, label = match.groups()
                    ops.append({"op": "if_gt", "args": [left, right], "target": -1})
                    jumps.append((len(ops) - 1, label, line_number, column))
                else:
                    match = RET.fullmatch(text)
                    if match:
                        ops.append({"op": "ret", "name": match.group(1)})
                    else:
                        return None, _error(
                            "P001", line_number, column, "unrecognized syntax",
                            "use input, list name = [a, b], get item = name[index], len count = name, let, if, or return",
                        )

        if len(ops) > MAX_OPS:
            return None, _error("P002", line_number, column, "too many instructions", f"limit of {MAX_OPS} instructions")

    for index, label, line, column in jumps:
        if label not in labels:
            return None, _error("P005", line, column, "undefined label", f"define '{label}:'")
        ops[index]["target"] = labels[label]

    ir = {"ir_version": "0.1", "ops": ops}
    checked = validate_ir(ir)
    if not checked["ok"]:
        return None, checked
    return ir, None


if __name__ == "__main__":
    import json
    import sys

    try:
        with open(sys.argv[1], encoding="utf-8") as file:
            source = file.read(MAX_BYTES + 1)
    except (OSError, UnicodeError) as error:
        print(json.dumps(_error("P001", 1, 1, str(error), "check the input file"), ensure_ascii=False))
        raise SystemExit(1)
    program, error = parse_text(source)
    print(json.dumps(error or {"ok": True, "ir": program}, ensure_ascii=False))
    raise SystemExit(1 if error else 0)
