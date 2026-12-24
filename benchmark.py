"""Agrega resultados de benchmark LLM sem depender de APIs ou serviços pagos."""
import argparse
import json
from collections import defaultdict


def _non_negative_number(value, field, integer=False):
    valid_type = type(value) is int if integer else type(value) in (int, float)
    if not valid_type or value < 0:
        raise ValueError(f"{field} deve ser {'inteiro' if integer else 'número'} não negativo")
    return value


def validate_trial(trial, line_number=None):
    prefix = f"linha {line_number}: " if line_number is not None else ""
    if type(trial) is not dict:
        raise ValueError(prefix + "cada registro deve ser um objeto JSON")
    for field in ("task_id", "language", "format", "model", "attempts"):
        if field not in trial:
            raise ValueError(prefix + f"campo obrigatório ausente: {field}")
    for field in ("task_id", "language", "format", "model"):
        if type(trial[field]) is not str or not trial[field].strip():
            raise ValueError(prefix + f"{field} deve ser texto não vazio")
    attempts = trial["attempts"]
    if type(attempts) is not list or not attempts:
        raise ValueError(prefix + "attempts deve conter ao menos uma tentativa")
    normalized = []
    for index, attempt in enumerate(attempts, 1):
        if type(attempt) is not dict or type(attempt.get("success")) is not bool:
            raise ValueError(prefix + f"tentativa {index}: informe success como booleano")
        item = {"success": attempt["success"]}
        for field in ("input_tokens", "output_tokens", "latency_ms"):
            item[field] = _non_negative_number(attempt.get(field), f"tentativa {index}.{field}", integer=True)
        item["cost_usd"] = _non_negative_number(attempt.get("cost_usd"), f"tentativa {index}.cost_usd")
        if item["success"] and index != len(attempts):
            raise ValueError(prefix + "tentativas após o primeiro sucesso não são permitidas")
        normalized.append(item)
    return {
        "task_id": trial["task_id"],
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

    if require_paired and len(groups) > 1:
        task_counts = [
            {task_id: sum(t["task_id"] == task_id for t in group) for task_id in {t["task_id"] for t in group}}
            for group in groups.values()
        ]
        if any(counts != task_counts[0] for counts in task_counts[1:]):
            raise ValueError("comparação não pareada: todos os grupos devem ter as mesmas tarefas e repetições")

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
                raise ValueError(f"linha {line_number}: JSON inválido: {error.msg}") from error
            trials.append(validate_trial(raw, line_number))
    return trials


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Agrega resultados reproduzíveis de benchmarks LLM do Qoph.")
    parser.add_argument("jsonl", help="arquivo JSONL com uma execução por linha")
    args = parser.parse_args()
    try:
        print(json.dumps(score_trials(load_jsonl(args.jsonl)), ensure_ascii=False, indent=2))
    except (OSError, ValueError) as error:
        parser.error(str(error))
