"""Interpretador da IR 0.1. Não usa eval() nem exec().

Deny-by-default: só existem as operações listadas aqui. Nenhuma delas
acessa disco, rede ou importa módulos.
"""
import json
import operator
import sys
import time

from validate import load, validate_ir

OPS = {"add": operator.add, "sub": operator.sub, "mul": operator.mul}
MAX_STEPS = 1000
MAX_SECONDS = 0.1


def fail(code, index, msg, hint):
    return {"ok": False, "stage": "runtime", "code": code,
            "path": f"ops[{index}]", "msg": msg, "hint": hint}


def run(data, max_steps=MAX_STEPS, max_seconds=MAX_SECONDS):
    """Os limites são de quem chama; o programa não consegue mudá-los."""
    checked = validate_ir(data)  # nada roda sem passar no validador
    if not checked["ok"]:
        return checked
    return execute(data, max_steps, max_seconds)


def execute(data, max_steps=MAX_STEPS, max_seconds=MAX_SECONDS):
    """Só para dados que já passaram no validate_ir."""
    env = {}
    deadline = time.perf_counter() + max_seconds
    ops = data["ops"]
    index = 0  # instrução atual
    steps = 0  # instruções executadas
    while True:
        if steps >= max_steps:
            return fail("R001", index, "limite de passos excedido", "verifique se o loop termina")
        if steps % 256 == 0 and time.perf_counter() >= deadline:
            return fail("R002", index, "limite de tempo excedido", "envie um programa menor")
        op = ops[index]
        steps += 1

        if op["op"] == "ret":
            return {"ok": True, "result": env[op["name"]], "steps": steps}
        if op["op"] == "if_gt":
            left, right = (env[arg] for arg in op["args"])
            index = op["target"] if left > right else index + 1
            continue

        value = op["value"]
        if value["op"] == "const":
            result = value["value"]
        else:
            left, right = (env[arg] for arg in value["args"])
            result = OPS[value["op"]](left, right)
            if not -2**63 <= result < 2**63:
                return fail("R003", index, "overflow", "mantenha o resultado dentro de 64 bits")
        env[op["name"]] = result
        index += 1


if __name__ == "__main__":
    data, error = load(sys.argv[1] if len(sys.argv) > 1 else "prog.json")
    print(json.dumps(error or run(data), ensure_ascii=False))
