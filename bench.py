import json
import time

from compiled import compile_ir, run_compiled
from vm import execute, run

N = 10_000

with open("countdown.json", encoding="utf-8") as file:
    data = json.load(file)
program, error = compile_ir(data)
assert error is None
assert run(data) == run_compiled(program)


def measure(label, function, argument):
    best = float("inf")
    for _ in range(5):
        start = time.perf_counter()
        for _ in range(N):
            function(argument)
        best = min(best, time.perf_counter() - start)
    print(f"{label:32} {best * 1000:8.1f} ms")
    return best


full = measure("JSON (validate + execute)", run, data)
plain = measure("JSON (execute only)", execute, data)
fast = measure("bytecode (execute only)", run_compiled, program)
print(f"bytecode vs execute only: {plain / fast:.1f}x")
print(f"bytecode vs validate + execute: {full / fast:.1f}x")
