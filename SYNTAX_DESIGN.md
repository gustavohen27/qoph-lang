# Syntax Design Principles

Qoph uses a compact, familiar surface syntax with its own language identity. The goal is not to imitate Python or invent unfamiliar symbols; it is to make programs easy for LLMs to generate correctly, easy for humans to inspect, and straightforward to lower into canonical IR.

## Principles

1. **Predictable generation:** prefer explicit keywords and regular statement forms over punctuation-heavy or context-sensitive syntax.
2. **Low ambiguity:** keep one canonical spelling for each construct and reject unsupported forms with localized diagnostics.
3. **Compactness with clarity:** minimize unnecessary tokens without making meaning implicit.
4. **Explicit semantics:** types, scope, control flow, inputs, and effects are defined by the language contract, not inferred from surface resemblance to another language.
5. **Frontend equivalence:** textual source and structured JSON must produce the same canonical IR and observable behavior.
6. **Measured evolution:** syntax changes must be justified by paired evaluations of first-attempt success, tokens to success, and total execution cost—not aesthetics alone.

## Current direction

- Keep readable keywords such as `let`, `fn`, and `return`.
- Keep function calls explicit and positional: `name(arg1, arg2)`.
- Keep control flow and block boundaries deterministic.
- Avoid Python-specific compatibility as a design goal.
- Avoid exotic shorthand or multiple spellings for the same operation.
- Preserve existing source compatibility unless a measured benefit justifies a versioned change.

## Example target style

```qoph
fn sum(a, b):
  let result = a + b
  return result

let answer = sum(20, 22)
return answer
```

This example documents the intended style; executable function support is tracked separately in [FUNCTION_DESIGN.md](FUNCTION_DESIGN.md).

## Decision rule

A proposed syntax feature should be accepted only when it improves at least one measurable LLM-facing outcome without creating a disproportionate regression in readability, parser complexity, validation determinism, or compatibility. Prefer the smallest change that achieves the improvement.
