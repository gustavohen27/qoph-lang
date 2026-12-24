# Blood Adapter

The optional adapter executes a **prepared Blood project** with the official Blood CLI. It does not translate or emulate Blood source, install toolchains, or synthesize project manifests.

## Requirements

- Install Blood manually using its official instructions: https://github.com/anomalyco/blood
- Pin the compiler release for each experiment. The initial comparison pin is `0.0.22`.
- Prepare a valid project with `package.blood`, source files, tests, and a runnable entry point.
- Treat the project as trusted code. Blood's security documentation warns that its pre-alpha ownership checker has known gaps and native code is not a sandbox.

## Run

```bash
python blood_adapter.py ./prepared-blood-project app.main \
  --expected-version 0.0.22 \
  --expected-stdout 42
```

The adapter runs `blood --version`, verifies the version pin, then runs `blood --frozen test` and `blood --frozen run ENTRY`. It compares stdout after trimming surrounding whitespace. Every step records the command, exit code, stdout, stderr, duration, and timeout state. Environment metadata records OS, architecture, processor, Python version, executable path, and compiler version output.

A missing CLI is reported as `tool_missing`; the adapter never installs it. The frozen flag prevents Blood from syncing project edits into its store during these checks.

## Benchmark integration boundary

This adapter currently evaluates a prepared project, not arbitrary model-generated source in isolation. A benchmark task needs a trusted, versioned project template and a documented insertion point for generated code before it can count as a paired LLM-generation result. A hand-written prepared project is not a model-generation success.

Qoph currently specifies signed i64 with overflow detection. Blood supports signed and unsigned integer types; tasks must explicitly use `i64` and verify matching overflow behavior. Do not count `u64` as semantically equivalent.

Blood is early pre-alpha and does not promise backward compatibility before 1.0. Pin compiler and project versions in every published result. Official sources: https://github.com/anomalyco/blood and https://github.com/anomalyco/blood/releases.
