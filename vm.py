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


def run(data, max_steps=MAX_STEPS, max_seconds=MAX_SECONDS):
    """Limits are controlled by the caller; the program cannot change them."""
    checked = validate_ir(data)  # nothing runs before validation succeeds
    if not checked["ok"]:
        return checked
    return execute(data, max_steps, max_seconds)


def execute(data, max_steps=MAX_STEPS, max_seconds=MAX_SECONDS):
    """Only for data that has already passed validate_ir."""
    env = {}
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
