# Function Design (IR 0.1 additive extension)

This document fixes the first function semantics before implementation. Functions are deliberately small and pure: they accept and return only signed 64-bit integers. Lists, host inputs, and external capabilities are not available inside function bodies in this first iteration.

## Canonical representation

The existing `ir_version: "0.1"` and top-level `ops` remain unchanged for programs without functions. Programs that declare functions add an optional top-level `functions` array:

```json
{
  "ir_version": "0.1",
  "functions": [
    {
      "name": "sum",
      "params": ["a", "b"],
      "ops": [
        {"op": "let", "name": "result", "value": {"op": "add", "args": ["a", "b"]}},
        {"op": "ret", "name": "result"}
      ]
    }
  ],
  "ops": [
    {"op": "let", "name": "x", "value": {"op": "const", "value": 20}},
    {"op": "let", "name": "y", "value": {"op": "const", "value": 22}},
    {"op": "let", "name": "answer", "value": {"op": "call", "function": "sum", "args": ["x", "y"]}},
    {"op": "ret", "name": "answer"}
  ]
}
```

The top-level `ops` is the entry point. A function call is a `let` value whose shape is `{"op":"call","function":"name","args":["arg", ...]}`. Function names occupy a namespace separate from local variables.

## Semantics

- Functions are named, non-overloaded declarations. Names are unique.
- All declarations are collected before validation of calls, so forward calls and direct/mutual recursion are supported.
- Calls use positional arguments and exact arity. No defaults, variadics, closures, or first-class function values.
- Parameters and local variables are function-local. A function cannot read or modify caller locals or entry-point variables except through arguments. Each invocation receives a fresh frame.
- Parameters are immutable bindings. A local may not redeclare a parameter or another local. Shadowing is rejected rather than resolved implicitly.
- Function bodies support integer constants, integer arithmetic, conditional jumps, calls, and return. They do not support `input`, lists, or external effects in this iteration.
- Every reachable path must terminate in a return. `return` exits only the current invocation.
- Functions return exactly one i64. Lists and other values cannot be passed or returned.
- Recursion is permitted with a host-enforced maximum call depth of 32. The same global instruction-step and wall-clock budgets cover the entry point and every nested call.
- The entry point retains existing `input` and bounded-list behavior. It may call functions; functions remain pure.
- Maximum declarations: 64 functions. Maximum parameters per function: 16. The global instruction ceiling remains 1,000 across the complete IR document.

## Deterministic diagnostics

The implementation will reserve validator codes `E012` onward for malformed declarations, duplicate names, invalid function-local scope, unknown functions, and wrong arity. Runtime code `R008` denotes call-depth exhaustion. Function and instruction paths must identify the declaration and operation. The interpreter and bytecode VM must return identical result/error objects, including step counts.

## Text syntax

The text frontend will use explicit blocks:

```qoph
fn sum(a, b):
  let result = a + b
  return result

let x = 20
let y = 22
let answer = sum(x, y)
return answer
```

Indentation is not semantically significant inside a function; the `fn name(params):` header opens a block and the next top-level declaration or end-of-file closes it. Function calls are only valid as the right-hand side of `let`. Nested function declarations are not supported.

## Required acceptance tests

1. Existing programs without functions remain byte-for-byte IR compatible.
2. JSON and text frontends produce identical canonical IR.
3. One- and multi-parameter calls, forward calls, nested calls, direct recursion, and mutual recursion.
4. Fresh local frames, parameter immutability, and rejection of caller-local access.
5. Unknown function, duplicate declaration, duplicate parameter/local, and wrong-arity rejection.
6. Missing return, unreachable code, invalid jump targets, and invalid function-body operations.
7. Recursion-depth, global-step, and wall-clock limits.
8. Identical interpreter/bytecode results, errors, and step counts for all cases.
