# Competitive Benchmark Design

## Purpose

This document defines fair comparison tracks for Qoph. It prevents unlike tools from being treated as interchangeable and separates language-generation quality from constrained decoding, orchestration, and runtime performance.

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
- SGLang structured outputs (including its supported grammar backends).

For a fair comparison, the target schema and semantic evaluator must be identical. Report constrained-decoding setup and backend separately from the target representation. Outlines and SGLang are generation/inference tooling, not standalone general-purpose programming languages.

### Track C — LLM workflow programming

The task involves composing model calls, prompts, constraints, control flow, or multi-step LLM workflows.

Relevant systems include:

- LMQL: a programming/query language for LLM interaction with constrained generation.
- Guidance: a Pythonic programming paradigm for steering generation and interleaving control flow with generation.
- DSPy: a Python framework for composing and optimizing LM programs.
- SGLang: an inference/runtime system that also exposes structured-output constraints.

This track is not yet a valid direct comparison for Qoph: the current Qoph contract has no native model-call, prompt, or orchestration operations. Do not publish Track C rankings until Qoph has a clearly scoped equivalent capability set or the comparison is explicitly framed as a capability-gap study.

## 2. Initial baseline set

For the first reproducible experiment, keep the baseline set small:

| Candidate | Track | Role |
|---|---|---|
| Qoph text | A | Native textual syntax |
| Qoph IR/JSON | A and B | Canonical structured frontend |
| Restricted Python | A | Familiar general-purpose baseline |
| Qoph IR + Outlines | B | Schema-constrained generation |
| Qoph IR + SGLang | B | Grammar/schema-constrained generation |

Add LMQL and Guidance to Track C after defining workflow tasks. Add DSPy as a framework baseline there, not as a syntax-only competitor.

## 3. Task design

Every task must define:

- A stable task ID and version.
- A language-neutral instruction.
- Inputs and expected result, including expected error codes for negative/boundary cases.
- Required capabilities (arithmetic, branching, loops, etc.).
- A deterministic evaluator independent of the candidate implementation.
- Whether the task is in the common capability subset.

The initial five tasks are a smoke-test seed, not a statistically sufficient benchmark. Expand them into balanced categories:

1. Arithmetic and expression construction.
2. Conditional control flow.
3. Bounded loops and iteration.
4. Integer boundaries and expected runtime errors.
5. Variable/data-flow validation.
6. Invalid-program diagnosis and repair (reported separately from first-attempt synthesis).

Do not require a feature from a candidate that does not support it. Mark unsupported tasks as out-of-scope for that candidate or compare only on the declared common subset; never silently count unsupported capability as a model failure.

## 4. Experimental controls

For every paired run, hold constant:

- Exact model identifier and provider-reported version.
- System and task instructions, changing only the target-language specification.
- Sampling parameters, stop conditions, and output-token budget.
- Number of independent repetitions and retry policy.
- Hardware/runtime environment where applicable.
- Evaluator version and time/step limits.

Randomize candidate order within each task/repetition. Preserve raw prompts, raw completions, parsed programs, diagnostics, usage metadata, and evaluator outputs. Never infer token usage from character counts.

Record both generation metrics and execution metrics. A successful trial requires valid parsing/validation, execution within limits, and the expected result (or expected error). Report unsupported tasks separately.

## 5. Required metrics

Generation:
- success@1.
- success within the fixed retry budget.
- attempts to first success.
- provider-reported input/output tokens to success.
- total tokens, cost, and latency across all attempts.

Execution:
- parse and validation acceptance rate.
- semantic correctness rate.
- runtime latency, measured separately from model latency.
- deterministic error-code agreement on negative/boundary cases.

Report denominators and confidence intervals where sample sizes permit. Do not collapse all metrics into one score unless the weighting is preregistered and justified.

## 6. Adapter contract

Each candidate adapter must expose the same logical operations:

1. Render the language-specific task prompt from a shared task definition.
2. Submit the prompt to the selected model using the shared run configuration.
3. Preserve the raw completion and provider usage metadata.
4. Parse/compile/execute using the candidate's real toolchain.
5. Return a normalized result: accepted, expected-result match, error category/code, runtime duration, and raw artifacts.

The adapter must not repair, rewrite, or retry a completion unless that action is part of the predeclared shared retry policy. Candidate-specific constrained decoding is permitted only in Track B and must be explicitly labeled.

## 7. Current limitations and next implementation sequence

Qoph currently supports i64 arithmetic, assignment, conditional jumps, returns, and bounded execution. It does not yet provide native model calls, strings, general collections, or a complete function system. The current five-task dataset is too small for superiority claims.

Implementation order:

1. Freeze the initial common subset and task/evaluator contract.
2. Add stable repetition/trial identifiers to benchmark records so pairing is verifiable, not inferred from task counts alone.
3. Expand the task set with balanced positive, negative, and boundary cases.
4. Implement and test the Qoph text, Qoph IR/JSON, and restricted-Python adapters.
5. Add Track B adapters for Outlines and SGLang only where the environment is available; keep these optional so the core benchmark remains standard-library-only.
6. Run offline adapter/evaluator tests first. Run model trials only with an already available, affordable model/provider; no paid service is required to develop the harness.
7. Publish raw data, exact prompts, versions, environment, and limitations before drawing conclusions.

## References

- LMQL language reference: https://lmql.ai/docs/latest/language/reference.html
- Guidance project: https://github.com/guidance-ai/guidance
- Outlines architecture and structured generation: https://github.com/dottxt-ai/outlines
- SGLang structured outputs: https://lmsysorg.mintlify.app/docs/advanced_features/structured_outputs
- DSPy project: https://github.com/stanfordnlp/dspy
