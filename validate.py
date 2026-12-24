"""Validador estático da IR 0.1. Devolve o primeiro erro encontrado."""
import json
import re
import sys

NAME = re.compile(r"[a-z_][a-z0-9_]{0,31}")
MAX_BYTES = 1024 * 1024
MAX_OPS = 1000


class Invalid(Exception):
    def __init__(self, code, path, msg, hint):
        self.result = {"ok": False, "stage": "validate", "code": code,
                       "path": path, "msg": msg, "hint": hint}


def keys(obj, path, expected):
    if type(obj) is not dict:
        raise Invalid("E004", path, "esperado um objeto", "use {...}")
    prefix = path + "." if path else ""
    for k in expected:
        if k not in obj:
            raise Invalid("E001", prefix + k, "chave obrigatória ausente", f"adicione '{k}'")
    for k in obj:
        if k not in expected:
            raise Invalid("E001", prefix + k, "chave desconhecida",
                          "use apenas: " + ", ".join(expected))


def name(value, path):
    if type(value) is not str or not NAME.fullmatch(value):
        raise Invalid("E004", path, "nome inválido",
                      "use texto com a-z, 0-9 e _, sem começar por número, até 32 caracteres")
    return value


def defined(value, path, names):
    name(value, path)
    if value not in names:
        raise Invalid("E002", path, "variável não definida",
                      f"declare '{value}' com 'let' antes de usar")


def operation(obj, path, allowed):
    if type(obj) is not dict:
        raise Invalid("E004", path, "esperado um objeto", "use {\"op\": ...}")
    if "op" not in obj:
        raise Invalid("E001", path + ".op", "chave obrigatória ausente", "adicione 'op'")
    op = obj["op"]
    if type(op) is not str or op not in allowed:
        raise Invalid("E003", path + ".op", "op desconhecida ou fora de lugar",
                      "aqui use: " + ", ".join(allowed))
    return op


def value_of(obj, path, names):
    op = operation(obj, path, ("const", "add", "sub", "mul"))
    if op == "const":
        keys(obj, path, ("op", "value"))
        v = obj["value"]
        if type(v) is not int or not -2**63 <= v < 2**63:
            raise Invalid("E004", path + ".value", "tipo errado",
                          "use um inteiro de 64 bits, sem aspas e sem ponto")
        return
    keys(obj, path, ("op", "args"))
    pair(obj, path, names)


def pair(obj, path, names):
    args = obj["args"]
    if type(args) is not list or len(args) != 2:
        raise Invalid("E004", path + ".args", "quantidade ou tipo de argumentos errado",
                      f"'{obj['op']}' recebe uma lista com 2 nomes de variáveis")
    for i, arg in enumerate(args):
        defined(arg, f"{path}.args[{i}]", names)


def check(data):
    keys(data, "", ("ir_version", "ops"))
    if data["ir_version"] != "0.1":
        raise Invalid("E005", "ir_version", "versão não suportada", "use \"0.1\"")
    ops = data["ops"]
    if type(ops) is not list or not 1 <= len(ops) <= MAX_OPS:
        raise Invalid("E004", "ops", "esperada uma lista", f"envie de 1 a {MAX_OPS} instruções")

    every = {item["name"] for item in ops
             if type(item) is dict and item.get("op") == "let" and type(item.get("name")) is str}

    # 1) formato e destinos de salto
    for i, item in enumerate(ops):
        path = f"ops[{i}]"
        op = operation(item, path, ("let", "if_gt", "ret"))
        if op == "let":
            keys(item, path, ("op", "name", "value"))
            name(item["name"], path + ".name")
            value_of(item["value"], path + ".value", every)
        elif op == "ret":
            keys(item, path, ("op", "name"))
            defined(item["name"], path + ".name", every)
        else:
            keys(item, path, ("op", "args", "target"))
            pair(item, path, every)
            target = item["target"]
            if type(target) is not int or not 0 <= target < len(ops):
                raise Invalid("E009", path + ".target", "destino de salto não existe",
                              f"use um índice inteiro de 0 a {len(ops) - 1}")
    if ops[-1]["op"] != "ret":
        raise Invalid("E007", "ops", "falta 'ret' no fim", "o último item deve ser 'ret'")

    check_flow(ops)


def check_flow(ops):
    """Uma variável precisa estar definida em TODOS os caminhos até o uso."""
    before = [None] * len(ops)  # None = instrução não alcançada
    before[0] = frozenset()
    pending = [0]
    while pending:
        i = pending.pop()
        item = ops[i]
        after = before[i] | {item["name"]} if item["op"] == "let" else before[i]
        following = [] if item["op"] == "ret" else [i + 1]
        if item["op"] == "if_gt":
            following.append(item["target"])
        for j in following:
            merged = after if before[j] is None else before[j] & after
            if merged != before[j]:
                before[j] = merged
                pending.append(j)

    for i, item in enumerate(ops):
        path = f"ops[{i}]"
        if before[i] is None:
            raise Invalid("E010", path, "instrução inalcançável", "remova ou salte até ela")
        if item["op"] == "ret":
            defined(item["name"], path + ".name", before[i])
        elif item["op"] == "if_gt":
            pair(item, path, before[i])
        elif item["value"]["op"] != "const":
            pair(item["value"], path + ".value", before[i])


def validate_ir(data):
    try:
        check(data)
    except Invalid as error:
        return error.result
    return {"ok": True}


def no_duplicates(pairs):
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError("chave repetida")
    return result


def load(path):
    """Lê o arquivo. Devolve (dados, None) ou (None, erro)."""
    with open(path, "rb") as file:
        raw = file.read(MAX_BYTES + 1)
    if len(raw) > MAX_BYTES:
        return None, Invalid("E008", "", "arquivo grande demais", "limite de 1 MiB").result
    try:
        return json.loads(raw.decode("utf-8-sig"), object_pairs_hook=no_duplicates), None
    except (ValueError, RecursionError) as error:
        return None, Invalid("E008", "", f"JSON inválido: {error}", "envie um único JSON válido").result


def load_and_validate(path):
    data, error = load(path)
    return error or validate_ir(data)


if __name__ == "__main__":
    file_name = sys.argv[1] if len(sys.argv) > 1 else "prog.json"
    print(json.dumps(load_and_validate(file_name), ensure_ascii=False))
