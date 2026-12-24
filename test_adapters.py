"""Offline tests for Qoph and restricted-Python benchmark adapters."""
from adapters import evaluate_qoph_ir, evaluate_qoph_text, evaluate_restricted_python

text = """\
let a = 17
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

branch = """\
let a = 21
let b = 8
if a > b goto choose_b
return a
choose_b:
return b
"""
assert evaluate_qoph_text(branch, expected_result=8)["matches_expected"]

loop = """\
let n = 10
let total = 0
let one = 1
let zero = 0
if n > zero goto body
return total
body:
let total = total + n
let n = n - one
if n > zero goto body
return total
"""
assert evaluate_qoph_text(loop, expected_result=55)["matches_expected"]

overflow = """\
let a = 4611686018427387904
let b = 4
let result = a * b
return result
"""
assert evaluate_qoph_text(overflow, expected_error="R003")["matches_expected"]

python_source = """\
a = 17
b = 23
result = a * b
"""
assert evaluate_restricted_python(python_source, expected_result=391)["matches_expected"]

python_loop = """\
n = 10
total = 0
while n > 0:
    total += n
    n -= 1
result = total
"""
assert evaluate_restricted_python(python_loop, expected_result=55)["matches_expected"]
assert not evaluate_restricted_python("import os\nresult = 1", expected_result=1)["accepted"]
assert evaluate_restricted_python(
    "a = 4611686018427387904\nb = 4\nresult = a * b",
    expected_error="R003",
)["matches_expected"]

print("adapters: Qoph text, Qoph IR, and restricted Python passed")
