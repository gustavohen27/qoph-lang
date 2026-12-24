# Qoph

Qoph is an experimental programming language designed for reliable, efficient code generation by large language models (LLMs).

Its hybrid architecture accepts readable textual source and structured JSON. Both frontends converge on one canonical intermediate representation (IR), which is validated before execution by a reference interpreter or bytecode VM.

## Current status

- IR version: 0.1
- Type: signed 64-bit integer (i64)
- Operations: constants, addition, subtraction, multiplication, assignment, conditional jumps, and return
- Text frontend: parser.py
- Static validation: validate.py
- Reference runtime: vm.py
- Bytecode runtime: compiled.py

## Quick example

```qoph
let a = 6
let b = 7
let product = a * b
return product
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
- Benchmark protocol: BENCHMARK.md

Qoph is under active development. The current benchmark harness does not yet establish that Qoph outperforms other LLM-oriented languages.
