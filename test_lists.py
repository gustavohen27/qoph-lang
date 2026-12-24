"""Bounded immutable list semantics across text, IR, reference VM, and bytecode VM."""
from compiled import compile_ir, run_compiled
from parser import parse_text
from validate import validate_ir
from vm import run

SOURCE = """let a = 10
let b = 20
let index = 1
list values = [a, b]
get selected = values[index]
len count = values
return selected
"""
IR = {
    "ir_version": "0.1",
    "ops": [
        {"op": "let", "name": "a", "value": {"op": "const", "value": 10}},
        {"op": "let", "name": "b", "value": {"op": "const", "value": 20}},
        {"op": "let", "name": "index", "value": {"op": "const", "value": 1}},
        {"op": "list", "name": "values", "items": ["a", "b"]},
        {"op": "get", "name": "selected", "list": "values", "index": "index"},
        {"op": "len", "name": "count", "list": "values"},
        {"op": "ret", "name": "selected"},
    ],
}
assert validate_ir(IR) == {"ok": True}
parsed, error = parse_text(SOURCE)
assert error is None, error
assert parsed == IR
bytecode, error = compile_ir(IR)
assert error is None, error
expected = {"ok": True, "result": 20, "steps": 7}
assert run(IR) == expected
assert run_compiled(bytecode) == expected

# Empty lists are valid and have length zero.
empty = {"ir_version": "0.1", "ops": [
    {"op": "list", "name": "items", "items": []},
    {"op": "len", "name": "size", "list": "items"},
    {"op": "ret", "name": "size"},
]}
empty_code, error = compile_ir(empty)
assert error is None, error
assert run(empty) == run_compiled(empty_code) == {"ok": True, "result": 0, "steps": 3}

# Whitespace around list contents is accepted by the text frontend.
empty_text, error = parse_text("list values = [ ]\nlen size = values\nreturn size")
assert error is None, error
assert run(empty_text) == {"ok": True, "result": 0, "steps": 3}

# Exactly 64 elements are supported.
sixty_four = {"ir_version": "0.1", "ops": [
    {"op": "let", "name": f"v{i}", "value": {"op": "const", "value": i}}
    for i in range(64)
] + [{"op": "list", "name": "xs", "items": [f"v{i}" for i in range(64)]},
     {"op": "len", "name": "size", "list": "xs"},
     {"op": "ret", "name": "size"}]}
sixty_four_code, error = compile_ir(sixty_four)
assert error is None, error
assert run(sixty_four) == run_compiled(sixty_four_code) == {"ok": True, "result": 64, "steps": 67}

# Both negative and too-large indexes fail identically.
for index in (-1, 2):
    bad = {"ir_version": "0.1", "ops": [
        {"op": "let", "name": "a", "value": {"op": "const", "value": 10}},
        {"op": "let", "name": "i", "value": {"op": "const", "value": index}},
        {"op": "list", "name": "xs", "items": ["a"]},
        {"op": "get", "name": "x", "list": "xs", "index": "i"},
        {"op": "ret", "name": "x"},
    ]}
    code, error = compile_ir(bad)
    assert error is None, error
    assert run(bad)["code"] == run_compiled(code)["code"] == "R007"

# Empty-list indexing is also a deterministic bounds error.
empty_get = {"ir_version": "0.1", "ops": [
    {"op": "let", "name": "i", "value": {"op": "const", "value": 0}},
    {"op": "list", "name": "xs", "items": []},
    {"op": "get", "name": "x", "list": "xs", "index": "i"},
    {"op": "ret", "name": "x"},
]}
empty_get_code, error = compile_ir(empty_get)
assert error is None, error
assert run(empty_get)["code"] == run_compiled(empty_get_code)["code"] == "R007"

# The static maximum is 64; 65 is rejected before execution.
many = {"ir_version": "0.1", "ops": [
    {"op": "let", "name": f"v{i}", "value": {"op": "const", "value": i}}
    for i in range(65)
] + [{"op": "list", "name": "xs", "items": [f"v{i}" for i in range(65)]},
     {"op": "ret", "name": "v0"}]}
assert validate_ir(many)["code"] == "E004"

# Lists are not integers; no list nesting, arithmetic, comparison, or return.
bad_programs = [
    [{"op": "list", "name": "xs", "items": []}, {"op": "ret", "name": "xs"}],
    [{"op": "list", "name": "xs", "items": []},
     {"op": "let", "name": "n", "value": {"op": "add", "args": ["xs", "xs"]}},
     {"op": "ret", "name": "n"}],
    [{"op": "list", "name": "xs", "items": []},
     {"op": "list", "name": "ys", "items": ["xs"]},
     {"op": "ret", "name": "ys"}],
    [{"op": "list", "name": "xs", "items": []},
     {"op": "let", "name": "xs", "value": {"op": "const", "value": 1}},
     {"op": "ret", "name": "xs"}],
]
for ops in bad_programs:
    assert validate_ir({"ir_version": "0.1", "ops": ops})["code"] == "E011"

for source in (
    "let a = 1\nlist xs = [a,,a]\nreturn a",
    "let a = 1\nlist xs = [" + ",".join(["a"] * 65) + "]\nreturn a",
):
    _, error = parse_text(source)
    assert error is not None

print("bounded lists: all checks passed")
