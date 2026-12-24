"""Pré-compila a IR validada para tuplas de inteiros e executa."""
import time

from validate import validate_ir
from vm import MAX_SECONDS, MAX_STEPS, fail

CONST, ADD, SUB, MUL, IF_GT, RET = range(6)
LOW, HIGH = -2**63, 2**63 - 1


def compile_ir(data):
    """Devolve (programa, None) ou (None, erro). Valida uma única vez."""
    checked = validate_ir(data)
    if not checked["ok"]:
        return None, checked

    slots = {}  # nome da variável -> posição

    def slot(name):
        return slots.setdefault(name, len(slots))

    code = []
    for op in data["ops"]:
        if op["op"] == "ret":
            code.append((RET, slot(op["name"]), 0, 0))
        elif op["op"] == "if_gt":
            a, b = op["args"]
            code.append((IF_GT, slot(a), slot(b), op["target"]))
        elif op["value"]["op"] == "const":
            code.append((CONST, slot(op["name"]), op["value"]["value"], 0))
        else:
            a, b = op["value"]["args"]
            kind = {"add": ADD, "sub": SUB, "mul": MUL}[op["value"]["op"]]
            code.append((kind, slot(op["name"]), slot(a), slot(b)))
    return (tuple(code), len(slots)), None


def run_compiled(program, max_steps=MAX_STEPS, max_seconds=MAX_SECONDS):
    """Aceita apenas o que o compile_ir produziu."""
    code, size = program
    env = [0] * size
    deadline = time.perf_counter() + max_seconds
    index = steps = 0
    while True:
        if steps >= max_steps:
            return fail("R001", index, "limite de passos excedido", "verifique se o loop termina")
        if not steps & 255 and time.perf_counter() >= deadline:
            return fail("R002", index, "limite de tempo excedido", "envie um programa menor")
        kind, x, y, z = code[index]
        steps += 1
        index += 1

        if kind in (ADD, SUB, MUL):
            if kind == ADD:
                result = env[y] + env[z]
            elif kind == SUB:
                result = env[y] - env[z]
            else:
                result = env[y] * env[z]
            if not LOW <= result <= HIGH:
                return fail("R003", index - 1, "overflow", "mantenha o resultado dentro de 64 bits")
            env[x] = result
        elif kind == IF_GT:
            if env[x] > env[y]:
                index = z
        elif kind == CONST:
            env[x] = y
        else:
            return {"ok": True, "result": env[x], "steps": steps}
