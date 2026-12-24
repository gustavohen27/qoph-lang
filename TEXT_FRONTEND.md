# Text Frontend (Qoph 0.2)

The parser.py module converts textual source into IR 0.1 and invokes the same validate_ir function used by the JSON frontend. Textual syntax is never executed directly.

## Syntax

```qoph
let a = 6
let b = 7
if a > b goto choose_a
return b
choose_a:
return a
```

- `input name`: declares a required i64 value supplied by the host at execution time.
- `list name = [a, b]`: creates an immutable list from 0–64 previously defined integer variables; `[]` creates an empty list.
- `get item = name[index]`: reads an element using a zero-based integer index.
- `len count = name`: assigns the list length to an integer variable.
- `let name = integer`: assigns an i64 literal.
- `let name = a + b`, `a - b`, or `a * b`: binary arithmetic.
- `if a > b goto label`: conditional jump.
- `label:`: defines a jump target; labels do not become IR instructions.
- `return name`: returns a variable.
- Blank lines and lines beginning with # are ignored.

## API

```python
from parser import parse_text
ir, error = parse_text(source)
```

On success, returns (ir, None). On failure, returns (None, error). Syntax errors use stage parse and codes P001–P005, with line/column positions when applicable. Semantic errors preserve the IR validator's codes and paths.

## Equivalence and limits

Labels are resolved to IR instruction indexes. Text and JSON inputs pass through the same validator, interpreter, and bytecode compiler. Nested expressions, parentheses, functions, list mutation, nested lists, and external effects are not supported. Lists are immutable and limited to 64 i64 elements. Out-of-range indexes fail deterministically with R007. Inputs are explicit host-provided values only.
