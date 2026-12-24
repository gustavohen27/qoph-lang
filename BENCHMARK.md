# Reproducible Benchmark for LLM-Oriented Languages

The Qoph benchmark measures code-generation and execution quality under equivalent conditions. It must not assume superiority.

## Comparison rules

1. Use the same tasks, exact model/version, parameters, instructions, and limits for every language.
2. Run independent paired trials per task and randomize candidate order.
3. Every JSONL record must include an integer `repetition_id`. Pairing is checked by the exact set of `(task_id, repetition_id)` identities, not merely by matching counts.
4. Duplicate task/repetition records within a candidate group are rejected.
5. Count success only when parsing, validation, and execution produce the expected result (or expected error for boundary tasks).
6. Record provider-reported token counts and costs; never infer token usage from character counts.
7. Publish dataset versions, adapters, prompts, raw data, and execution environment.
8. Separate LLM generation performance from runtime performance.

## Dataset and results

`benchmarks/tasks.json` contains ten language-neutral tasks across arithmetic, branching, loops, and i64 overflow. It is a smoke-test dataset, not a statistically sufficient benchmark. Every task has a stable ID and version.

Offline evaluators are in `adapters.py`:

- `evaluate_qoph_text`: parse and execute Qoph text.
- `evaluate_qoph_ir`: validate and execute canonical IR.
- `evaluate_restricted_python`: execute a deliberately small Python AST subset without `eval()` or `exec()`.

The adapters do not call model APIs. A provider integration must preserve raw completions and provider usage metadata, then pass the completion to the appropriate evaluator. Unsupported features must be reported separately rather than silently scored as model failures.

Each JSONL record contains `task_id`, `repetition_id`, `language`, `format`, `model`, and `attempts`. Each attempt records `success`, `input_tokens`, `output_tokens`, `latency_ms`, and `cost_usd`. A record ends at the first successful attempt.

Metrics include success@1, success within retry budget, average tokens/attempts to success, total tokens, cost, and latency. Runtime latency is reported separately by the adapter and must not be conflated with model latency.

Run the standard-library aggregator with:

```bash
python benchmark.py results.jsonl
```

## Limitations

The dataset is still small and no real paired LLM evaluation has been run by this harness. Outlines and SGLang constrained-decoding adapters remain optional follow-up work. Results must not be presented as proof of superiority until sample sizes, independent evaluation, and comparison conditions are sufficient and published. Paid model APIs are not required to develop or test the harness.
