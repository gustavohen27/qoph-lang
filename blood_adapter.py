"""Optional runner for prepared projects using the official Blood CLI."""
from __future__ import annotations
import argparse
import json
import platform
import shutil
import subprocess
import time
from pathlib import Path


def _run(command, cwd, timeout_seconds):
    started = time.perf_counter()
    try:
        result = subprocess.run(command, cwd=cwd, text=True, encoding="utf-8",
            errors="replace", capture_output=True, timeout=timeout_seconds, check=False)
        return {"command": command, "returncode": result.returncode, "stdout": result.stdout,
            "stderr": result.stderr, "duration_ms": round((time.perf_counter()-started)*1000, 3),
            "timed_out": False}
    except subprocess.TimeoutExpired as error:
        decode = lambda value: value.decode("utf-8", "replace") if isinstance(value, bytes) else (value or "")
        return {"command": command, "returncode": None, "stdout": decode(error.stdout),
            "stderr": decode(error.stderr), "duration_ms": round((time.perf_counter()-started)*1000, 3),
            "timed_out": True}


def evaluate_blood_project(project_dir, entry, expected_stdout, expected_version,
                           timeout_seconds=60, executable="blood"):
    """Run tests and entry point in a prepared project with an explicitly pinned CLI."""
    project = Path(project_dir).resolve()
    if not project.is_dir():
        raise ValueError("project_dir must be an existing directory")
    if not isinstance(entry, str) or not entry.strip():
        raise ValueError("entry must be a non-empty Blood entry point")
    if not isinstance(expected_version, str) or not expected_version.strip():
        raise ValueError("expected_version is required")
    if timeout_seconds <= 0:
        raise ValueError("timeout_seconds must be positive")
    metadata = {"adapter": "qoph-blood-adapter-v1", "expected_version": expected_version,
        "platform": platform.platform(), "system": platform.system(), "machine": platform.machine(),
        "processor": platform.processor(), "python_version": platform.python_version()}
    binary = shutil.which(executable)
    if binary is None:
        return {"status": "tool_missing", "metadata": metadata, "steps": []}
    version = _run([binary, "--version"], project, timeout_seconds)
    metadata["blood_version_output"] = version["stdout"].strip()
    metadata["blood_executable"] = binary
    if version["returncode"] != 0 or version["timed_out"]:
        return {"status": "version_check_failed", "metadata": metadata, "steps": [version]}
    if expected_version not in version["stdout"]:
        return {"status": "version_mismatch", "metadata": metadata, "steps": [version]}
    tests = _run([binary, "--frozen", "test"], project, timeout_seconds)
    steps = [version, tests]
    if tests["returncode"] != 0 or tests["timed_out"]:
        return {"status": "tests_failed", "metadata": metadata, "steps": steps}
    run = _run([binary, "--frozen", "run", entry], project, timeout_seconds)
    steps.append(run)
    if run["timed_out"]:
        status = "run_timeout"
    elif run["returncode"] != 0:
        status = "run_failed"
    elif run["stdout"].strip() != str(expected_stdout).strip():
        status = "wrong_output"
    else:
        status = "success"
    return {"status": status, "metadata": metadata, "steps": steps}


def main():
    parser = argparse.ArgumentParser(description="Run a prepared Blood benchmark project.")
    parser.add_argument("project_dir")
    parser.add_argument("entry", help="Blood entry point, e.g. app.main")
    parser.add_argument("--expected-stdout", required=True)
    parser.add_argument("--expected-version", required=True)
    parser.add_argument("--timeout", type=float, default=60)
    parser.add_argument("--executable", default="blood")
    args = parser.parse_args()
    try:
        result = evaluate_blood_project(args.project_dir, args.entry, args.expected_stdout,
            args.expected_version, args.timeout, args.executable)
    except (OSError, ValueError) as error:
        parser.error(str(error))
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["status"] == "success" else 1


if __name__ == "__main__":
    raise SystemExit(main())
