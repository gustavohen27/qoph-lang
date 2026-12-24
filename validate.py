"""Static validator for IR 0.1. Returns the first error found."""
import json
import re
import sys

NAME = re.compile(r"[a-z_][a-z0-9_]{0,31}")
MAX_BYTES = 1024 * 1024
MAX_OPS = 1000
MAX_LIST_ITEMS = 64


class Invalid(Exception):
    def __init__(self, code, path, msg, hint):
        self.result = {"ok": False, "stage": "validate", "code": code,
                       "path": path, "msg": msg, "hint": hint}


def keys(obj, path, expected):
    if type(obj) is not dict:
        raise Invalid("E004", path, "expected an object", "use {...}")
    prefix = path + "." if path else ""
    for k in expected:
        if k not in obj:
            raise Invalid("E001", prefix + k, "required key is missing", f"add '{k}'")
    for k in obj:
        if k not in expected:
            raise Invalid("E001", prefix + k, "unknown key",
                          "use only: " + ", ".join(expected))


def name(value, path):
    if type(value) is not str or not NAME.fullmatch(value):
        raise Invalid("E004", path, "invalid name",
                      "use 1–32 characters: a-z, 0-9, and _, starting with a letter or _")
    return value


def defined(value, path, names):
    name(value, path)
    if value not in names:
        raise Invalid("E002", path, "undefined variable",
                      f"define '{value}' with 'let' before use")


def operation(obj, path, allowed):
    if type(obj) is not dict:
        raise Invalid("E004", path, "expected an object", "use {\"op\": ...}")
    if "op" not in obj:
        raise Invalid("E001", path + ".op", "required key is missing", "add 'op'")
    op = obj["op"]
    if type(op) is not str or op not in allowed:
        raise Invalid("E003", path + ".op", "unknown or misplaced operation",
                      "use one of: " + ", ".join(allowed))
    return op


def value_of(obj, path, names):
    op = operation(obj, path, ("const", "add", "sub", "mul"))
    if op == "const":
        keys(obj, path, ("op", "value"))
        v = obj["value"]
        if type(v) is not int or not -2**63 <= v < 2**63:
            raise Invalid("E004", path + ".value", "invalid type",
                          "use a signed 64-bit integer without quotes or a decimal point")
        return
    keys(obj, path, ("op", "args"))
    pair(obj, path, names)


def pair(obj, path, names):
    args = obj["args"]
    if type(args) is not list or len(args) != 2:
        raise Invalid("E004", path + ".args", "invalid argument count or type",
                      f"'{obj['op']}' expects a list of two variable names")
    for i, arg in enumerate(args):
        defined(arg, f"{path}.args[{i}]", names)


