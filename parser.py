"""Parser textual Qoph: converte sintaxe em IR 0.1 canônica."""
import re

from validate import MAX_BYTES, MAX_OPS, validate_ir

NAME = r"[a-z_][a-z0-9_]{0,31}"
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
    """Devolve (IR, None) ou (None, diagnóstico estruturado)."""
    if not isinstance(source, str):
        return None, _error("P001", 1, 1, "entrada deve ser texto", "envie código Qoph como texto")
    try:
        size = len(source.encode("utf-8"))
    except UnicodeEncodeError:
        return None, _error("P001", 1, 1, "texto UTF-8 inválido", "envie texto UTF-8 válido")
    if size > MAX_BYTES:
        return None, _error("P002", 1, 1, "programa grande demais", "limite de 1 MiB")

    ops, labels, jumps = [], {}, []
    for line_number, raw in enumerate(source.splitlines(), 1):
        text = raw.strip()
        if not text or text.startswith("#"):
            continue
        column = len(raw) - len(raw.lstrip()) + 1

        match = LABEL.fullmatch(text)
        if match:
            label = match.group(1)
            if label in labels:
                return None, _error("P004", line_number, column, "label duplicado", f"renomeie '{label}'")
            labels[label] = len(ops)
            continue

        match = LET_CONST.fullmatch(text)
        if match:
            name, literal = match.groups()
            try:
                value = int(literal)
            except ValueError:
                return None, _error("P001", line_number, column, "inteiro inválido", "use um literal i64")
            if not LOW <= value <= HIGH:
                return None, _error("P003", line_number, column, "literal fora do intervalo i64", "use um valor entre -2^63 e 2^63-1")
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
                            "P001", line_number, column, "sintaxe não reconhecida",
                            "use let, if a > b goto label, label:, ou return nome",
                        )

        if len(ops) > MAX_OPS:
            return None, _error("P002", line_number, column, "muitas instruções", f"limite de {MAX_OPS} instruções")

    for index, label, line, column in jumps:
        if label not in labels:
            return None, _error("P005", line, column, "label não definido", f"declare '{label}:'")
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
        print(json.dumps(_error("P001", 1, 1, str(error), "verifique o arquivo de entrada"), ensure_ascii=False))
        raise SystemExit(1)
    program, error = parse_text(source)
    print(json.dumps(error or {"ok": True, "ir": program}, ensure_ascii=False))
    raise SystemExit(1 if error else 0)
