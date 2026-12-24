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

BRANCH = """let a = 6
let b = 7
if a > b goto choose_a
let result = b
return result
choose_a:
let result = a
return result
"""
branch_ir, error = parse_text(BRANCH)
assert error is None, error
assert branch_ir["ops"][2] == {"op": "if_gt", "args": ["a", "b"], "target": 5}
branch_bytecode, error = compile_ir(branch_ir)
assert error is None, error
assert run(branch_ir) == run_compiled(branch_bytecode) == {"ok": True, "result": 7, "steps": 5}

BRANCH_TRUE = BRANCH.replace("let a = 6", "let a = 9")
true_ir, error = parse_text(BRANCH_TRUE)
assert error is None, error
assert run(true_ir)["result"] == 9

for source, code in [
    ("let a = 9223372036854775808\nreturn a", "P003"),
    ("let a = 01\nreturn a", "P001"),
    ("let a = 2\nreturn b", "E002"),
    ("let a = 2", "E007"),
    ("let a = 2\nreturn a\nlet b = 3\nreturn b", "E010"),
    ("let a = 1\nif a > a goto missing\nreturn a", "P005"),
    ("x:\nx:\nlet a = 1\nreturn a", "P004"),
]:
    parsed, error = parse_text(source)
    assert parsed is None and error["code"] == code, (source, parsed, error)

print("frontend textual: 18/18 verificações passaram")
