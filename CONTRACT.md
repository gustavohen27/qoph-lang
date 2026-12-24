# Qoph IR 0.1 Contract

IR 0.1 supports seven operations: const, add, sub, mul, let, if_gt, and ret.

| Operation | Shape | Meaning |
|---|---|---|
| const | `{"op":"const","value":2}` | Produces an integer |
| add | `{"op":"add","args":["a","b"]}` | Computes a + b |
| sub | `{"op":"sub","args":["a","b"]}` | Computes a - b |
| mul | `{"op":"mul","args":["a","b"]}` | Computes a * b |
| let | `{"op":"let","name":"x","value":...}` | Creates or updates x |
| if_gt | `{"op":"if_gt","args":["a","b"],"target":4}` | Jumps to ops[4] when a > b |
| ret | `{"op":"ret","name":"x"}` | Returns x and terminates |

## Validation rules

- The final operation must be ret.
- Jump targets are zero-based indexes into ops.
- Every instruction must be reachable.
- A variable must be defined on every path leading to its use.
- Only signed 64-bit integers are supported; overflow is an error.
- JSON floats, exponent-form numbers, and duplicate object keys are rejected.
- Input files are limited to 1 MiB and programs to 1,000 operations.

## Validator error codes

| Code | Meaning |
|---|---|
| E001 | Missing or unknown key |
| E002 | Undefined variable |
| E003 | Unknown or misplaced operation |
| E004 | Invalid type, name, or argument count |
| E005 | Unsupported version |
| E007 | Final operation is not ret |
| E008 | Invalid JSON, duplicate key, or oversized file |
| E009 | Invalid jump target |
| E010 | Unreachable instruction |

## Runtime error codes

| Code | Meaning | Default limit |
|---|---|---|
| R001 | Step limit exceeded | 1,000 |
| R002 | Execution time limit exceeded | 100 ms |
| R003 | Integer overflow | Signed 64-bit range |

Runtime limits are controlled by the host. Programs have no filesystem, network, or import operations.
