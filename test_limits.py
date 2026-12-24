import time

from vm import run

ops = [{"op": "let", "name": f"v{i}", "value": {"op": "const", "value": i}} for i in range(999)]
big = {"ir_version": "0.1", "ops": ops + [{"op": "ret", "name": "v0"}]}

failures = 0
for label, limits, expected in [
    ("dentro do limite", {}, None),
    ("passos", {"max_steps": 10}, "R001"),
    ("tempo", {"max_seconds": 0}, "R002"),
]:
    start = time.perf_counter()
    result = run(big, **limits)
    ms = (time.perf_counter() - start) * 1000
    passed = result.get("code") == expected and result["ok"] == (expected is None)
    failures += not passed
    print("PASSOU" if passed else "FALHOU", label, f"{ms:.1f} ms", result)

raise SystemExit(1 if failures else 0)
