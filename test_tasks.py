"""Structural checks for the language-neutral benchmark task dataset."""
import json

with open("benchmarks/tasks.json", encoding="utf-8") as file:
    tasks = json.load(file)

assert len(tasks) == 10
ids = [task["task_id"] for task in tasks]
assert len(ids) == len(set(ids))
for task in tasks:
    assert task["version"] == 1
    assert task["category"] in {"arithmetic", "control_flow", "integer_edges"}
    assert task["capabilities"]
    assert task["prompt"].strip()
    assert ("expected_result" in task) != ("expected_error" in task)

assert {task["category"] for task in tasks} == {
    "arithmetic", "control_flow", "integer_edges"
}
assert any("loops" in task["capabilities"] for task in tasks)
assert any(task.get("expected_error") == "R003" for task in tasks)

print("tasks: ten versioned, uniquely identified benchmark tasks passed")
