"""Explicit host input is consistent across JSON, text, interpreter, and bytecode."""
from compiled import compile_ir, run_compiled
from parser import parse_text
from validate import validate_ir

IR = {
    "ir_version": "0.1",
    "ops": [
        {"op": "input", "name": "price"},
        {"op": "input", "name": "quantity"},
        {"op": "let", "name": "total", "value": {"op": "mul", "args": ["price", "quantity"]}},
        {"op": "ret", "name": "total"},
    ],
}
SOURCE = """input price
input quantity
let total = price * quantity
return total
"""

assert validate_ir(IR) == {"ok": True}
parsed, error = parse_text(SOURCE)
assert error is None, error
assert parsed == IR

bytecode, error = compile_ir(IR)
assert error is None, error

from vm import run

expected = {"ok": True, "result": 42, "steps": 4}
assert run(IR, inputs={"price": 6, "quantity": 7}) == expected
assert run_compiled(bytecode, inputs={"price": 6, "quantity": 7}) == expected

for execute in (lambda: run(IR), lambda: run_compiled(bytecode)):
    result = execute()
    assert result["code"] == "R004", result

for values in ({"price": True, "quantity": 7}, {"price": 2**63, "quantity": 7}, []):
    assert run(IR, inputs=values)["code"] == "R005"
    assert run_compiled(bytecode, inputs=values)["code"] == "R005"

for values in ({"price": 6, "quantity": 7, "extra": 1},):
    assert run(IR, inputs=values)["code"] == "R006"
    assert run_compiled(bytecode, inputs=values)["code"] == "R006"

# An input is a definition for definite-assignment analysis.
bad = {"ir_version": "0.1", "ops": [
    {"op": "let", "name": "x", "value": {"op": "add", "args": ["a", "a"]}},
    {"op": "ret", "name": "x"},
]}
assert validate_ir(bad)["code"] == "E002"

# Inputs are declarations, not expressions or ambient reads.
for source in ("input 7\nreturn x", "input x\ninput x\nreturn x"):
    _, error = parse_text(source)
    assert error is not None

print("explicit input: all checks passed")
