# Qoph IR 0.1 Contract

IR 0.1 supports eleven operations: const, add, sub, mul, let, input, list, get, len, if_gt, and ret.

| Operation | Shape | Meaning |
|---|---|---|
| const | `{"op":"const","value":2}` | Produces an integer |
| add | `{"op":"add","args":["a","b"]}` | Computes a + b |
| sub | `{"op":"sub","args":["a","b"]}` | Computes a - b |
| mul | `{"op":"mul","args":["a","b"]}` | Computes a * b |
| let | `{"op":"let","name":"x","value":...}` | Creates or updates x |
| input | `{"op":"input","name":"x"}` | Reads the host-provided i64 value named x |
| list | `{"op":"list","name":"xs","items":["a","b"]}` | Creates an immutable list of i64 values |
| get | `{"op":"get","name":"x","list":"xs","index":"i"}` | Reads an element at a zero-based i64 index |
| len | `{"op":"len","name":"n","list":"xs"}` | Produces the list length as i64 |
| if_gt | `{"op":"if_gt","args":["a","b"],"target":4}` | Jumps to ops[4] when a > b |
| ret | `{"op":"ret","name":"x"}` | Returns x and terminates |

## Validation rules

- The final operation must be ret.
- Jump targets are zero-based indexes into ops.
- Every instruction must be reachable.
- A variable must be defined on every path leading to its use.
- Scalar values and list elements are signed 64-bit integers; overflow is an error.
- Lists are immutable, contain 0–64 elements, and are created from already-defined integer variables.
- `get` uses zero-based indexing. Negative indexes and indexes greater than or equal to the list length fail with R007; there is no negative-index wrapping.
- `len` returns the number of elements. Lists cannot be returned directly, nested, compared, or used as arithmetic operands. List and integer variable names must be distinct.
- `input` declares a required host-supplied value. It has no default and does not read process, environment, files, or network.
- The host passes inputs as a mapping from declared names to i64 integers. Missing inputs fail with R004; malformed input mappings or values fail with R005; undeclared extra keys fail with R006.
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
| E011 | Invalid list type, name reuse, or list operation |

## Runtime error codes

| Code | Meaning | Default limit |
|---|---|---|
| R001 | Step limit exceeded | 1,000 |
| R002 | Execution time limit exceeded | 100 ms |
| R003 | Integer overflow | Signed 64-bit range |
| R004 | Required host input is missing | Every declared input must be supplied |
| R005 | Invalid host input mapping or value | Named signed 64-bit integers only |
| R006 | Unknown host input key | Supply only declared input names |
| R007 | List index out of bounds | Use an index from 0 through length - 1 |

Runtime limits are controlled by the host. Programs have no filesystem, network, or import operations.
