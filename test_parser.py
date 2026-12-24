"""Testes do frontend textual e equivalência com IR/JSON."""
from compiled import compile_ir, run_compiled
from parser import parse_text
from vm import run


SOURCE = """# multiplicação
let a = 6
let b = 7
let c = a * b
return c
"""

EXPECTED = {
    "ir_version": "0.1",
    "ops": [
        {"op": "let", "name": "a", "value": {"op": "const", "value": 6}},
        {"op": "let", "name": "b", "value": {"op": "const", "value": 7}},
        {"op": "let", "name": "c", "value": {"op": "mul", "args": ["a", "b"]}},
        {"op": "ret", "name": "c"},
    ],
}

program, error = parse_text(SOURCE)
assert error is None, error
assert program == EXPECTED

bytecode, error = compile_ir(program)
assert error is None, error
expected_result = {"ok": True, "result": 42, "steps": 4}
assert run(program) == expected_result
assert run_compiled(bytecode) == expected_result

for source, code in [
    ("let a = 9223372036854775808\nreturn a", "P003"),
    ("let a = 01\nreturn a", "P001"),
    ("let a = 2\nreturn b", "E002"),
    ("let a = 2", "E007"),
    ("let a = 2\nreturn a\nlet b = 3", "E010"),
]:
    parsed, error = parse_text(source)
    assert parsed is None and error["code"] == code, (source, parsed, error)

print("frontend textual: 7/7 verificações passaram")
