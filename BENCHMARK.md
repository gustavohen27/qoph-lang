# Reproducible Benchmark for LLM-Oriented Languages

The Qoph benchmark measures code-generation and execution quality under equivalent conditions. It must not assume superiority.

## Comparison tracks

- Program synthesis: Qoph text, Qoph IR/JSON, restricted Python, and Blood on an explicitly declared common subset.
- Structured generation: Qoph IR/JSON, optionally with Outlines or SGLang constrained decoding.
- LLM workflow programming: LMQL, Guidance, DSPy, and SGLang only after Qoph has equivalent workflow capabilities.
- Compiler/runtime: Blood and Qoph backends on equivalent algorithms, with build, runtime, memory, and binary-size metrics reported separately.

Blood is a native systems programming language, not an LLM-specific language. It is included as a strong general-purpose code-generation baseline and a separate compiler/runtime baseline. Its current project documentation labels it early pre-alpha and warns of breaking changes before 1.0. Pin the compiler release/commit for every run.

## Comparison rules

1. Use the same tasks, exact model/version, parameters, instructions, and limits for every language.
2. Run independent paired trials per task and randomize candidate order.
3. Every JSONL record must include an integer `repetition_id`. Pairing is checked by the exact set of `(task_id, repetition_id)` identities, not merely by matching counts.
4. Duplicate task/repetition records within a candidate group are rejected.
5. Count success only when parsing, validation, compilation, and execution produce the expected result (or expected error for boundary tasks).
6. Record provider-reported token counts and costs; never infer token usage from character counts.
7. Publish dataset versions, adapters, prompts, raw data, compiler versions, flags, and execution environment.
8. Separate LLM generation performance from compilation and runtime performance.
9. Declare semantic differences, including integer widths and overflow behavior; do not silently equate incompatible semantics.

## Dataset and results

`benchmarks/tasks.json` contains ten language-neutral tasks across arithmetic, branching, loops, and i64 overflow. It is a smoke-test dataset, not a statistically sufficient benchmark. Every task has a stable ID and version. Blood participation requires a documented mapping to its supported syntax and exact integer semantics before a task is counted as paired.

Offline evaluators are in `adapters.py`:

- `evaluate_qoph_text`: parse and execute Qoph text.
- `evaluate_qoph_ir`: validate and execute canonical IR.
- `evaluate_restricted_python`: execute a deliberately small Python AST subset without `eval()` or `exec()`.

The offline evaluators do not call model APIs. A provider integration must preserve raw completions and provider usage metadata, then pass the completion to the appropriate evaluator. Unsupported features must be reported separately rather than silently scored as model failures. `blood_adapter.py` runs a prepared Blood project with the official CLI, checks an explicit version pin, runs `blood --frozen test`, then `blood --frozen run ENTRY`, and captures outputs and durations. It never installs Blood or emulates its semantics. See `benchmarks/BLOOD_ADAPTER.md`. This is an executable project runner, not yet a model-output-to-Blood project-generation adapter; prepared fixtures alone must not be scored as LLM generation successes.

Each JSONL record contains `task_id`, `repetition_id`, `language`, `format`, `model`, and `attempts`. Each attempt records `success`, `input_tokens`, `output_tokens`, `latency_ms`, and `cost_usd`. A record ends at the first successful attempt.

Metrics include success@1, success within retry budget, average tokens/attempts to success, total tokens, cost, and model latency. Runtime/build latency, memory, and binary size are reported separately and must not be conflated with model latency.

Run the standard-library aggregator with:

```bash
python benchmark.py results.jsonl
```

## Limitations

The dataset is still small and no real paired LLM evaluation has been run by this harness. The Blood project runner exists, but generated-source fixture integration remains pending; Outlines and SGLang constrained-decoding integrations are not yet implemented. Results must not be presented as proof of superiority until sample sizes, independent evaluation, and comparison conditions are sufficient and published. Paid model APIs are not required to develop or test the harness.
