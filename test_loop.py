import copy
import json

from vm import run

with open("countdown.json", encoding="utf-8") as file:
    countdown = json.load(file)


def changed(index, **fields):
    program = copy.deepcopy(countdown)
    program["ops"][index].update(fields)
    return program


# "n > one" never becomes false if n is not decremented
infinite = changed(5, value={"op": "add", "args": ["n", "one"]})

# the jump goes directly to 'ret' without executing the sum assignment
skips = {"ir_version": "0.1", "ops": [
    {"op": "let", "name": "one", "value": {"op": "const", "value": 1}},
    {"op": "if_gt", "args": ["one", "one"], "target": 3},
    {"op": "let", "name": "sum", "value": {"op": "const", "value": 0}},
    {"op": "ret", "name": "sum"},
]}

cases = [
    ("countdown", countdown, {"ok": True, "result": 15, "steps": 20}),
    ("infinite loop", infinite, {"code": "R001"}),
    ("invalid jump target", changed(6, target=99), {"code": "E009"}),
    ("jump skips a let", skips, {"code": "E002"}),
]

failures = 0
for label, program, expected in cases:
    result = run(program)
    passed = all(result.get(k) == v for k, v in expected.items())
    failures += not passed
    print("PASS" if passed else "FAIL", label, result)

raise SystemExit(1 if failures else 0)
