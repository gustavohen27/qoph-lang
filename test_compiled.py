"""The reference interpreter and bytecode VM must produce identical results."""
import json

from compiled import compile_ir, run_compiled
from vm import run


def load(name):
    with open(name, encoding="utf-8") as file:
        return json.load(file)


countdown = load("countdown.json")
infinite = json.loads(json.dumps(countdown))
infinite["ops"][5]["value"] = {"op": "add", "args": ["n", "one"]}
programs = [countdown, infinite, load("prog.json")]
programs += [item["program"] for item in load("answers.json")]
programs.append({"ir_version": "0.1", "ops": [
    {"op": "let", "name": "a", "value": {"op": "const", "value": 2**63 - 1}},
    {"op": "let", "name": "a", "value": {"op": "add", "args": ["a", "a"]}},
    {"op": "ret", "name": "a"},
]})

failures = 0
for data in programs:
    program, error = compile_ir(data)
    failures += (error or run_compiled(program)) != run(data)
print(f"{len(programs) - failures}/{len(programs)} programs matched")
raise SystemExit(1 if failures else 0)
