"""IR 0.1 interpreter. Does not use eval() or exec().

Deny-by-default: only the operations listed here are available. None of them access the filesystem, network, or import modules.
"""
import json
import operator
import sys
import time

from validate import load, validate_ir

OPS = {"add": operator.add, "sub": operator.sub, "mul": operator.mul}
MAX_STEPS = 1000
MAX_SECONDS = 0.1


def fail(code, index, msg, hint):
    return {"ok": False, "stage": "runtime", "code": code,
            "path": f"ops[{index}]", "msg": msg, "hint": hint}


def run(data, inputs=None, max_steps=MAX_STEPS, max_seconds=MAX_SECONDS):
    """Limits are controlled by the caller; the program cannot change them."""
    checked = validate_ir(data)  # nothing runs before validation succeeds
    if not checked["ok"]:
        return checked
    inputs = {} if inputs is None else inputs
    if type(inputs) is not dict:
        return fail("R005", 0, "inputs must be an object", "provide a mapping of input names to i64 integers")
    required = {op["name"] for op in data["ops"] if op["op"] == "input"}
    if set(inputs) - required:
        return fail("R006", 0, "unknown host input", "provide values only for declared input names")
    for key in required & set(inputs):
        value = inputs[key]
        if type(key) is not str or type(value) is not int or not -2**63 <= value < 2**63:
            return fail("R005", 0, "input must be a named signed 64-bit integer", "provide i64 values")
    return execute(data, inputs, max_steps, max_seconds)


def execute(data, inputs=None, max_steps=MAX_STEPS, max_seconds=MAX_SECONDS):
    """Only for data that has already passed validate_ir."""
    env = {}
    inputs = {} if inputs is None else inputs
    deadline = time.perf_counter() + max_seconds
    ops = data["ops"]
    index = 0  # current instruction
    steps = 0  # executed instructions
    while True:
        if steps >= max_steps:
            return fail("R001", index, "step limit exceeded", "check that the loop terminates")
        if steps % 256 == 0 and time.perf_counter() >= deadline:
            return fail("R002", index, "time limit exceeded", "provide a smaller program")
        op = ops[index]
        steps += 1

        if op["op"] == "ret":
            return {"ok": True, "result": env[op["name"]], "steps": steps}
        if op["op"] == "input":
            if op["name"] not in inputs:
                return fail("R004", index, "required host input is missing", f"provide input '{op['name']}'")
            env[op["name"]] = inputs[op["name"]]
            index += 1
            continue
        if op["op"] == "list":
            env[op["name"]] = [env[item] for item in op["items"]]
            index += 1
            continue
        if op["op"] == "get":
            values = env[op["list"]]
            position = env[op["index"]]
            if position < 0 or position >= len(values):
                hint = "the list is empty; no index is valid" if not values else f"use an index from 0 to {len(values) - 1}"
                return fail("R007", index, "list index out of bounds", hint)
            env[op["name"]] = values[position]
            index += 1
            continue
        if op["op"] == "len":
            env[op["name"]] = len(env[op["list"]])
            index += 1
            continue
        if op["op"] == "if_gt":
            left, right = (env[arg] for arg in op["args"])
            index = op["target"] if left > right else index + 1
            continue

        value = op["value"]
        if value["op"] == "const":
            result = value["value"]
        else:
            left, right = (env[arg] for arg in value["args"])
            result = OPS[value["op"]](left, right)
            if not -2**63 <= result < 2**63:
                return fail("R003", index, "overflow", "keep the result within the signed 64-bit range")
        env[op["name"]] = result
        index += 1


if __name__ == "__main__":
    data, error = load(sys.argv[1] if len(sys.argv) > 1 else "prog.json")
    print(json.dumps(error or run(data), ensure_ascii=False))
