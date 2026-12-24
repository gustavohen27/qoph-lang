import copy

from validate import load_and_validate, validate_ir

valid = {"ir_version": "0.1", "ops": [
    {"op": "let", "name": "a", "value": {"op": "const", "value": 2}},
    {"op": "let", "name": "b", "value": {"op": "add", "args": ["a", "a"]}},
    {"op": "ret", "name": "b"},
]}


def broken(change):
    program = copy.deepcopy(valid)
    change(program["ops"])
    return program


cases = [
    ("valid", valid, None),
    ("valid multiplication", broken(lambda o: o[1]["value"].update(op="mul")), None),
    ("unknown operation", broken(lambda o: o[1]["value"].update(op="div")), "E003"),
    ("invalid type", broken(lambda o: o[0]["value"].update(value="2")), "E004"),
    ("undefined variable", broken(lambda o: o[1]["value"].update(args=["x", "a"])), "E002"),
]

failures = 0
for label, program, expected in cases:
    result = validate_ir(program)
    passed = result.get("code") == expected and result["ok"] == (expected is None)
    failures += not passed
    print("PASS" if passed else "FAIL", label, result)

print(f"{len(cases) - failures}/{len(cases)} tests passed")
raise SystemExit(1 if failures else 0)
