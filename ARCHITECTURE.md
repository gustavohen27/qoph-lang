# Qoph Architecture — Direction 0.2

## Competitive objective

Qoph aims to become a highly effective programming language for LLMs. Claims of superiority must be demonstrated through reproducible benchmarks, not assumed. Core metrics include first-attempt success, tokens to success, correction rate and cost, total cost and latency, and execution reliability.

## Architecture

Qoph uses a hybrid architecture. The intermediate representation (IR) is canonical; textual syntax and structured IR/JSON are equivalent frontends. Both must produce exactly the same canonical program before validation and execution.

## Pipeline

1. Frontends: structured JSON/IR and readable textual source.
2. Normalization: both frontends converge on the same canonical IR.
3. Static validation: version, structure, types, names, control flow, limits, and capabilities.
4. Bytecode compilation: validated IR is compiled into compact instructions.
5. Runtime: the reference interpreter and bytecode VM must agree on results and diagnostics.
6. Diagnostics: stable structured errors with codes, paths or source positions, messages, and actionable hints.

## LLM-oriented principles

- One canonical representation per operation.
- Short names and unambiguous syntax.
- No implicit coercions.
- Deterministic, localized errors.
- Explicit size, step, and time limits.
- Semantic equivalence between interpreter and bytecode.
- No external effects unless introduced through explicit capabilities.
- Measure total cost and success rate, not token count or speed in isolation.

## Initial type system

The initial version supports only signed 64-bit integers (i64). const, add, sub, and mul consume or produce i64. Overflow is a runtime error (R003). Booleans, strings, lists, and implicit coercions are out of scope for this stage.

## Current IR operations

const, add, sub, mul, let, if_gt, and ret. The text frontend supports integer assignments, binary +, -, and * expressions, conditional jumps, labels, and returns. Blank lines and lines beginning with # are ignored.

## Next steps

1. Harden frontend equivalence tests.
2. Add explicit input without implicit environment access.
3. Introduce bounded lists with fully specified semantics.
4. Implement the specified pure i64 function extension (see FUNCTION_DESIGN.md), then test recursion, local frames, and interpreter/bytecode equivalence.
5. Add explicit capabilities for external operations.
6. Add expect and deterministic shrinking.
7. Publish paired benchmarks across languages, formats, and model versions.

Every feature must include contract/schema updates where applicable, static rejection of invalid forms, interpreter/bytecode equivalence, positive/negative/boundary tests, and benchmark coverage.


## Function extension design

The first function extension is specified in [FUNCTION_DESIGN.md](FUNCTION_DESIGN.md). It preserves existing programs, uses explicit positional i64 arguments, isolated local frames, and a bounded call stack. Function execution shares the host's global step and time budgets; functions cannot access host inputs, lists, or external effects.
