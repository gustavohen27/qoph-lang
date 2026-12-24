"""Testes do agregador de benchmarks."""
from benchmark import score_trials, validate_trial

sample = [
    {"task_id": "arith", "language": "Qoph", "format": "text", "model": "model-x",
     "attempts": [
         {"success": False, "input_tokens": 10, "output_tokens": 5, "latency_ms": 100, "cost_usd": 0.001},
         {"success": True, "input_tokens": 10, "output_tokens": 3, "latency_ms": 80, "cost_usd": 0.001},
     ]},
    {"task_id": "branch", "language": "Qoph", "format": "text", "model": "model-x",
     "attempts": [
         {"success": True, "input_tokens": 8, "output_tokens": 4, "latency_ms": 60, "cost_usd": 0.0005},
     ]},
]
result = score_trials(sample)
assert len(result) == 1
row = result[0]
assert row["trials"] == 2
assert row["success_at_1"] == 0.5
assert row["success_any"] == 1.0
assert row["avg_tokens_to_success"] == 20.0
assert row["avg_attempts_to_success"] == 1.5
assert row["avg_tokens_per_trial"] == 20.0
assert row["avg_cost_usd_per_trial"] == 0.00125
assert row["avg_latency_ms_per_trial"] == 120.0

# Comparação entre linguagens exige as mesmas tarefas e repetições.
competitor = [
    {**trial, "language": "Python"} for trial in sample
]
assert len(score_trials(sample + competitor)) == 2
try:
    score_trials(sample + competitor[:1])
except ValueError:
    pass
else:
    raise AssertionError("amostras não pareadas deveriam ser rejeitadas")

# Uma tentativa bem-sucedida encerra o registro da tarefa.
completed_then_more = {**sample[1], "attempts": sample[1]["attempts"] + sample[0]["attempts"][:1]}
try:
    validate_trial(completed_then_more)
except ValueError:
    pass
else:
    raise AssertionError("tentativas após sucesso deveriam ser rejeitadas")

invalid = dict(sample[0])
invalid["attempts"] = []
try:
    validate_trial(invalid)
except ValueError:
    pass
else:
    raise AssertionError("attempts vazio deveria ser rejeitado")

print("benchmark: verificações de agregação e comparabilidade passaram")
