import copy
import json

from vm import run

with open("contagem.json", encoding="utf-8") as file:
    countdown = json.load(file)


def changed(index, **fields):
    program = copy.deepcopy(countdown)
    program["ops"][index].update(fields)
    return program


# "n > um" nunca fica falso se n não diminui
infinite = changed(5, value={"op": "add", "args": ["n", "um"]})

# o salto vai direto ao 'ret' sem passar pelo 'let' de soma
skips = {"ir_version": "0.1", "ops": [
    {"op": "let", "name": "um", "value": {"op": "const", "value": 1}},
    {"op": "if_gt", "args": ["um", "um"], "target": 3},
    {"op": "let", "name": "soma", "value": {"op": "const", "value": 0}},
    {"op": "ret", "name": "soma"},
]}

cases = [
    ("contagem", countdown, {"ok": True, "result": 15, "steps": 20}),
    ("loop infinito", infinite, {"code": "R001"}),
    ("destino inexistente", changed(6, target=99), {"code": "E009"}),
    ("salto pula um let", skips, {"code": "E002"}),
]

failures = 0
for label, program, expected in cases:
    result = run(program)
    passed = all(result.get(k) == v for k, v in expected.items())
    failures += not passed
    print("PASSOU" if passed else "FALHOU", label, result)

raise SystemExit(1 if failures else 0)
