"""Offline adapters for evaluating candidate-language completions.

No model API is called here. Provider integrations should record raw usage metadata
and pass the resulting completion to one of these deterministic evaluators.
"""
import ast
import operator
import time

from parser import parse_text
from validate import validate_ir
from vm import run as run_qoph

LOW, HIGH = -(2**63), 2**63 - 1
BINARY = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul}


class EvaluationFault(Exception):
    def __init__(self, code):
        self.code = code


def _result(accepted, matches, error_code=None, value=None, runtime_ms=0.0):
    return {
        "accepted": accepted,
        "matches_expected": matches,
        "error_code": error_code,
        "result": value,
        "runtime_ms": runtime_ms,
    }


def _matches(output, expected_result, expected_error):
    if expected_error is not None:
        return output.get("code") == expected_error
    return output.get("ok") is True and output.get("result") == expected_result


def evaluate_qoph_text(source, expected_result=None, expected_error=None):
    started = time.perf_counter()
    program, error = parse_text(source)
    if error:
        return _result(False, _matches(error, expected_result, expected_error),
                       error.get("code"), runtime_ms=(time.perf_counter() - started) * 1000)
    output = run_qoph(program)
    return _result(output.get("ok", False),
                   _matches(output, expected_result, expected_error),
                   output.get("code"), output.get("result"),
                   (time.perf_counter() - started) * 1000)


def evaluate_qoph_ir(program, expected_result=None, expected_error=None):
    started = time.perf_counter()
    checked = validate_ir(program)
    if not checked["ok"]:
        return _result(False, _matches(checked, expected_result, expected_error),
                       checked.get("code"), runtime_ms=(time.perf_counter() - started) * 1000)
    output = run_qoph(program)
    return _result(output.get("ok", False),
                   _matches(output, expected_result, expected_error),
                   output.get("code"), output.get("result"),
                   (time.perf_counter() - started) * 1000)


class RestrictedPython:
    """Small AST interpreter; never calls eval(), exec(), or Python builtins."""

    def __init__(self, max_steps=1000):
        self.env = {}
        self.max_steps = max_steps
        self.steps = 0

    def tick(self):
        self.steps += 1
        if self.steps > self.max_steps:
            raise EvaluationFault("R001")

    def expression(self, node):
        if isinstance(node, ast.Constant) and type(node.value) is int:
            return node.value
        if isinstance(node, ast.Name):
            if node.id not in self.env:
                raise EvaluationFault("PY001")
            return self.env[node.id]
        if isinstance(node, ast.BinOp) and type(node.op) in BINARY:
            left, right = self.expression(node.left), self.expression(node.right)
            value = BINARY[type(node.op)](left, right)
            if not LOW <= value <= HIGH:
                raise EvaluationFault("R003")
            return value
        if isinstance(node, ast.Compare) and len(node.ops) == 1 and isinstance(node.ops[0], ast.Gt):
            return self.expression(node.left) > self.expression(node.comparators[0])
        raise EvaluationFault("PY002")

    def statements(self, nodes):
        for node in nodes:
            self.tick()
            if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
                self.env[node.targets[0].id] = self.expression(node.value)
            elif isinstance(node, ast.AugAssign) and isinstance(node.target, ast.Name) and type(node.op) in BINARY:
                current = self.expression(node.target)
                value = BINARY[type(node.op)](current, self.expression(node.value))
                if not LOW <= value <= HIGH:
                    raise EvaluationFault("R003")
                self.env[node.target.id] = value
            elif isinstance(node, ast.If):
                branch = node.body if self.expression(node.test) else node.orelse
                self.statements(branch)
            elif isinstance(node, ast.While):
                iterations = 0
                while self.expression(node.test):
                    iterations += 1
                    if iterations > self.max_steps:
                        raise EvaluationFault("R001")
                    self.statements(node.body)
                self.statements(node.orelse)
            else:
                raise EvaluationFault("PY002")


def evaluate_restricted_python(source, expected_result=None, expected_error=None):
    started = time.perf_counter()
    try:
        tree = ast.parse(source, mode="exec")
        if any(isinstance(node, (ast.Import, ast.ImportFrom, ast.FunctionDef, ast.AsyncFunctionDef,
                                 ast.ClassDef, ast.Call, ast.Attribute, ast.Subscript,
                                 ast.Lambda, ast.Global, ast.Nonlocal)) for node in ast.walk(tree)):
            raise EvaluationFault("PY002")
        interpreter = RestrictedPython()
        interpreter.statements(tree.body)
        if "result" not in interpreter.env:
            raise EvaluationFault("PY003")
        output = {"ok": True, "result": interpreter.env["result"]}
    except EvaluationFault as error:
        output = {"ok": False, "code": error.code}
    except (SyntaxError, RecursionError):
        output = {"ok": False, "code": "PY002"}
    return _result(output.get("ok", False),
                   _matches(output, expected_result, expected_error),
                   output.get("code"), output.get("result"),
                   (time.perf_counter() - started) * 1000)
