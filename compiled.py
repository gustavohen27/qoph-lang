"""Compiles validated IR into integer tuples and executes them."""
import time

from validate import validate_ir
from vm import MAX_SECONDS, MAX_STEPS, fail

CONST, ADD, SUB, MUL, IF_GT, RET, INPUT, LIST, GET, LEN = range(10)
LOW, HIGH = -2**63, 2**63 - 1


def compile_ir(data):
    """Returns (program, None) or (None, error). Validates exactly once."""
    checked = validate_ir(data)
    if not checked["ok"]:
        return None, checked

    slots = {}  # variable name -> slot

    def slot(name):
        return slots.setdefault(name, len(slots))

    code = []
    input_names = {}
    for op in data["ops"]:
        if op["op"] == "ret":
            code.append((RET, slot(op["name"]), 0, 0))
        elif op["op"] == "input":
            target = slot(op["name"])
            input_names[target] = op["name"]
            code.append((INPUT, target, 0, 0))
        elif op["op"] == "if_gt":
            a, b = op["args"]
            code.append((IF_GT, slot(a), slot(b), op["target"]))
        elif op["op"] == "list":
            code.append((LIST, slot(op["name"]), tuple(slot(item) for item in op["items"]), 0))
        elif op["op"] == "get":
            code.append((GET, slot(op["name"]), slot(op["list"]), slot(op["index"])))
        elif op["op"] == "len":
            code.append((LEN, slot(op["name"]), slot(op["list"]), 0))
        elif op["value"]["op"] == "const":
            code.append((CONST, slot(op["name"]), op["value"]["value"], 0))
        else:
            a, b = op["value"]["args"]
            kind = {"add": ADD, "sub": SUB, "mul": MUL}[op["value"]["op"]]
            code.append((kind, slot(op["name"]), slot(a), slot(b)))
    return (tuple(code), len(slots), input_names), None


def run_compiled(program, inputs=None, max_steps=MAX_STEPS, max_seconds=MAX_SECONDS):
    """Accepts only output produced by compile_ir."""
    code, size, input_names = program
    inputs = {} if inputs is None else inputs
    if type(inputs) is not dict:
        return fail("R005", 0, "inputs must be an object", "provide a mapping of input names to i64 integers")
    required = set(input_names.values())
    if set(inputs) - required:
        return fail("R006", 0, "unknown host input", "provide values only for declared input names")
    for key in required & set(inputs):
        value = inputs[key]
        if type(key) is not str or type(value) is not int or not LOW <= value <= HIGH:
            return fail("R005", 0, "input must be a named signed 64-bit integer", "provide i64 values")
    env = [0] * size
    deadline = time.perf_counter() + max_seconds
    index = steps = 0
    while True:
        if steps >= max_steps:
            return fail("R001", index, "step limit exceeded", "check that the loop terminates")
        if not steps & 255 and time.perf_counter() >= deadline:
            return fail("R002", index, "time limit exceeded", "provide a smaller program")
        kind, x, y, z = code[index]
        steps += 1
        index += 1

        if kind in (ADD, SUB, MUL):
            if kind == ADD:
                result = env[y] + env[z]
            elif kind == SUB:
                result = env[y] - env[z]
            else:
                result = env[y] * env[z]
            if not LOW <= result <= HIGH:
                return fail("R003", index - 1, "overflow", "keep the result within the signed 64-bit range")
            env[x] = result
        elif kind == IF_GT:
            if env[x] > env[y]:
                index = z
        elif kind == INPUT:
            key = input_names[x]
            if key not in inputs:
                return fail("R004", index - 1, "required host input is missing", f"provide input '{key}'")
            env[x] = inputs[key]
        elif kind == LIST:
            env[x] = [env[item] for item in y]
        elif kind == GET:
            values = env[y]
            position = env[z]
            if position < 0 or position >= len(values):
                hint = "the list is empty; no index is valid" if not values else f"use an index from 0 to {len(values) - 1}"
                return fail("R007", index - 1, "list index out of bounds", hint)
            env[x] = values[position]
        elif kind == LEN:
            env[x] = len(env[y])
        elif kind == CONST:
            env[x] = y
        else:
            return {"ok": True, "result": env[x], "steps": steps}
