"""Cobertura de multiplicação no interpretador e no bytecode."""
from compiled import compile_ir, run_compiled
from vm import run

cases = [
    (6, 7, 42),
    (-6, 7, -42),
    (-6, -7, 42),
    (0, 999, 0),
]
for a, b, expected in cases:
    program = {"ir_version": "0.1", "ops": [
        {"op": "let", "name": "a", "value": {"op": "const", "value": a}},
        {"op": "let", "name": "b", "value": {"op": "const", "value": b}},
        {"op": "let", "name": "c", "value": {"op": "mul", "args": ["a", "b"]}},
        {"op": "ret", "name": "c"},
    ]}
    bytecode, error = compile_ir(program)
    assert error is None, error
    expected_result = {"ok": True, "result": expected, "steps": 4}
    assert run(program) == expected_result
    assert run_compiled(bytecode) == expected_result

# Overflow precisa produzir o mesmo erro nas duas máquinas.
overflow = {"ir_version": "0.1", "ops": [
    {"op": "let", "name": "a", "value": {"op": "const", "value": 2**62}},
    {"op": "let", "name": "b", "value": {"op": "const", "value": 4}},
    {"op": "let", "name": "c", "value": {"op": "mul", "args": ["a", "b"]}},
    {"op": "ret", "name": "c"},
]}
bytecode, error = compile_ir(overflow)
assert error is None, error
assert run(overflow) == run_compiled(bytecode)
assert run(overflow)["code"] == "R003"
print("multiplicação: 5/5 casos passaram")
