# Blood Benchmark Adapter

## Scope

Blood is included as a native systems-language baseline, not as an LLM-specific DSL. This adapter measures whether a model can produce correct Blood programs for the shared deterministic task subset. Compiler/build and runtime performance belong to a separate measurement track.

Official project: https://github.com/anomalyco/blood

## Toolchain pinning

- Pin a released Blood version or exact compiler commit for each experiment.
- Record OS, architecture, CPU, Clang/toolchain versions, Blood version, and relevant environment variables.
- Do not install from a moving development branch during a benchmark run.
- The upstream project currently describes Blood as early pre-alpha and warns that syntax and compatibility may change before 1.0. Record that maturity status with the results.

## Supported initial subset

Start with small pure computations using local integer variables, arithmetic, conditionals, and loops. Exclude tasks requiring filesystem/network services, concurrency, macros/derives, package dependencies, or unsupported language features.

The upstream examples show ordinary functions and tests, for example:

```blood
fn page_count(rows: u64) -> u64 { rows / 25 }

test "page count" {
    assert page_count(50) == 2
}
```

Before scoring a task as paired, verify its integer type and overflow semantics against Qoph's signed i64 contract. A Blood u64 task is not semantically equivalent to Qoph i64 merely because both use 64 bits. If exact semantics cannot be aligned, mark the task out of the common subset.

## Execution protocol

1. Create a clean temporary Blood project using the pinned compiler.
2. Save the model completion unchanged as the program source; preserve a separate copy of the raw completion.
3. Use the official compiler and runner. The upstream getting-started flow documents `blood test` and `blood run`; confirm the exact project invocation against the pinned release.
4. Capture stdout, stderr, exit status, compile/check duration, and runtime duration separately.
5. Compare the program's output/checksum with the task's expected result using the shared evaluator.
6. Do not autoformat, repair, rewrite, or retry a completion inside the adapter.
7. Apply identical task timeout and resource limits to all candidates.

## Result fields

In addition to the common JSONL generation record, preserve:

- `blood_version` and compiler commit/release.
- `platform`, `architecture`, and CPU details.
- `compile_exit_code`, `compile_latency_ms`.
- `runtime_exit_code`, `runtime_latency_ms`.
- `stdout`, `stderr`, and normalized evaluator result.
- `binary_size_bytes` when a native binary is produced.

Provider-reported tokens, model latency, and cost remain generation metrics; do not combine them with compile or runtime latency.

## Current status

This document specifies the adapter contract. A runnable Blood adapter has not yet been implemented or executed in this repository environment. Do not report Blood benchmark numbers until the official compiler is available, pinned, and the adapter passes smoke tests.
