"""Tests for the benchmark aggregator."""
from benchmark import score_trials, validate_trial

sample = [
    {"task_id": "arith", "repetition_id": 0, "language": "Qoph", "format": "text", "model": "model-x",
     "attempts": [
         {"success": False, "input_tokens": 10, "output_tokens": 5, "latency_ms": 100, "cost_usd": 0.001},
         {"success": True, "input_tokens": 10, "output_tokens": 3, "latency_ms": 80, "cost_usd": 0.001},
     ]},
    {"task_id": "branch", "repetition_id": 0, "language": "Qoph", "format": "text", "model": "model-x",
     "attempts": [
         {"success": True, "input_tokens": 8, "output_tokens": 4, "latency_ms": 60, "cost_usd": 0.0005},
     ]},
]
result = score_trials(sample)
assert len(result) == 1
row = result[0]
assert row["trials"] == 2
assert row["paired_task_repetitions"] == 2
assert row["success_at_1"] == 0.5
assert row["success_any"] == 1.0
assert row["avg_tokens_to_success"] == 20.0
assert row["avg_attempts_to_success"] == 1.5
assert row["avg_tokens_per_trial"] == 20.0
assert row["avg_cost_usd_per_trial"] == 0.00125
assert row["avg_latency_ms_per_trial"] == 120.0

# Cross-language comparisons require identical task/repetition identities.
competitor = [{**trial, "language": "Python"} for trial in sample]
assert len(score_trials(sample + competitor)) == 2
unpaired = [{**sample[0], "repetition_id": 1, "language": "Python"}]
try:
    score_trials(sample + unpaired)
except ValueError:
    pass
else:
    raise AssertionError("unpaired task/repetition identities should be rejected")

# A group cannot contain duplicate records for the same task/repetition.
try:
    score_trials(sample + [sample[0]])
except ValueError:
    pass
else:
    raise AssertionError("duplicate task/repetition identity should be rejected")

# A successful attempt ends the trial record.
completed_then_more = {**sample[1], "attempts": sample[1]["attempts"] + sample[0]["attempts"][:1]}
try:
    validate_trial(completed_then_more)
except ValueError:
    pass
else:
    raise AssertionError("attempts after success should be rejected")

invalid = dict(sample[0])
invalid["attempts"] = []
try:
    validate_trial(invalid)
except ValueError:
    pass
else:
    raise AssertionError("empty attempts should be rejected")

missing_repetition = dict(sample[0])
missing_repetition.pop("repetition_id")
try:
    validate_trial(missing_repetition)
except ValueError:
    pass
else:
    raise AssertionError("repetition_id must be required")

# NaN and infinity must never enter published JSON metrics.
for invalid_cost in (float("nan"), float("inf"), float("-inf")):
    non_finite = {**sample[1], "attempts": [{**sample[1]["attempts"][0], "cost_usd": invalid_cost}]}
    try:
        validate_trial(non_finite)
    except ValueError:
        pass
    else:
        raise AssertionError("non-finite cost must be rejected")

print("benchmark: aggregation, pairing, and finite-metric checks passed")
