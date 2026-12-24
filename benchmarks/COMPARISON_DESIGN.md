# Competitive Benchmark Design

## Purpose

This document defines fair comparison tracks for Qoph. It separates general program synthesis, structured-output generation, LLM workflow programming, and runtime performance. Unlike tools must not be treated as interchangeable.

## 1. Comparison tracks

### Track A — Deterministic program synthesis

The model receives a language-neutral task and must produce a program that computes the required result.

Initial candidates:

- Qoph text frontend.
- Qoph canonical IR/JSON frontend.
- A deliberately restricted Python subset, with a fixed evaluator.

This is the primary track for the current Qoph implementation. All candidates must solve the same task semantics, under the same model, prompt budget, decoding settings, attempt policy, and evaluator.

LMQL may be included only for tasks expressible as ordinary deterministic programs in its supported execution model. Its LLM-query capabilities must not be counted as equivalent runtime features in this track.

### Track B — Structured-output generation

The task is to generate a valid structured representation, not to execute a general program.

Candidates include:

- Qoph IR/JSON with ordinary generation.
- Qoph IR/JSON with schema-constrained generation.
- Outlines structured generation.
- SGLang structured outputs and grammar backends.

The target schema and semantic evaluator must be identical. Constrained-decoding setup and backend must be reported separately from the target representation. Outlines and SGLang are generation/inference tooling, not standalone general-purpose programming languages.

### Track C — LLM workflow programming

The task involves composing model calls, prompts, constraints, control flow, or multi-step LLM workflows.

Relevant systems include LMQL, Guidance, DSPy, and SGLang. This is not yet a direct comparison for Qoph: the current Qoph contract has no native model-call, prompt, or orchestration operations. Do not publish Track C rankings until Qoph has an explicitly scoped equivalent capability set.

## 2. Initial baseline set

| Candidate | Track | Role |
|---|---|---|
| Qoph text | A | Native textual syntax |
| Qoph IR/JSON | A and B | Canonical structured frontend |
| Restricted Python | A | Familiar general-purpose baseline |
| Qoph IR + Outlines | B | Schema-constrained generation |
| Qoph IR + SGLang | B | Grammar/schema-constrained generation |

LMQL and Guidance belong in Track C after workflow tasks are defined. DSPy is a framework baseline there, not a syntax-only competitor.

## 3. Task design

Every task defines a stable ID/version, language-neutral instruction, expected result or error, required capabilities, deterministic evaluator, and common-subset status.

The current ten-task dataset is a smoke-test seed, balanced across arithmetic, branching, loops, and signed 64-bit overflow. Expand it before statistical claims. Invalid-program diagnosis and repair should be a separate track from first-attempt synthesis.

Do not require a feature from a candidate that does not support it. Mark unsupported tasks as out-of-scope for that candidate or compare only on the declared common subset; never silently count unsupported capability as a model failure.

## 4. Experimental controls

Hold constant exact model/provider version, system and task instructions (changing only the target-language specification), sampling parameters, stop conditions, output budget, retry policy, evaluator version, and time/step limits. Randomize candidate order within each task/repetition.

Preserve raw prompts, raw completions, parsed programs, diagnostics, usage metadata, and evaluator outputs. Never infer token usage from character counts.

## 5. Required metrics

Generation: success@1, success within retry budget, attempts to first success, provider-reported input/output tokens to success, total tokens, cost, and model latency.

Execution: parse/validation acceptance, semantic correctness, runtime latency, and deterministic error-code agreement. Report denominators and confidence intervals where sample sizes permit. Do not collapse metrics into a single score without preregistered weights.

## 6. Adapter contract

Each candidate adapter must render a language-specific prompt from a shared task definition, submit it using a shared run configuration, preserve raw completion and provider usage metadata, execute the candidate's real toolchain, and return normalized acceptance, expected-result match, error category/code, runtime duration, and raw artifacts.

Adapters must not silently repair completions or use candidate-specific retries. Constrained decoding is permitted only in Track B and must be explicitly labeled.

Offline evaluators in `adapters.py` cover Qoph text, Qoph IR/JSON, and restricted Python. They intentionally make no model-provider calls. Provider integrations can be added without making the core harness dependent on paid services.

## 7. Current limitations and next sequence

Qoph currently supports i64 arithmetic, assignment, conditional jumps, returns, and bounded execution. It does not yet provide native model calls, strings, general collections, or a complete function system.

1. Freeze the common subset and task/evaluator contract.
2. Verify exact task/repetition pairing in the result aggregator.
3. Expand the task set.
4. Test offline adapters for Qoph text, Qoph IR/JSON, and restricted Python.
5. Add optional Outlines/SGLang adapters only where dependencies and runtimes are available.
6. Run model trials only with an already available, affordable model/provider.
7. Publish raw data, exact prompts, versions, environment, and limitations before drawing conclusions.

## References

- LMQL language reference: https://lmql.ai/docs/latest/language/reference.html
- Guidance project: https://github.com/guidance-ai/guidance
- Outlines: https://github.com/dottxt-ai/outlines
- SGLang structured outputs: https://lmsysorg.mintlify.app/docs/advanced_features/structured_outputs
- DSPy: https://github.com/stanfordnlp/dspy
