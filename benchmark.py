"""Aggregates paired LLM benchmark trials using only the Python standard library."""
import argparse
import json
import math
from collections import defaultdict


def _non_negative_number(value, field, integer=False):
    valid_type = type(value) is int if integer else type(value) in (int, float)
    if (not valid_type or value < 0
            or (type(value) is float and not math.isfinite(value))):
        raise ValueError(f"{field} must be {'integer' if integer else 'number'} non-negative")
    return value


def validate_trial(trial, line_number=None):
    prefix = f"line {line_number}: " if line_number is not None else ""
    if type(trial) is not dict:
        raise ValueError(prefix + "each record must be a JSON object")
    for field in ("task_id", "repetition_id", "language", "format", "model", "attempts"):
        if field not in trial:
            raise ValueError(prefix + f"missing required field: {field}")
    for field in ("task_id", "language", "format", "model"):
        if type(trial[field]) is not str or not trial[field].strip():
            raise ValueError(prefix + f"{field} must be a non-empty string")
    _non_negative_number(trial["repetition_id"], "repetition_id", integer=True)
    attempts = trial["attempts"]
    if type(attempts) is not list or not attempts:
        raise ValueError(prefix + "attempts must contain at least one attempt")
    normalized = []
    for index, attempt in enumerate(attempts, 1):
        if type(attempt) is not dict or type(attempt.get("success")) is not bool:
            raise ValueError(prefix + f"attempt {index}: provide success as a boolean")
        item = {"success": attempt["success"]}
        for field in ("input_tokens", "output_tokens", "latency_ms"):
            item[field] = _non_negative_number(attempt.get(field), f"attempt {index}.{field}", integer=True)
        item["cost_usd"] = _non_negative_number(attempt.get("cost_usd"), f"attempt {index}.cost_usd")
        if item["success"] and index != len(attempts):
            raise ValueError(prefix + "attempts after the first success are not allowed")
        normalized.append(item)
    return {
        "task_id": trial["task_id"],
        "repetition_id": trial["repetition_id"],
        "language": trial["language"],
        "format": trial["format"],
        "model": trial["model"],
        "attempts": normalized,
    }


def score_trials(trials, require_paired=True):
    groups = defaultdict(list)
    for trial in trials:
        item = validate_trial(trial)
        groups[(item["language"], item["format"], item["model"])].append(item)

    pair_sets = {}
    for group_key, group in groups.items():
        pair_ids = [(item["task_id"], item["repetition_id"]) for item in group]
        if len(pair_ids) != len(set(pair_ids)):
            raise ValueError(f"duplicate task/repetition pair in group: {group_key}")
        pair_sets[group_key] = set(pair_ids)

    if require_paired and len(groups) > 1:
        expected_pairs = next(iter(pair_sets.values()))
        if any(pairs != expected_pairs for pairs in list(pair_sets.values())[1:]):
            raise ValueError("unpaired comparison: every group must contain the same task_id/repetition_id pairs")

    results = []
    for (language, format_name, model), group in sorted(groups.items()):
        successful = [trial for trial in group if any(a["success"] for a in trial["attempts"])]
        token_to_success = []
        attempts_to_success = []
        total_tokens, total_cost, total_latency = 0, 0.0, 0
        for trial in group:
            attempts = trial["attempts"]
            total_tokens += sum(a["input_tokens"] + a["output_tokens"] for a in attempts)
            total_cost += sum(a["cost_usd"] for a in attempts)
            total_latency += sum(a["latency_ms"] for a in attempts)
            success_index = next((i for i, a in enumerate(attempts) if a["success"]), None)
            if success_index is not None:
                used = attempts[:success_index + 1]
                token_to_success.append(sum(a["input_tokens"] + a["output_tokens"] for a in used))
                attempts_to_success.append(success_index + 1)

        count = len(group)
        results.append({
            "language": language,
            "format": format_name,
            "model": model,
            "trials": count,
            "paired_task_repetitions": len(pair_sets[(language, format_name, model)]),
            "success_at_1": sum(t["attempts"][0]["success"] for t in group) / count,
            "success_any": len(successful) / count,
            "avg_tokens_to_success": sum(token_to_success) / len(token_to_success) if token_to_success else None,
            "avg_attempts_to_success": sum(attempts_to_success) / len(attempts_to_success) if attempts_to_success else None,
            "avg_tokens_per_trial": total_tokens / count,
            "avg_cost_usd_per_trial": total_cost / count,
            "avg_latency_ms_per_trial": total_latency / count,
        })
    return results


def load_jsonl(path):
    trials = []
    with open(path, encoding="utf-8") as file:
        for line_number, line in enumerate(file, 1):
            if not line.strip() or line.lstrip().startswith("#"):
                continue
            try:
                raw = json.loads(line)
            except json.JSONDecodeError as error:
                raise ValueError(f"line {line_number}: invalid JSON: {error.msg}") from error
            trials.append(validate_trial(raw, line_number))
    return trials


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Aggregate reproducible Qoph LLM benchmark results.")
    parser.add_argument("jsonl", help="JSONL file with one trial per line")
    args = parser.parse_args()
    try:
        print(json.dumps(score_trials(load_jsonl(args.jsonl)), ensure_ascii=False, indent=2))
    except (OSError, ValueError) as error:
        parser.error(str(error))
