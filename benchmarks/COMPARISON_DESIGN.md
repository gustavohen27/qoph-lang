# Competitive Benchmark Design

## Purpose

This document defines fair comparison tracks for Qoph. It separates general program synthesis, structured-output generation, LLM workflow programming, and systems-language/runtime evaluation. Unlike tools must not be treated as interchangeable.

## 1. Comparison tracks

### Track A — Deterministic program synthesis

The model receives a language-neutral task and must produce a program that computes the required result.

Initial candidates:

- Qoph text frontend.
- Qoph canonical IR/JSON frontend.
- A deliberately restricted Python subset, with a fixed evaluator.
- Blood, the native systems programming language, for tasks in its supported common subset.

This is the primary track for measuring first-attempt generation quality. Every candidate must solve the same task semantics under the same model, prompt budget, decoding settings, attempt policy, and evaluator. Language-specific syntax and toolchain instructions are the only intended prompt differences.

Blood is a conventional general-purpose systems language, not an LLM-specific DSL. Its inclusion tests whether Qoph's representation and constraints help LLMs produce correct programs compared with a modern compiled language. Do not conflate language expressiveness with compiler/runtime performance.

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

### Track D — Compiler and runtime engineering

This track compares compiler/build latency, runtime speed, binary size, memory use, and incremental feedback on equivalent workloads.

Blood is particularly relevant here because it is a native-code and WebAssembly systems language with incremental checking/testing, typed effects, ownership checking, and built-in property-based testing and shrinking. These capabilities are not presently Qoph features. Report them as Blood toolchain capabilities, not as evidence that its generated programs are inherently better or worse.

For this track, compare equivalent algorithms and data structures, use the same hardware and compiler optimization intent, validate identical outputs/checksums, and report warm-up, repetitions, medians/dispersion, compiler versions, and build flags. Keep LLM generation cost separate from compile/runtime cost.

## 2. Initial baseline set

| Candidate | Track | Role |
|---|---|---|
| Qoph text | A | Native textual syntax |
| Qoph IR/JSON | A and B | Canonical structured frontend |
| Restricted Python | A | Familiar general-purpose baseline |
| Blood | A and D | Native systems-language baseline |
| Qoph IR + Outlines | B | Schema-constrained generation |
| Qoph IR + SGLang | B | Grammar/schema-constrained generation |

LMQL and Guidance belong in Track C after workflow tasks are defined. DSPy is a framework baseline there, not a syntax-only competitor.

## 3. Task design

Every task defines a stable ID/version, language-neutral instruction, expected result or error, required capabilities, deterministic evaluator, and common-subset status.

The current ten-task dataset is a smoke-test seed, balanced across arithmetic, branching, loops, and signed 64-bit overflow. Blood tasks must be mapped to a clearly declared common subset: integer widths, overflow behavior, branch/loop semantics, and I/O must be specified explicitly. If a behavior differs, either normalize it in the task contract or exclude that task from the paired comparison. Expand the dataset before statistical claims. Invalid-program diagnosis and repair should be a separate track from first-attempt synthesis.

Do not require a feature from a candidate that does not support it. Mark unsupported tasks as out-of-scope for that candidate or compare only on the declared common subset; never silently count unsupported capability as a model failure.

## 4. Experimental controls

Hold constant exact model/provider version, system and task instructions (changing only the target-language specification), sampling parameters, stop conditions, output budget, retry policy, evaluator version, and time/step limits. Randomize candidate order within each task/repetition.

Preserve raw prompts, raw completions, parsed programs, diagnostics, usage metadata, and evaluator outputs. Never infer token usage from character counts.

For Blood, pin the exact release/compiler commit and toolchain. Blood is currently described by its project as early pre-alpha and subject to breaking changes before 1.0; record this maturity status and do not treat a moving development branch as a stable baseline.

## 5. Required metrics

Generation: success@1, success within retry budget, attempts to first success, provider-reported input/output tokens to success, total tokens, cost, and model latency.

Execution/build: parse/type-check acceptance, semantic correctness, compile/build latency, runtime latency, peak memory, binary size, and deterministic error agreement where semantics align. Report denominators and confidence intervals where sample sizes permit. Do not collapse metrics into a single score without preregistered weights.

## 6. Adapter contract

Each candidate adapter must render a language-specific prompt from a shared task definition, submit it using a shared run configuration, preserve raw completion and provider usage metadata, execute the candidate's real toolchain, and return normalized acceptance, expected-result match, error category/code, runtime duration, and raw artifacts.

Adapters must not silently repair completions or use candidate-specific retries. Constrained decoding is permitted only in Track B and must be explicitly labeled. Blood evaluation must invoke the pinned official compiler/toolchain; a hand-written approximation of Blood semantics is not a valid adapter.

Offline evaluators in `adapters.py` cover Qoph text, Qoph IR/JSON, and restricted Python. They intentionally make no model-provider calls. The Blood adapter is specified separately and remains pending until the compiler is installed in a reproducible environment.

## 7. Current limitations and next sequence

Qoph currently supports i64 arithmetic, assignment, conditional jumps, returns, and bounded execution. It does not yet provide native model calls, strings, general collections, or a complete function system.

1. Freeze the common subset and task/evaluator contract.
2. Verify exact task/repetition pairing in the result aggregator.
3. Expand the task set.
4. Test offline adapters for Qoph text, Qoph IR/JSON, and restricted Python.
5. Add a Blood adapter that invokes a pinned compiler release and records build/runtime metadata.
6. Add optional Outlines/SGLang adapters only where dependencies and runtimes are available.
7. Run model trials only with an already available, affordable model/provider.
8. Publish raw data, exact prompts, versions, environment, and limitations before drawing conclusions.

## References

- Blood project and compiler: https://github.com/anomalyco/blood
- Blood documentation: https://blood-lang.org/
- Blood release history: https://github.com/anomalyco/blood/releases
- LMQL language reference: https://lmql.ai/docs/latest/language/reference.html
- Guidance project: https://github.com/guidance-ai/guidance
- Outlines: https://github.com/dottxt-ai/outlines
- SGLang structured outputs: https://lmsysorg.mintlify.app/docs/advanced_features/structured_outputs
- DSPy: https://github.com/stanfordnlp/dspy
