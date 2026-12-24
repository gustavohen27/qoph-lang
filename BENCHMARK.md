# Reproducible Benchmark for LLM-Oriented Languages

The Qoph benchmark must not assume superiority. It measures code-generation and execution quality against alternatives under equivalent conditions.

## Comparison rules

1. Use the same tasks, exact model/version, parameters, instructions, and limits for every language.
2. Run independent paired trials per task and randomize language order.
3. Use equal repetitions per task. The aggregator rejects unpaired datasets by default. Record all attempts, including failures and corrections.
4. Count success only when the runtime accepts the program and produces the expected result (or expected error for boundary tasks).
5. Record provider-reported token counts and costs; do not present character estimates as token counts.
6. Publish dataset versions, adapters, prompts, raw data, and execution environment.
7. Separate LLM generation performance from runtime performance.

## Dataset and results

benchmarks/tasks.json contains language-neutral tasks. Each adapter translates a task into the language interface and evaluates it with the same semantic criteria. Results use one JSON record per line with task_id, language, format, model, and attempts. Each attempt records success, input_tokens, output_tokens, latency_ms, and cost_usd.

The record ends at the first successful attempt. Metrics include success_at_1, success_any, avg_tokens_to_success, avg_attempts_to_success, avg_tokens_per_trial, avg_cost_usd_per_trial, and avg_latency_ms_per_trial.

Run the standard-library aggregator with `python benchmark.py results.jsonl`.

## Limitations

The initial dataset is small and still needs adapters for competing languages. Results must not be presented as proof of superiority until sample sizes, independent evaluation, and comparison conditions are sufficient and published. Paid model APIs are not required to develop the harness; results from already available models can be imported.
