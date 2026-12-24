"""Runs programs from answers.json and compares them with expected results."""
import json

from vm import run

EXPECTED_RESULTS = [5, 6, -6, 0, -15, 15, 100, 94, 9, 42,
            42, -12, 1024, 21, 39, 54, -42, 123456789, 9223372036854775807, 8000000]

with open("answers.json", encoding="utf-8-sig") as file:
    answers = {item["id"]: item["program"] for item in json.load(file)}

hits = 0
for number, expected in enumerate(EXPECTED_RESULTS, start=1):
    result = run(answers.get(number))
    got = result["result"] if result["ok"] else result["code"]
    hits += got == expected
    if got != expected:
        print(f"task {number}: expected {expected}, got {got}")
print(f"{hits}/{len(EXPECTED_RESULTS)} correct")
