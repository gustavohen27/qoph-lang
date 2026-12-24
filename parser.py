"""Parser textual mínimo: converte código Qoph em IR 0.1 canônica."""
import re

from validate import MAX_BYTES, MAX_OPS, validate_ir

NAME = r"[a-z_][a-z0-9_]{0,31}"
LET_CONST = re.compile(rf"let\s+({NAME})\s*=\s*(-?(?:0|[1-9][0-9]*))")
LET_MATH = re.compile(rf"let\s+({NAME})\s*=\s*({NAME})\s*([+*\-])\s*({NAME})")
RET = re.compile(rf"return\s+({NAME})")
LOW, HIGH = -(2**63), 2**63 - 1


def _error(code, line, column, message, hint):
    return {
        "ok": False,
        "stage": "parse",
        "code": code,
        "line": line,
        "column": column,
        "msg": message,
        "hint": hint,
    }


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

    ops = []
    for line_number, raw in enumerate(source.splitlines(), 1):
        text = raw.strip()
        if not text or text.startswith("#"):
            continue
        column = len(raw) - len(raw.lstrip()) + 1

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
                match = RET.fullmatch(text)
                if match:
                    ops.append({"op": "ret", "name": match.group(1)})
                else:
                    return None, _error(
                        "P001", line_number, column, "sintaxe não reconhecida",
                        "use 'let nome = inteiro', 'let nome = a + b', '-', '*', ou 'return nome'",
                    )

        if len(ops) > MAX_OPS:
            return None, _error("P002", line_number, column, "muitas instruções", f"limite de {MAX_OPS} instruções")

    ir = {"ir_version": "0.1", "ops": ops}
    checked = validate_ir(ir)
    if not checked["ok"]:
        return None, checked
    return ir, None


if __name__ == "__main__":
    import json
    import sys

    try:
        source = open(sys.argv[1], encoding="utf-8").read()
    except (OSError, UnicodeError) as error:
        print(json.dumps(_error("P001", 1, 1, str(error), "verifique o arquivo de entrada"), ensure_ascii=False))
        raise SystemExit(1)
    program, error = parse_text(source)
    print(json.dumps(error or {"ok": True, "ir": program}, ensure_ascii=False))
    raise SystemExit(1 if error else 0)
