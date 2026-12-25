# Qoph

Qoph is an experimental programming language designed for reliable, efficient code generation by large language models (LLMs).

Its hybrid architecture accepts readable textual source and structured JSON. Both frontends converge on one canonical intermediate representation (IR), which is validated before execution by a reference interpreter or bytecode VM.

## Current status

- IR version: 0.1
- Type: signed 64-bit integer (i64)
- Operations: constants, arithmetic, assignment, explicit host inputs, bounded immutable lists, conditional jumps, and return
- Text frontend: parser.py
- Static validation: validate.py
- Reference runtime: vm.py
- Bytecode runtime: compiled.py
- Function semantics design: FUNCTION_DESIGN.md
- Syntax design principles: SYNTAX_DESIGN.md

## Quick example

```qoph
let a = 6
let b = 7
let product = a * b
return product
```

A program can request values without accessing the environment:

```qoph
input unit_price
input quantity
let total = unit_price * quantity
return total
```

The host supplies values explicitly, for example `run(ir, inputs={"unit_price": 6, "quantity": 7})`.

Lists are immutable and contain at most 64 integers:

```qoph
let a = 10
let b = 20
let index = 1
list values = [a, b]
get selected = values[index]
len count = values
return selected
```

Run a source file with `python parser.py program.qoph`.

Run the test scripts with:

```bash
for test_file in test_*.py; do python "$test_file" || exit 1; done
```

## Documentation

- Architecture: ARCHITECTURE.md
- IR contract: CONTRACT.md
- Text frontend: TEXT_FRONTEND.md
- Syntax design principles: SYNTAX_DESIGN.md
- Benchmark protocol: BENCHMARK.md

Qoph is under active development. The current benchmark harness does not yet establish that Qoph outperforms other LLM-oriented languages.

Function support is being implemented against the bounded, pure i64 design in [FUNCTION_DESIGN.md](FUNCTION_DESIGN.md); the design document is not a claim that runtime support is already available.