def check(data):
    keys(data, "", ("ir_version", "ops"))
    if data["ir_version"] != "0.1":
        raise Invalid("E005", "ir_version", "unsupported version", "use \"0.1\"")
    ops = data["ops"]
    if type(ops) is not list or not 1 <= len(ops) <= MAX_OPS:
        raise Invalid("E004", "ops", "expected a list", f"provide 1 to {MAX_OPS} instructions")

    every = {item["name"] for item in ops
             if type(item) is dict and item.get("op") in ("let", "input", "list", "get", "len") and type(item.get("name")) is str}
    list_names = {item["name"] for item in ops
                  if type(item) is dict and item.get("op") == "list" and type(item.get("name")) is str}
    list_declarations = [item["name"] for item in ops
                         if type(item) is dict and item.get("op") == "list" and type(item.get("name")) is str]
    if len(list_declarations) != len(set(list_declarations)):
        raise Invalid("E011", "ops", "list variables are immutable and cannot be redeclared",
                      "declare each list name exactly once")
    integer_names = {item["name"] for item in ops
                     if type(item) is dict and item.get("op") in ("let", "input", "get", "len") and type(item.get("name")) is str}
    if list_names & integer_names:
        raise Invalid("E011", "ops", "a variable cannot be both an integer and a list",
                      "use distinct names for list and integer variables")

    # 1) structure and jump targets
    for i, item in enumerate(ops):
        path = f"ops[{i}]"
        op = operation(item, path, ("let", "input", "list", "get", "len", "if_gt", "ret"))
        if op == "let":
            keys(item, path, ("op", "name", "value"))
            name(item["name"], path + ".name")
            value_of(item["value"], path + ".value", every)
            if item["value"]["op"] != "const" and set(item["value"]["args"]) & list_names:
                raise Invalid("E011", path + ".value", "expected integer operands", "lists cannot be used in arithmetic")
        elif op == "input":
            keys(item, path, ("op", "name"))
            name(item["name"], path + ".name")
        elif op == "list":
            keys(item, path, ("op", "name", "items"))
            name(item["name"], path + ".name")
            if type(item["items"]) is not list or len(item["items"]) > MAX_LIST_ITEMS:
                raise Invalid("E004", path + ".items", "invalid list size", f"use a list of 0 to {MAX_LIST_ITEMS} integer variable names")
            for j, value in enumerate(item["items"]):
                name(value, f"{path}.items[{j}]")
                if value not in every:
                    raise Invalid("E002", f"{path}.items[{j}]", "undefined variable", f"define '{value}' with let or input before use")
                if value in list_names:
                    raise Invalid("E011", f"{path}.items[{j}]", "nested lists are not supported", "list elements must be integers")
        elif op == "get":
            keys(item, path, ("op", "name", "list", "index"))
            name(item["name"], path + ".name")
            name(item["list"], path + ".list")
            name(item["index"], path + ".index")
            if item["list"] not in list_names:
                raise Invalid("E011", path + ".list", "expected a list variable", "use a name declared by list")
            if item["index"] in list_names:
                raise Invalid("E011", path + ".index", "expected an integer index", "use an i64 variable")
        elif op == "len":
            keys(item, path, ("op", "name", "list"))
            name(item["name"], path + ".name")
            name(item["list"], path + ".list")
            if item["list"] not in list_names:
                raise Invalid("E011", path + ".list", "expected a list variable", "use a name declared by list")
        elif op == "ret":
            keys(item, path, ("op", "name"))
            defined(item["name"], path + ".name", every)
            if item["name"] in list_names:
                raise Invalid("E011", path + ".name", "cannot return a list", "return an integer value")
        else:
            keys(item, path, ("op", "args", "target"))
            pair(item, path, every)
            if set(item["args"]) & list_names:
                raise Invalid("E011", path + ".args", "expected integer operands", "lists cannot be compared as integers")
            target = item["target"]
            if type(target) is not int or not 0 <= target < len(ops):
                raise Invalid("E009", path + ".target", "jump target does not exist",
                              f"use an integer index from 0 to {len(ops) - 1}")
    if ops[-1]["op"] != "ret":
        raise Invalid("E007", "ops", "missing final 'ret'", "the final item must be 'ret'")

    check_flow(ops)


def check_flow(ops):
    """A variable must be defined on EVERY path leading to its use."""
    before = [None] * len(ops)  # None = unreachable instruction
    before[0] = frozenset()
    pending = [0]
    while pending:
        i = pending.pop()
        item = ops[i]
        after = before[i] | {item["name"]} if item["op"] in ("let", "input", "list", "get", "len") else before[i]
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
            raise Invalid("E010", path, "unreachable instruction", "remove it or add a jump to it")
        if item["op"] == "ret":
            defined(item["name"], path + ".name", before[i])
        elif item["op"] == "if_gt":
            pair(item, path, before[i])
        elif item["op"] == "let" and item["value"]["op"] != "const":
            pair(item["value"], path + ".value", before[i])
        elif item["op"] == "list":
            for j, value in enumerate(item["items"]):
                defined(value, f"{path}.items[{j}]", before[i])
        elif item["op"] == "get":
            defined(item["list"], path + ".list", before[i])
            defined(item["index"], path + ".index", before[i])
        elif item["op"] == "len":
            defined(item["list"], path + ".list", before[i])


def validate_ir(data):
    try:
        check(data)
    except Invalid as error:
        return error.result
    return {"ok": True}


def no_duplicates(pairs):
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError("duplicate key")
    return result


def load(path):
    """Read the file. Return (data, None) or (None, error)."""
    with open(path, "rb") as file:
        raw = file.read(MAX_BYTES + 1)
    if len(raw) > MAX_BYTES:
        return None, Invalid("E008", "", "file is too large", "1 MiB limit").result
    try:
        return json.loads(raw.decode("utf-8-sig"), object_pairs_hook=no_duplicates), None
    except (ValueError, RecursionError) as error:
        return None, Invalid("E008", "", f"invalid JSON: {error}", "provide one valid JSON value").result


def load_and_validate(path):
    data, error = load(path)
    return error or validate_ir(data)


if __name__ == "__main__":
    file_name = sys.argv[1] if len(sys.argv) > 1 else "prog.json"
    print(json.dumps(load_and_validate(file_name), ensure_ascii=False))
