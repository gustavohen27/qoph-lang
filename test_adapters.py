"""Offline tests for Qoph and restricted-Python benchmark adapters."""
from adapters import evaluate_qoph_ir, evaluate_qoph_text, evaluate_restricted_python

text = """let a = 17
let b = 23
let result = a * b
return result
"""
assert evaluate_qoph_text(text, expected_result=391)["matches_expected"]

ir = {"ir_version": "0.1", "ops": [
    {"op": "let", "name": "a", "value": {"op": "const", "value": 17}},
    {"op": "let", "name": "b", "value": {"op": "const", "value": 23}},
    {"op": "let", "name": "result", "value": {"op": "mul", "args": ["a", "b"]}},
    {"op": "ret", "name": "result"},
]}
assert evaluate_qoph_ir(ir, expected_result=391)["matches_expected"]

overflow = """let a = 4611686018427387904
let b = 4
let result = a * b
return result
"""
assert evaluate_qoph_text(overflow, expected_error="R003")["matches_expected"]

python_source = """a = 17
b = 23
result = a * b
"""
assert evaluate_restricted_python(python_source, expected_result=391)["matches_expected"]
assert not evaluate_restricted_python("import os\nresult = 1", expected_result=1)["accepted"]
assert evaluate_restricted_python(
    "a = 4611686018427387904\nb = 4\nresult = a * b",
    expected_error="R003",
)["matches_expected"]

print("adapters: Qoph text, Qoph IR, and restricted Python passed")
